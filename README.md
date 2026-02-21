# ⚽ FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-LLM-black?logo=ollama&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-06B6D4?logo=tailwindcss&logoColor=white)

FutbolBot, **Ollama** üzerinde çalışan bir büyük dil modeli (LLM) ile güncel futbol haberlerini birleştirerek Türkçe yanıtlar üreten bir chatbot uygulamasıdır.

<p align="center">
  <img src="https://img.icons8.com/emoji/96/soccer-ball-emoji.png" alt="FutbolBot" width="80"/>
</p>

---

## 🎯 Özellikler

| Özellik | Açıklama |
|---------|----------|
| 🤖 **LLM Tabanlı Sohbet** | Ollama üzerinden yerel LLM ile doğal dil işleme |
| ⚡ **Streaming Yanıt** | Typewriter efekti ile parça parça yanıt görüntüleme (SSE) |
| 📰 **Çoklu Haber Kaynağı** | RSS, NewsAPI ve TheSportsDB'den paralel veri çekme |
| 🌍 **Otomatik Çeviri** | İngilizce haberleri Türkçeye çevirerek sunar |
| 🎨 **Modern Arayüz** | Tailwind CSS ile koyu temalı, responsive tasarım |
| 💾 **Akıllı Önbellek** | API çağrılarını minimize eden bellek-içi cache |
| 📱 **Mobil Uyumlu** | Her ekran boyutunda çalışan responsive tasarım |

---

## 📁 Proje Yapısı

```
Chatbot/
├── backend/
│   ├── __init__.py          # Paket tanımı
│   ├── app.py               # FastAPI ana uygulama (endpoint'ler)
│   ├── config.py            # Tüm ayarlar ve sabitler
│   ├── ollama_client.py     # Ollama ile streaming iletişim
│   ├── news_fetcher.py      # RSS beslemeleri çekme modülü
│   ├── news_api.py          # NewsAPI entegrasyonu
│   ├── sports_db.py         # TheSportsDB entegrasyonu
│   ├── news_aggregator.py   # Tüm kaynakları birleştiren toplayıcı
│   └── translator.py        # Ollama ile çeviri modülü
├── frontend/
│   ├── index.html           # Ana sayfa (Tailwind CSS)
│   ├── style.css            # Özel stiller & animasyonlar
│   └── app.js               # İstemci tarafı JS (SSE, typewriter)
├── .env                     # Ortam değişkenleri (API anahtarları)
├── requirements.txt         # Python bağımlılıkları
├── run.py                   # Uygulama başlatıcı
└── README.md                # Bu dosya
```

### Modül Sorumlulukları

| Modül | Görev |
|-------|-------|
| `config.py` | Merkezi konfigürasyon — API URL'leri, model adı, sistem promptu |
| `news_fetcher.py` | RSS beslemelerini **paralel** olarak çeker (BBC, Goal.com, ESPN, SkySports) |
| `news_api.py` | NewsAPI'den haber çeker, önbellek ile API limitini korur |
| `sports_db.py` | TheSportsDB'den maç sonuçları ve takım bilgileri çeker |
| `news_aggregator.py` | Tüm kaynakları `asyncio.gather()` ile paralel çağırır, tekrar edenleri filtreler |
| `ollama_client.py` | Ollama'ya streaming istek gönderir, SSE ile parça parça yanıt döner |
| `translator.py` | Gerektiğinde tek başına İngilizce→Türkçe çeviri yapar |
| `app.py` | FastAPI endpoint'leri, frontend sunumu, SSE streaming |

---

## 🚀 Kurulum

### Ön Gereksinimler

