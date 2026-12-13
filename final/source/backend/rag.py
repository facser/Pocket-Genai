"""
Pocket DM — 規則檢索層 (RAG)

search_dnd_rules 工具的實作：EmbeddingGemma 向量化查詢 → FAISS 檢索《玩家手冊》片段。

rag-data.zip 的格式可能有好幾種（第八週作業可能用 LangChain，也可能自己存），
這裡會自動偵測，支援：
  A. LangChain FAISS 資料夾：index.faiss + index.pkl
  B. 本專案 build_index.py 產生的格式：index.faiss + chunks.json (+ meta.json)
  C. 任意 *.faiss / *.index + 同筆數的 chunks/texts/docs (.json / .jsonl / .pkl)

若 faiss、sentence-transformers 或模型權重任何一項無法載入，
會自動降級為「內建規則摘要 + 關鍵字檢索」，系統不中斷。
"""
from __future__ import annotations

import glob
import json
import os
import pickle
import zipfile
from typing import Any, Dict, List, Optional

from rules_fallback import FALLBACK_RULES

DEFAULT_EMBED_MODEL = os.environ.get("EMBED_MODEL", "google/embeddinggemma-300m")


def _bigrams(text: str) -> set:
    t = "".join(ch for ch in str(text) if not ch.isspace())
    return {t[i:i + 2] for i in range(len(t) - 1)} | set(t)


