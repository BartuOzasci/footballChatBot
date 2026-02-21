"""
translator.py — Çeviri Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/translator.py
Amaç   : Ollama LLM kullanarak İngilizce metinleri Türkçeye çevirir.
         Ana chat akışında çeviri zaten sistem promptu ile yapılır;
         bu modül bağımsız çeviri ihtiyacı içindir (opsiyonel).
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Not:
    Çeviri başarısız olursa orijinal metin döndürülür (graceful degradation).
"""
import json
import httpx

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL


async def translate_to_turkish(text: str) -> str:
    """
    Verilen İngilizce metni Ollama LLM aracılığıyla Türkçeye çevirir.

    Args:
        text: Çevrilecek İngilizce metin. 5 karakterden kısa metinler
              çevrilmeden aynen döndürülür.

    Returns:
        Türkçe çeviri metni. Hata durumunda orijinal metin döner.
    """
    if not text or len(text.strip()) < 5:
        return text

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Sen profesyonel bir çevirmenisin. Verilen İngilizce metni doğal ve akıcı Türkçeye çevir. Sadece çeviriyi yaz, açıklama ekleme.",
            },
            {"role": "user", "content": text},
        ],
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat", json=payload
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", text)
    except Exception:
        return text  # Çeviri başarısız olursa orijinali döndür
