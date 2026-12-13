"""
Pocket DM — FastAPI 伺服器

  GET  /                 → Three.js 3D 虛擬桌面（frontend/index.html）
  GET  /api/health       → 後端狀態（Gemini / RAG 模式）
  POST /api/turn         → 一回合：規劃 Agent → 工具 → 敘事 Agent
  POST /api/rules/search → 單獨測試規則檢索
  GET  /gradio           → Gradio 偵錯台（有安裝 gradio 才會掛載）

環境變數：
  GEMINI_API_KEY   Google AI Studio 金鑰；沒填就使用本機模擬模式
  GEMINI_MODEL     預設 gemini-2.5-flash
  RAG_DATA         rag-data.zip 或已解壓的資料夾路徑
  EMBED_MODEL      預設 google/embeddinggemma-300m（需在 Hugging Face 同意授權並設定 HF_TOKEN）
  FRONTEND_DIR     預設為專案根目錄（index.html、config.js、data/、models/ 所在處）

啟動：
  uvicorn app:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents import DEFAULT_MODEL, DungeonMaster, GeminiLLM
from rag import RuleRetriever

HERE = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.environ.get("FRONTEND_DIR", os.path.abspath(os.path.join(HERE, "..")))


def build_dm() -> DungeonMaster:
    retriever = RuleRetriever(os.environ.get("RAG_DATA") or None).load()
    llm = None
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if key:
        try:
            llm = GeminiLLM(key, os.environ.get("GEMINI_MODEL", DEFAULT_MODEL))
            print(f"[DM] 已連線 Gemini：{llm.model}")
        except Exception as exc:  # noqa: BLE001
            print(f"[DM] Gemini 初始化失敗，改用本機模擬：{exc}")
    else:
        print("[DM] 未設定 GEMINI_API_KEY，使用本機模擬規劃與模板敘事")
    return DungeonMaster(retriever, llm)


DM = build_dm()

app = FastAPI(title="Pocket DM API", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TurnRequest(BaseModel):
    declaration: str
    selected_items: List[str] = []
    character: Dict[str, Any]
    scene: Dict[str, Any] = {}
    history: List[str] = []
    seed: Optional[int] = None


class RuleQuery(BaseModel):
    queries: List[str]
    k: int = 3


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "planner": "gemini" if DM.llm else "mock",
        "model": DM.llm.model if DM.llm else None,
        "rag": DM.retriever.status(),
    }


@app.post("/api/turn")
def turn(req: TurnRequest):
    if not req.declaration.strip():
        return JSONResponse({"ok": False, "error": "請輸入行動宣告"}, status_code=400)
    return DM.run_turn(req.model_dump())


@app.post("/api/rules/search")
def rules_search(q: RuleQuery):
    return {"hits": DM.retriever.search(q.queries, k=q.k), "status": DM.retriever.status()}


# ---------------------------------------------------------------- Gradio 偵錯台
try:
    import gradio as gr

    from gradio_console import build_console

    app = gr.mount_gradio_app(app, build_console(DM), path="/gradio")
    print("[DM] Gradio 偵錯台：/gradio")
except ImportError:
    pass


# ---------------------------------------------------------------- 前端靜態檔
# 只公開前端需要的檔案，不把 backend/ 原始碼與金鑰設定暴露出去
@app.get("/")
def index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/config.js")
def config_js():
    return FileResponse(os.path.join(FRONTEND_DIR, "config.js"), media_type="application/javascript")


for sub in ("data", "models"):
    path = os.path.join(FRONTEND_DIR, sub)
    if os.path.isdir(path):
        app.mount(f"/{sub}", StaticFiles(directory=path), name=sub)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
