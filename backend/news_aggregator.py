"""
news_aggregator.py — Haber Toplayıcı Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/news_aggregator.py
Amaç   : Tüm haber kaynaklarını (RSS, NewsAPI) tek bir merkezden
         paralel olarak çeker, tekrar edenleri filtreler ve Ollama'ya
         gönderilebilecek tek bir bağlam metnine dönüştürür.
         Ayrıca takım ve lig bazında odaklı sorgular sunar.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Veri Akışı:
    RSS Feeds \                          Tekilleştirme
    NewsAPI    >  asyncio.gather()  →  (set lookup)  →  Metin Blogu
    SportsDB  /                          Birleştirme
"""
import asyncio
import logging

from backend.news_fetcher import fetch_rss_news
from backend.news_api import fetch_all_news_queries
from backend.sports_db import fetch_last_events, fetch_multiple_leagues, search_team, LEAGUE_IDS

# ─── Loglama ───
logger = logging.getLogger(__name__)


async def gather_all_news(query: str = "football") -> str:
    """
    Tüm kaynaklardan haberleri paralel çeker ve Ollama'ya gönderilebilecek
    tek bir bağlam metnine dönüştürür.

    Kaynaklar:
        - RSS beslemeleri (BBC, Sky, Guardian, Türk medyası, transfer odaklı)
        - NewsAPI (football, Champions League, transfer, Türk takımları)

    Args:
        query: Kullanıcının orijinal sorusu (ileride filtreleme için).

    Returns:
        Tüm haberlerin birleştirilmiş, tekilleştirilmiş metin hali.
        Her satır: "- [Kaynak] Başlık: Özet" formatında.
    """
    # Paralel çağrı — tüm kaynaklar aynı anda
    rss_task = fetch_rss_news()
    news_api_task = fetch_all_news_queries()

    rss_news, api_news = await asyncio.gather(
        rss_task, news_api_task
    )

    all_items = rss_news + api_news

    if not all_items:
        return "Şu anda güncel futbol haberi bulunamadı."

    # Başlık bazında tekilleştirme (set ile O(1) lookup)
    seen_titles: set[str] = set()
    unique_items: list[dict] = []
    for item in all_items:
        title_key = item["title"].strip().lower()
        if title_key and title_key not in seen_titles:
            seen_titles.add(title_key)
            unique_items.append(item)

    # En fazla 40 haber ile sınırla (geniş kapsam için artırıldı)
    unique_items = unique_items[:40]

    logger.info("Aggregator: %d benzersiz haber (toplam: %d)", len(unique_items), len(all_items))

    # Tek seferde string oluştur
    lines = [
        f"- [{item['source']}] {item['title']}: {item['summary']}"
        for item in unique_items
    ]

    return "\n".join(lines)


async def get_team_info(team_name: str) -> str:
    """
    Takım bilgisi çeker ve insan okunabilir metin olarak döner.

    Args:
        team_name: Aranacak takım adı (ör: "Galatasaray").

    Returns:
        Takım detaylarını içeren formatlı metin.
        Bulunamazsa bilgilendirme mesajı.
    """
    teams = await search_team(team_name)
    if not teams:
        return f"'{team_name}' adlı takım bulunamadı."

    parts = []
    for t in teams:
        parts.append(
            f"⚽ {t['name']} | {t['league']} | {t['country']}\n"
            f"   Stadyum: {t['stadium']}\n"
            f"   {(t['description'] or '')[:300]}"
        )
    return "\n\n".join(parts)


async def get_league_results(league_name: str) -> str:
    """
    Belirli bir ligin son maç sonuçlarını çeker.

    Args:
        league_name: Lig adı (ör: "süper lig", "la liga", "champions league").
                     LEAGUE_IDS sözlüğünde eşleştirilerek ID'ye çevrilir.

    Returns:
        Formatlı maç sonuçları metni (en fazla 10 maç).
    """
    league_id = LEAGUE_IDS.get(league_name.lower().strip(), "4328")
    events = await fetch_last_events(league_id)
    if not events:
        return f"'{league_name}' ligi için sonuç bulunamadı."

    lines = [f"- {e['title']} ({e['summary']})" for e in events[:10]]
    return "\n".join(lines)