class RuleRetriever:
    def __init__(
        self,
        data_path: Optional[str] = None,
        model_name: str = DEFAULT_EMBED_MODEL,
        device: Optional[str] = None,
        extract_dir: str = "./rag_data",
    ):
        self.data_path = data_path
        self.model_name = model_name
        self.device = device
        self.extract_dir = extract_dir
        self.index = None
        self.chunks: List[Dict[str, Any]] = []
        self.model = None
        self.mode = "fallback"
        self.detail = "尚未載入"
        self.metric_ip = False

    # ------------------------------------------------------------------ 載入
    def load(self) -> "RuleRetriever":
        if not self.data_path:
            self.detail = "未指定 RAG 資料，使用內建規則摘要"
            return self
        try:
            folder = self._prepare_folder(self.data_path)
            self._load_index_and_chunks(folder)
            self._load_embedder()
            self.mode = "faiss"
            self.detail = f"FAISS 索引 {self.index.ntotal} 筆｜嵌入模型 {self.model_name}"
        except Exception as exc:  # noqa: BLE001 - 任何失敗都降級
            self.index, self.model, self.mode = None, None, "fallback"
            self.detail = f"FAISS 載入失敗，改用內建規則摘要：{type(exc).__name__}: {exc}"
        print(f"[RAG] {self.detail}")
        return self

    def _prepare_folder(self, path: str) -> str:
        if os.path.isdir(path):
            return path
        if zipfile.is_zipfile(path):
            os.makedirs(self.extract_dir, exist_ok=True)
            with zipfile.ZipFile(path) as zf:
                zf.extractall(self.extract_dir)
            return self.extract_dir
        raise FileNotFoundError(f"找不到 RAG 資料：{path}")

    def _load_index_and_chunks(self, folder: str) -> None:
        import faiss  # 延遲載入，沒裝也能跑備援模式

        index_files = sorted(
            glob.glob(os.path.join(folder, "**", "*.faiss"), recursive=True)
            + glob.glob(os.path.join(folder, "**", "*.index"), recursive=True)
        )
        if not index_files:
            raise FileNotFoundError("資料夾內沒有 .faiss / .index 檔")
        index_path = index_files[0]
        base_dir = os.path.dirname(index_path)
        self.index = faiss.read_index(index_path)
        self.metric_ip = getattr(self.index, "metric_type", 1) == faiss.METRIC_INNER_PRODUCT

        meta_path = os.path.join(base_dir, "meta.json")
        if os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            self.model_name = meta.get("model_name", self.model_name)

        chunks = self._try_langchain_pkl(base_dir) or self._try_chunk_files(base_dir, folder)
        if not chunks:
            raise FileNotFoundError("找不到與索引對應的文字片段（chunks.json / index.pkl 等）")
        if len(chunks) < self.index.ntotal:
            print(f"[RAG] 警告：文字片段 {len(chunks)} 筆少於索引 {self.index.ntotal} 筆")
        self.chunks = chunks

    @staticmethod
    def _try_langchain_pkl(base_dir: str) -> List[Dict[str, Any]]:
        pkl = os.path.join(base_dir, "index.pkl")
        if not os.path.exists(pkl):
            return []
        try:
            with open(pkl, "rb") as f:
                obj = pickle.load(f)
        except Exception as exc:  # noqa: BLE001
            print(f"[RAG] index.pkl 無法解析（可能需安裝 langchain-community）：{exc}")
            return []
        if isinstance(obj, tuple) and len(obj) == 2:
            docstore, id_map = obj
            store = getattr(docstore, "_dict", {})
            out = []
            for i in range(len(id_map)):
                doc = store.get(id_map[i])
                if doc is None:
                    out.append({"text": "", "source": ""})
                    continue
                meta = getattr(doc, "metadata", {}) or {}
                src = meta.get("source", "玩家手冊")
                if "page" in meta:
                    src = f"{os.path.basename(str(src))} p.{meta['page']}"
                out.append({"text": getattr(doc, "page_content", ""), "source": src})
            return out
        if isinstance(obj, list):
            return [RuleRetriever._as_chunk(x) for x in obj]
        return []

    @staticmethod
    def _as_chunk(x: Any) -> Dict[str, Any]:
        if isinstance(x, str):
            return {"text": x, "source": "玩家手冊"}
        if isinstance(x, dict):
            text = x.get("text") or x.get("page_content") or x.get("content") or x.get("chunk") or ""
            src = x.get("source") or x.get("title") or "玩家手冊"
            page = x.get("page") or (x.get("metadata") or {}).get("page")
            if page is not None:
                src = f"{src} p.{page}"
            return {"text": text, "source": src}
        return {"text": str(x), "source": "玩家手冊"}

    def _try_chunk_files(self, base_dir: str, root: str) -> List[Dict[str, Any]]:
        names = ["chunks", "texts", "docs", "documents", "metadata", "corpus"]
        for d in (base_dir, root):
            for n in names:
                for ext in (".json", ".jsonl", ".pkl"):
                    p = os.path.join(d, n + ext)
                    if not os.path.exists(p):
                        continue
                    if ext == ".json":
                        with open(p, encoding="utf-8") as f:
                            data = json.load(f)
                        if isinstance(data, dict):
                            data = data.get("chunks") or data.get("texts") or list(data.values())
                    elif ext == ".jsonl":
                        with open(p, encoding="utf-8") as f:
                            data = [json.loads(line) for line in f if line.strip()]
                    else:
                        with open(p, "rb") as f:
                            data = pickle.load(f)
                    if isinstance(data, list) and data:
                        return [self._as_chunk(x) for x in data]
        return []

    def _load_embedder(self) -> None:
        from sentence_transformers import SentenceTransformer

        kwargs = {}
        if self.device:
            kwargs["device"] = self.device
        self.model = SentenceTransformer(self.model_name, **kwargs)
        dim = self.model.get_sentence_embedding_dimension()
        if dim and dim != self.index.d:
            raise ValueError(f"嵌入維度 {dim} 與索引維度 {self.index.d} 不符，請確認建索引時使用的模型")

    # ------------------------------------------------------------------ 檢索
    def _embed_query(self, q: str):
        import numpy as np

        if hasattr(self.model, "encode_query"):
            vec = self.model.encode_query([q])
        else:
            vec = self.model.encode([f"task: search result | query: {q}"])
        vec = np.asarray(vec, dtype="float32")
        if self.metric_ip:
            norm = np.linalg.norm(vec, axis=1, keepdims=True) + 1e-12
            vec = vec / norm
        return vec

    def search(self, queries: List[str], k: int = 3) -> List[Dict[str, Any]]:
        queries = [q for q in (queries or []) if q and str(q).strip()][:3]
        if not queries:
            return []
        if self.mode == "faiss" and self.index is not None and self.model is not None:
            try:
                return self._search_faiss(queries, k)
            except Exception as exc:  # noqa: BLE001
                print(f"[RAG] FAISS 檢索失敗，改用備援：{exc}")
        return self._search_fallback(queries, k)

    def _search_faiss(self, queries: List[str], k: int) -> List[Dict[str, Any]]:
        seen, hits = set(), []
        for q in queries:
            scores, ids = self.index.search(self._embed_query(q), k)
            for score, idx in zip(scores[0], ids[0]):
                if idx < 0 or idx >= len(self.chunks) or idx in seen:
                    continue
                seen.add(int(idx))
                c = self.chunks[idx]
                hits.append({
                    "query": q,
                    "source": c.get("source", "玩家手冊"),
                    "text": str(c.get("text", ""))[:600],
                    "score": round(float(score), 4),
                    "engine": "faiss",
                })
        if self.metric_ip:
            hits.sort(key=lambda h: -h["score"])
        else:
            hits.sort(key=lambda h: h["score"])
        return hits[: k * 2]

    @staticmethod
    def _search_fallback(queries: List[str], k: int) -> List[Dict[str, Any]]:
        scored = {}
        for q in queries:
            qb = _bigrams(q)
            for i, rule in enumerate(FALLBACK_RULES):
                tags = set(rule["tags"].split())
                tag_hit = sum(2 for t in tags if t in q)
                overlap = len(qb & _bigrams(rule["tags"] + rule["text"]))
                s = tag_hit * 3 + overlap * 0.2
                if s > scored.get(i, (0, ""))[0]:
                    scored[i] = (s, q)
        ranked = sorted(scored.items(), key=lambda kv: -kv[1][0])
        out = []
        for i, (s, q) in ranked[: k + 1]:
            if s < 1.0:
                continue
            rule = FALLBACK_RULES[i]
            out.append({
                "query": q, "source": rule["source"], "text": rule["text"],
                "score": round(s, 2), "engine": "keyword-fallback",
            })
        return out

    def status(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "detail": self.detail,
            "chunks": len(self.chunks) if self.mode == "faiss" else len(FALLBACK_RULES),
            "model": self.model_name if self.mode == "faiss" else None,
        }
