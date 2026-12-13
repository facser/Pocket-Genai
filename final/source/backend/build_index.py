"""
重新建置《玩家手冊》FAISS 索引（當原本的 rag-data.zip 格式無法辨識時使用）

用法：
  python build_index.py --input PHB_zh.pdf --out rag_index --zip rag-data.zip
  python build_index.py --input notes/ --out rag_index        # 資料夾內所有 .pdf/.txt/.md

輸出：
  rag_index/index.faiss   向量索引（Inner Product，已正規化 = 餘弦相似度）
  rag_index/chunks.json   [{"text": ..., "source": "檔名 p.頁碼"}]
  rag_index/meta.json     {"model_name": ..., "dim": ...}
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import zipfile


def read_sources(path: str):
    files = []
    if os.path.isdir(path):
        for ext in ("*.pdf", "*.txt", "*.md"):
            files += glob.glob(os.path.join(path, "**", ext), recursive=True)
    else:
        files = [path]
    for fp in sorted(files):
        name = os.path.basename(fp)
        if fp.lower().endswith(".pdf"):
            from pypdf import PdfReader

            reader = PdfReader(fp)
            for i, page in enumerate(reader.pages, start=1):
                text = (page.extract_text() or "").strip()
                if text:
                    yield text, f"{name} p.{i}"
        else:
            with open(fp, encoding="utf-8") as f:
                yield f.read(), name


def chunk_text(text: str, size: int, overlap: int):
    text = " ".join(text.split())
    if len(text) <= size:
        return [text] if text else []
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + size])
        start += size - overlap
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="PDF / TXT / MD 檔或資料夾")
    ap.add_argument("--out", default="rag_index")
    ap.add_argument("--model", default="google/embeddinggemma-300m")
    ap.add_argument("--chunk-size", type=int, default=450)
    ap.add_argument("--overlap", type=int, default=80)
    ap.add_argument("--zip", default="", help="另外打包成 zip，例如 rag-data.zip")
    args = ap.parse_args()

    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer

    chunks = []
    for text, src in read_sources(args.input):
        for piece in chunk_text(text, args.chunk_size, args.overlap):
            chunks.append({"text": piece, "source": src})
    print(f"共切出 {len(chunks)} 個片段，開始向量化……")

    model = SentenceTransformer(args.model)
    texts = [c["text"] for c in chunks]
    if hasattr(model, "encode_document"):
        emb = model.encode_document(texts, batch_size=32, show_progress_bar=True)
    else:
        emb = model.encode([f"title: none | text: {t}" for t in texts], batch_size=32, show_progress_bar=True)
    emb = np.asarray(emb, dtype="float32")
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12

    index = faiss.IndexFlatIP(emb.shape[1])
    index.add(emb)

    os.makedirs(args.out, exist_ok=True)
    faiss.write_index(index, os.path.join(args.out, "index.faiss"))
    with open(os.path.join(args.out, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)
    with open(os.path.join(args.out, "meta.json"), "w", encoding="utf-8") as f:
        json.dump({"model_name": args.model, "dim": int(emb.shape[1])}, f)
    print(f"已寫入 {args.out}/（{index.ntotal} 筆向量，維度 {emb.shape[1]}）")

    if args.zip:
        with zipfile.ZipFile(args.zip, "w", zipfile.ZIP_DEFLATED) as zf:
            for fn in ("index.faiss", "chunks.json", "meta.json"):
                zf.write(os.path.join(args.out, fn), fn)
        print(f"已打包 {args.zip}")


if __name__ == "__main__":
    main()
