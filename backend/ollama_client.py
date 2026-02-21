"""
ollama_client.py — Ollama LLM İletişim Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/ollama_client.py
Amaç   : Ollama API'sine streaming istekler gönderir ve SSE (Server-Sent Events)
         formatında parça parça yanıt döner. Bu sayede frontend'de typewriter
         efekti elde edilir. Haber bağlamı + kullanıcı sorusu birleştirilerek
         modele gönderilir.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Streaming Akışı:
    1. Sistem promptu + geçmiş + bağlam + soru → Ollama /api/chat
    2. Ollama satır satır JSON döner (her biri bir token/kelime)
    3. Her JSON parçasından .message.content alınır ve yield edilir
    4. done=true geldiğinde akış sonlanır
"""
from typing import AsyncGenerator
import logging

import httpx

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL, SYSTEM_PROMPT
import json

# ─── Loglama ───
logger = logging.getLogger(__name__)


async def stream_chat(
    user_message: str,
    context: str = "",
    history: list[dict] | None = None,
) -> AsyncGenerator[str, None]:
    """
    Ollama'ya streaming istek gönderir ve parça parça yanıt döner.

    Args:
        user_message: Kullanıcının gönderdiği mesaj metni.
        context: Haber verileri gibi ek bağlam metni.
                 Boş ise sadece kullanıcı mesajı gönderilir.
        history: Önceki konuşma geçmişi (role/content dict listesi).
                 Token tasarrufu için son 10 mesajla sınırlanır.

    Yields:
        str: Modelden gelen her metin parçası (token/kelime).

    Raises:
        httpx.HTTPStatusError: Ollama API hatası durumunda.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Konuşma geçmişi varsa ekle
    if history:
        messages.extend(history[-10:])  # Son 10 mesajla sınırla (token tasarrufu)

    # Bağlam varsa kullanıcı mesajına ekle
    if context:
        full_message = (
            f"Aşağıda güncel futbol haberleri ve verileri var. "
            f"Bu bilgilere dayanarak kullanıcının sorusunu Türkçe yanıtla.\n\n"
            f"--- GÜNCEL VERİLER ---\n{context}\n--- VERİ SONU ---\n\n"
            f"Kullanıcı sorusu: {user_message}"
        )
    else:
        full_message = user_message

    messages.append({"role": "user", "content": full_message})

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=120) as client:
        async with client.stream(
            "POST",
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        yield content
                    if data.get("done", False):
                        break
                except json.JSONDecodeError:
                    continue


async def check_ollama_status() -> bool:
    """
    Ollama servisinin çalışıp çalışmadığını kontrol eder.

    /api/tags endpoint'ine GET isteği yapılır.
    200 dönerse True, aksi halde False.

    Returns:
        bool: Ollama erişilebilir mi.
    """
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return resp.status_code == 200
    except Exception:
        return False
