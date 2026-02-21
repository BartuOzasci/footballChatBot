"""
sports_db.py — TheSportsDB Entegrasyon Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/sports_db.py
Amaç   : TheSportsDB (thesportsdb.com) API’sinden futbol verileri çeker:
         - Son maç sonuçları (lig bazında)
         - Takım arama ve detay bilgisi
         - Çoklu lig desteği (paralel)
         Ücretsiz API sınırlaması nedeniyle sonuçlar sınırlı olabilir.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

API Referansı:
    https://www.thesportsdb.com/api.php

Desteklenen Ligler:
    Premier League, La Liga, Serie A, Bundesliga, Ligue 1,
    Türkiye Süper Lig, Şampiyonlar Ligi, Avrupa Ligi, Konferans Ligi
"""
import time
import logging

import httpx

from backend.config import SPORTS_DB_BASE_URL, CACHE_TTL

# ─── Loglama ───
logger = logging.getLogger(__name__)

# Lig bazlı önbellek (her lig kendi cache'ine sahip)
_cache_events: dict[str, dict] = {}
_cache_leagues: dict = {"data": [], "timestamp": 0}


async def _get(endpoint: str, params: dict = None) -> dict:
    """
    TheSportsDB API'ye GET isteği yapar.

    Args:
        endpoint: API endpoint adı (ör: "eventspastleague.php").
        params: URL query parametreleri.

    Returns:
        JSON yanıtının dict karşılığı.

    Raises:
        httpx.HTTPStatusError: HTTP hatası durumunda.
    """
    url = f"{SPORTS_DB_BASE_URL}/{endpoint}"
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params or {})
        resp.raise_for_status()
        return resp.json()


async def fetch_last_events(league_id: str = "4339") -> list[dict]:
    """
    Bir ligin son oynanan maç sonuçlarını çeker.

    Args:
        league_id: TheSportsDB lig kimliği. Varsayılan: Türkiye Süper Lig (4339).
                   Diğer örnekler: 4328 (PL), 4335 (La Liga), 4480 (CL).

    Returns:
        Standart formatta maç sonuçları listesi.
        Önbellek geçerliyse cache'den döner.
    """
    now = time.time()
    cached = _cache_events.get(league_id)
    if cached and (now - cached["timestamp"]) < CACHE_TTL:
        return cached["data"]

    try:
        data = await _get("eventspastleague.php", {"id": league_id})
        events = data.get("events") or []

        results = [
            {
                "title": f"{e.get('strHomeTeam', '')} {e.get('intHomeScore', '?')} - {e.get('intAwayScore', '?')} {e.get('strAwayTeam', '')}",
                "summary": f"{e.get('strLeague', '')} | {e.get('dateEvent', '')} | {e.get('strVenue', '')}",
                "link": "",
                "published": e.get("dateEvent", ""),
                "source": "TheSportsDB",
            }
            for e in events[:15]
        ]

        _cache_events[league_id] = {"data": results, "timestamp": now}
        return results

    except Exception:
        cached = _cache_events.get(league_id)
        return cached["data"] if cached else []


async def fetch_multiple_leagues(league_ids: list[str] | None = None) -> list[dict]:
    """
    Birden fazla ligin son maç sonuçlarını paralel olarak çeker.

    Args:
        league_ids: Çekilecek lig ID listesi. None ise DEFAULT_LEAGUE_IDS kullanılır.

    Returns:
        Tüm liglerden birleştirilmiş maç sonuçları.
    """
    from backend.config import DEFAULT_LEAGUE_IDS
    ids = league_ids or DEFAULT_LEAGUE_IDS
    import asyncio
    results = await asyncio.gather(*[fetch_last_events(lid) for lid in ids])
    return [event for batch in results for event in batch]


async def search_team(team_name: str) -> list[dict]:
    """
    Takım adına göre TheSportsDB'de arama yapar.

    Args:
        team_name: Aranacak takım adı (ör: "Galatasaray", "Barcelona").

    Returns:
        Takım bilgilerini içeren dict listesi:
        - name, league, country, stadium, description, badge
        En fazla 5 sonuç döner.
    """
    try:
        data = await _get("searchteams.php", {"t": team_name})
        teams = data.get("teams") or []
        return [
            {
                "name": t.get("strTeam", ""),
                "league": t.get("strLeague", ""),
                "country": t.get("strCountry", ""),
                "stadium": t.get("strStadium", ""),
                "description": t.get("strDescriptionEN", ""),
                "badge": t.get("strBadge", ""),
            }
            for t in teams[:5]
        ]
    except Exception:
        return []


# Önemli lig ID'leri
LEAGUE_IDS = {
    "premier league": "4328",
    "la liga": "4335",
    "serie a": "4332",
    "bundesliga": "4331",
    "ligue 1": "4334",
    "süper lig": "4339",
    "türkiye ligi": "4339",
    "türkiye süper lig": "4339",
    "trendyol süper lig": "4339",
    "champions league": "4480",
    "şampiyonlar ligi": "4480",
    "europa league": "4481",
    "avrupa ligi": "4481",
    "conference league": "5765",
    "konferans ligi": "5765",
}
