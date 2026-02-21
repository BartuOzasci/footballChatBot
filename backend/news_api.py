"""
news_api.py — NewsAPI Entegrasyon Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/news_api.py
Amaç   : NewsAPI (newsapi.org) üzerinden futbol haberlerini çeker.
         Günde 100 istek limiti olduğundan, sorgu bazında bellek-içi
         önbellek kullanır. Birden fazla arama terimi paralel çekilir:
         - football, Champions League, transfer, La Liga/Serie A,
         - Türk takımları (Galatasaray, Fenerbahçe, Beşiktaş, Trabzonspor)
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

API Referansı:
    https://newsapi.org/docs/endpoints/everything

Önbellek Stratejisi:
    - Her sorgu kendi cache girdisine sahiptir.
    - CACHE_TTL süresi dolmadan aynı sorgu tekrar çekilmez.
    - API anahtarı yoksa tüm fonksiyonlar boş liste döner.
"""
import time
import asyncio
import logging
from typing import Optional

import httpx

from backend.config import NEWS_API_KEY, NEWS_API_URL, CACHE_TTL, NEWS_SEARCH_QUERIES

# ─── Loglama ───
logger = logging.getLogger(__name__)

# Basit bellek-içi önbellek (query bazında)
_cache: dict[str, dict] = {}


async def fetch_news_api(query: str = "football") -> list[dict]:
    """
    NewsAPI'den belirtilen sorgu ile futbol haberlerini çeker.

    Args:
        query: Arama terimi (ör: "football", "Champions League").

    Returns:
        Standart formatta haber listesi. Önbellekten veya API'den.
        API anahtarı tanımlı değilse boş liste döner.

    Önbellek:
        Aynı sorgu CACHE_TTL içinde tekrar istenirse cache'den döner.
    """
    if not NEWS_API_KEY:
        return []

    now = time.time()
    cache_key = query.lower().strip()

    # Önbellek geçerliyse direkt dön
    cached = _cache.get(cache_key)
    if cached and (now - cached["timestamp"]) < CACHE_TTL:
        return cached["data"]

    try:
        params = {
            "q": cache_key,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 20,
            "apiKey": NEWS_API_KEY,
        }
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(NEWS_API_URL, params=params)
            resp.raise_for_status()
            data = resp.json()

        articles = [
            {
                "title": a.get("title", ""),
                "summary": a.get("description", ""),
                "link": a.get("url", ""),
                "published": a.get("publishedAt", ""),
                "source": f"NewsAPI - {a.get('source', {}).get('name', '')}",
            }
            for a in data.get("articles", [])
            if a.get("title")
        ]

        _cache[cache_key] = {"data": articles, "timestamp": now}
        logger.info("NewsAPI OK [%s]: %d haber", query, len(articles))
        return articles

    except Exception as exc:
        logger.error("NewsAPI HATA [%s]: %s", query, exc)
        cached = _cache.get(cache_key)
        return cached["data"] if cached else []


async def fetch_all_news_queries() -> list[dict]:
    """
    Tüm öntanımlı arama terimlerini (NEWS_SEARCH_QUERIES) paralel çeker.

    Her terim için fetch_news_api() çağrılır ve sonuçlar tek listede
    birleştirilir. API anahtarı yoksa boş liste döner.

    Returns:
        Tüm sorgulardan gelen haberlerin birleştirilmiş listesi.
    """
    if not NEWS_API_KEY:
        return []
    results = await asyncio.gather(*[fetch_news_api(q) for q in NEWS_SEARCH_QUERIES])
    return [article for batch in results for article in batch]
