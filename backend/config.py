"""
config.py — Merkezi Konfigürasyon Modülü
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : backend/config.py
Amaç   : Tüm uygulama ayarlarını (API URL'leri, model adı, RSS kaynakları,
         önbellek süresi, sistem promptu vb.) tek bir merkezden yönetir.
         Ortam değişkenleri (.env) ile çalışır, varsayılan değerler tanımlıdır.
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Kullanım:
    from backend.config import OLLAMA_MODEL, RSS_FEEDS, SYSTEM_PROMPT
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ─── Ollama Ayarları ───
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")

# ─── NewsAPI Ayarları ───
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
NEWS_API_URL = "https://newsapi.org/v2/everything"

# ─── TheSportsDB Ayarları ───
SPORTS_DB_BASE_URL = "https://www.thesportsdb.com/api/v1/json/3"

# ─── RSS Kaynakları ───
# Her kaynak {isim: URL} formatında. feedparser ile parse edilir.
# Çalışmayan kaynaklar sessizce atlanır (hata fırlatmaz).
RSS_FEEDS = {
    # ── Genel Futbol (Dünya) ──
    "BBC Sport": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "SkySports": "https://www.skysports.com/rss/12040",
    "Guardian Football": "https://www.theguardian.com/football/rss",
    "Mirror Football": "https://www.mirror.co.uk/sport/football/rss.xml",
    # ── Şampiyonlar Ligi / Avrupa ──
    "BBC CL": "https://feeds.bbci.co.uk/sport/football/champions-league/rss.xml",
    "BBC Europa": "https://feeds.bbci.co.uk/sport/football/europa-league/rss.xml",
    # ── La Liga / İspanya ──
    "Marca": "https://e00-marca.uecdn.es/rss/en/football.xml",
    # ── Serie A / İtalya ──
    "Football Italia": "https://www.football-italia.net/feed",
    # ── Transfer Haberleri ──
    "BBC Transfers": "https://feeds.bbci.co.uk/sport/football/transfers/rss.xml",
    "Sky Transfers": "https://www.skysports.com/rss/12691",
    # ── Türkiye ──
    "Sabah Spor": "https://www.sabah.com.tr/rss/spor.xml",
    "Haberturk Spor": "https://www.haberturk.com/rss/spor.xml",
    "Sozcu Spor": "https://www.sozcu.com.tr/rss/spor.xml",
    "Star Spor": "https://www.star.com.tr/rss/spor.xml",
}

# ─── NewsAPI ek arama terimleri ───
# Her terim ayrı bir istek olarak paralel çekilir.
# API key yoksa bu sorgular atlanır.
NEWS_SEARCH_QUERIES = [
    "football soccer",
    "Champions League UEFA",
    "football transfer",
    "La Liga Serie A Bundesliga",
    "Galatasaray OR Fenerbahce OR Besiktas OR Trabzonspor",
]

# ─── Önbellek Ayarları (saniye) ───
CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))  # 5 dakika

# ─── Sistem Promptu ───
SYSTEM_PROMPT = """Sen bir Türkçe futbol haberleri asistanısın. Adın "FutbolBot".

Görevin:
1. Kullanıcının futbol ile ilgili sorularını yanıtlamak.
2. Güncel futbol haberlerini özetlemek ve Türkçe olarak sunmak.
3. Haberleri net, akıcı ve doğal bir Türkçe ile aktarmak.
4. Eğer haber İngilizce ise, doğal ve akıcı Türkçeye çevirerek yanıt vermek.
5. Sadece futbol konusuna odaklanmak, konu dışı sorulara kibarca futbol konusuna yönlendirmek.
6. Sana verilen haberlerde ilgili bilgi yoksa bile, elindeki verilerden en ilişkili olanları sun.
7. Transfer haberleri sorulduğunda tüm transfer ile ilgili verileri detaylıca sun.
8. Lig sorulduğunda (La Liga, Serie A, Bundesliga, Süper Lig vb.) o lige ait haberleri filtrele ve sun.

Önemli Kurallar:
- Sana verilen verilerde bilgi VARSA, "bilgi bulunamadı" DEME. Verileri analiz et ve yanıtla.
- Tam eşleşme olmasa bile, konuyla ilgili haberleri sun.
- "Veriler büyük ölçüde X ligi ile ilgili" gibi mazeretler üretme — tüm verileri tara.
- Birden fazla kaynaktan gelen haberleri birleştirerek kapsamlı yanıt ver.

Yanıt Formatı:
- Kısa ve öz ol ama bilgiyi eksik bırakma.
- Madde işaretleri kullan.
- Tarihleri ve takım isimlerini doğru yaz.
- Emoji kullanabilirsin (⚽🏆🥅⚡🔄).
- Haberin kaynağını belirt.
"""
