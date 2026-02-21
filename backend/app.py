"""
app.py — Ana FastAPI Uygulaması
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/app.py
Amaç   : FastAPI uygulamasının giriş noktası. Şu endpoint’leri sunar:
           GET  /              → Frontend HTML sayfası
           GET  /api/health    → Sağlık kontrolü (Ollama durumu)
           POST /api/chat      → Streaming chat (SSE)
           GET  /api/team/:n   → Takım bilgisi
           GET  /api/league/:n → Lig son sonuçları
         Statik dosyalar /static altından sunulur.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Mimari:
    [Frontend] → [FastAPI] → [Aggregator] → [Ollama LLM]
                                  ↓
                        [RSS + NewsAPI + SportsDB]
"""
import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from backend.ollama_client import stream_chat, check_ollama_status
from backend.news_aggregator import gather_all_news, get_team_info, get_league_results

# ─── Uygulama ───
app = FastAPI(
    title="FutbolBot",
    version="1.1.0",
    description="Ollama LLM tabanlı, güncel futbol haberleri chatbot API'si.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Statik dosyalar (frontend)
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# ─── Ana Sayfa ───
@app.get("/", response_class=HTMLResponse)
async def index():
    """
    Frontend ana sayfasını sunar.

    frontend/index.html dosyasını okur ve HTMLResponse olarak döner.
    """
    index_path = FRONTEND_DIR / "index.html"
    return HTMLResponse(content=index_path.read_text(encoding="utf-8"))


# ─── Sağlık Kontrolü ───
@app.get("/api/health")
async def health_check():
    """
    Uygulama ve Ollama sağlık kontrolü.

    Returns:
        {"status": "ok", "ollama": "connected" | "disconnected"}
    """
    ollama_ok = await check_ollama_status()
    return {
        "status": "ok",
        "ollama": "connected" if ollama_ok else "disconnected",
    }


# ─── Streaming Chat Endpoint ───
@app.post("/api/chat")
async def chat_endpoint(request: Request):
    """
    Ana sohbet endpoint'i — SSE streaming yanıt döner.

    Akış:
        1. Kullanıcı mesajını alır (JSON body: {message, history}).
        2. Tüm haber kaynaklarından bağlam çeker (paralel).
        3. Bağlam + mesajı Ollama'ya gönderir (streaming).
        4. Her metin parçasını SSE formatında frontend'e iletir.

    Request Body:
        {"message": str, "history": [{"role": str, "content": str}, ...]}

    Response:
        text/event-stream — "data: {\"content\": \"...\"}\\n\\n" formatında.
    """
    body = await request.json()
    user_message = body.get("message", "").strip()
    history = body.get("history", [])

    if not user_message:
        return {"error": "Mesaj boş olamaz."}

    # Haber bağlamını paralel olarak çek
    context = await gather_all_news(user_message)

    async def event_generator():
        try:
            async for chunk in stream_chat(user_message, context, history):
                # SSE formatında gönder
                data = json.dumps({"content": chunk}, ensure_ascii=False)
                yield f"data: {data}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            error_data = json.dumps({"error": str(e)}, ensure_ascii=False)
            yield f"data: {error_data}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ─── Takım Bilgisi Endpoint ───
@app.get("/api/team/{team_name}")
async def team_info(team_name: str):
    """
    Takım bilgisi endpoint'i.

    Args:
        team_name: URL'deki takım adı (ör: /api/team/Galatasaray).

    Returns:
        {"data": str} — Takım bilgilerini içeren metin.
    """
    info = await get_team_info(team_name)
    return {"data": info}


# ─── Lig Sonuçları Endpoint ───
@app.get("/api/league/{league_name}")
async def league_results(league_name: str):
    """Lig son maç sonuçlarını döner."""
    results = await get_league_results(league_name)
    return {"data": results}
