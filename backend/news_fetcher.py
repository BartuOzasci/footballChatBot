"""
news_fetcher.py — RSS Haber Çekme Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/news_fetcher.py
Amaç   : Birden fazla RSS beslemesini (BBC, Sky, Guardian, Türk kaynakları vb.)
         paralel olarak çeker ve standart formatta birleştirir.
         ThreadPoolExecutor ile blocking feedparser çağrıları async hale getirilir.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Bağımlılıklar:
    - feedparser : RSS/Atom beslemelerini parse eder.
    - asyncio    : Paralel çalıştırma için event loop.

Çıktı Formatı (her haber):
    {
        "title"     : str,  # Haber başlığı
        "summary"   : str,  # Haber özeti / açıklama
        "link"      : str,  # Orijinal haber URL'si
        "published" : str,  # ISO 8601 tarih (YYYY-MM-DDTHH:MM:SS)
        "source"    : str,  # Kaynak adı (ör: "BBC Sport")
    }

Notlar:
    - Çalışmayan RSS kaynakları sessizce atlanır, hata fırlatılmaz.
    - Kaynak başına en fazla 20 haber alınır (hafıza ve token tasarrufu).
    - Sonuçlar tarihe göre sıralanır (yeniden eskiye).
"""
import asyncio
import logging
import re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

import feedparser

from backend.config import RSS_FEEDS

# ─── Loglama ───
logger = logging.getLogger(__name__)

# Thread havuzu — RSS kaynakları paralel çekilir
_executor = ThreadPoolExecutor(max_workers=min(len(RSS_FEEDS), 12))

# HTML tag temizleme (modül seviyesinde derlenir, her çağrıda tekrar derlenmez)
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _parse_single_feed(source_name: str, url: str) -> list[dict]:
    """
    Tek bir RSS kaynağını parse eder.

    Args:
        source_name: Kaynak görünen adı (ör: "BBC Sport").
        url: RSS besleme URL'si.

    Returns:
        Standart formatta haber listesi. Hata durumunda boş liste.
    """
    try:
        feed = feedparser.parse(url)

        # Boş veya hatalı feed kontrolü
        if feed.bozo and not feed.entries:
            logger.warning("RSS parse hatası [%s]: %s", source_name, url)
            return []

        articles = []
        for entry in feed.entries[:20]:
            # Tarih çözümleme — birden fazla alan desteği
            published = ""
            for date_field in ("published_parsed", "updated_parsed"):
                date_val = getattr(entry, date_field, None)
                if date_val:
                    try:
                        published = datetime(*date_val[:6]).isoformat()
                    except (TypeError, ValueError):
                        pass
                    break

            # HTML etiketlerini temizle (summary'den)
            raw_summary = getattr(entry, "summary", "") or ""
            clean_summary = _HTML_TAG_RE.sub("", raw_summary).strip() if "<" in raw_summary else raw_summary.strip()

            articles.append({
                "title": getattr(entry, "title", "").strip(),
                "summary": clean_summary[:500],
                "link": getattr(entry, "link", ""),
                "published": published,
                "source": source_name,
            })

        logger.info("RSS OK [%s]: %d haber çekildi", source_name, len(articles))
        return articles

    except Exception as exc:
        logger.error("RSS fetch HATA [%s]: %s", source_name, exc)
        return []


async def fetch_rss_news() -> list[dict]:
    """
    Tüm RSS kaynaklarından haberleri paralel olarak çeker.

    İşleyiş:
        1. Her RSS URL'si için executor'da ayrı thread başlatılır.
        2. asyncio.gather() ile tümü paralel yürütülür.
        3. Sonuçlar tek listede birleştirilir ve tarihe göre sıralanır.

    Returns:
        Tüm kaynaklardan birleştirilmiş ve sıralanmış haber listesi.
    """
    loop = asyncio.get_event_loop()
    tasks = [
        loop.run_in_executor(_executor, _parse_single_feed, name, url)
        for name, url in RSS_FEEDS.items()
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Hata dönen görevleri filtrele, başarılı olanları birleştir
    all_articles = []
    for result in results:
        if isinstance(result, list):
            all_articles.extend(result)
        else:
            logger.error("RSS gather hatası: %s", result)

    # Tarihe göre sırala (yeniden eskiye)
    all_articles.sort(key=lambda x: x.get("published", ""), reverse=True)
    logger.info("Toplam RSS haber: %d (kaynak: %d)", len(all_articles), len(RSS_FEEDS))
    return all_articles