1. **Python 3.11+** — [python.org](https://www.python.org/downloads/)
2. **Ollama** — [ollama.com](https://ollama.com/download)

### 1. Ollama Kurulumu ve Model İndirme

```bash
# Ollama'yı kur (Windows için installer'ı indir: https://ollama.com/download)
# Ardından bir model indir:
ollama pull llama3.2
```

> 💡 Farklı bir model kullanmak istersen `.env` dosyasında `OLLAMA_MODEL` değerini değiştir.
> Önerilen modeller: `llama3.2`, `llama3.1`, `mistral`, `gemma2`

### 2. Projeyi Kur

```bash
# Proje dizinine git
cd Chatbot

# Sanal ortam oluştur
python -m venv venv

# Sanal ortamı aktifleştir
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Windows (CMD):
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# Bağımlılıkları kur
pip install -r requirements.txt
```

### 3. Ortam Değişkenlerini Ayarla (Opsiyonel)

`.env` dosyasını düzenle:

```env
# NewsAPI anahtarı (opsiyonel — almak için: https://newsapi.org/register)
NEWS_API_KEY=senin_api_anahtarin

# Ollama ayarları
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Önbellek süresi (saniye)
CACHE_TTL=300
```

> ⚠️ **Not:** NewsAPI anahtarı olmadan da uygulama çalışır. RSS beslemeleri ve TheSportsDB ücretsiz ve API anahtarı gerektirmez.

### 4. Uygulamayı Başlat

```bash
# Ollama'nın çalıştığından emin ol
ollama serve

# Başka bir terminalde uygulamayı başlat
python run.py
```

Tarayıcında **http://localhost:8000** adresine git. 🎉

---

## 📡 Veri Kaynakları

### RSS Beslemeleri (Sınırsız — Ana Kaynak)
| Kaynak | Açıklama |
|--------|----------|
| BBC Sport Football | İngiltere ve dünya futbolu |
| Goal.com | Global futbol haberleri |
| ESPN FC | Uluslararası futbol |
| SkySports Football | Premier Lig odaklı |

### API Kaynakları (Önbellekli)
| Kaynak | Limit | Açıklama |
|--------|-------|----------|
| NewsAPI | 100 istek/gün | Dünya basınından futbol haberleri |
| TheSportsDB | Sınırsız | Maç sonuçları, takım bilgileri, lig verileri |

---

## 🏗️ Mimari

```
Kullanıcı → [Frontend (HTML/JS)] → [FastAPI Backend] → [Ollama LLM]
                                          ↓
                                    ┌─────┴─────┐
                                    ↓     ↓     ↓
                                  [RSS] [NewsAPI] [SportsDB]
                                    ↓     ↓     ↓
                                    └─────┬─────┘
                                          ↓
                                   [News Aggregator]
                                          ↓
                                   [Ollama + Context]
                                          ↓
                                   [SSE Streaming Response]
                                          ↓
                                   [Typewriter Efekti]
```

### Akış Detayı

1. Kullanıcı mesaj yazar
2. Frontend, mesajı `/api/chat` endpoint'ine POST eder
3. Backend, tüm haber kaynaklarını **paralel** olarak çeker (`asyncio.gather`)
4. Haberler tekilleştirilir ve tek bir bağlam metni oluşturulur
5. Bağlam + kullanıcı sorusu Ollama'ya **streaming** olarak gönderilir
6. Ollama'dan gelen her metin parçası **SSE** ile anlık olarak frontend'e iletilir
7. Frontend, gelen parçaları **typewriter efekti** ile gösterir

---

## 🔧 Yapılandırma

### Farklı Bir Model Kullanma

```env
OLLAMA_MODEL=mistral
```

### Önbellek Süresini Değiştirme

```env
CACHE_TTL=600  # 10 dakika
```

### Yeni RSS Kaynağı Ekleme

[backend/config.py](backend/config.py) dosyasında:

```python
RSS_FEEDS = {
    "BBC Sport": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    # Yeni kaynak ekle:
    "TRT Spor": "https://www.trtspor.com.tr/rss/futbol.xml",
}
```

---

## 💬 Örnek Sorular

- "Bugünkü maç sonuçları neler?"
- "Premier Lig'de son durum nasıl?"
- "Şampiyonlar Ligi'nde neler oldu?"
- "Galatasaray ile ilgili haberler var mı?"
- "Transfer haberleri neler?"
- "La Liga'da son maçlar nasıl bitti?"

---

## 📋 API Endpoint'leri

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| `GET` | `/` | Frontend ana sayfa |
| `GET` | `/api/health` | Sağlık kontrolü (Ollama durumu) |
| `POST` | `/api/chat` | Streaming chat (SSE) |
| `GET` | `/api/team/{name}` | Takım bilgisi |
| `GET` | `/api/league/{name}` | Lig son sonuçları |

### Chat Endpoint Örneği

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Son transfer haberleri neler?", "history": []}'
```

---

## 🛠️ Geliştirme

```bash
# Development modunda çalıştır (auto-reload)
python run.py

# Veya doğrudan uvicorn ile
uvicorn backend.app:app --reload --port 8000
```

---

## 📄 Lisans

Bu proje eğitim amaçlıdır. Özgürce kullanabilir ve geliştirebilirsiniz.

---

<p align="center">
  <strong>⚽ FutbolBot</strong> — Ollama + FastAPI + Tailwind CSS ile yapılmıştır.
</p>
