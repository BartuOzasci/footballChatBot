"""
run.py — Uygulama Başlatıcı
═══════════════════════════════════════════

Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
Dosya  : run.py
Amaç   : Uvicorn ASGI sunucusunu başlatır. Geliştirme modunda
         --reload aktiftir (dosya değişikliklerinde otomatik yeniden başlatma).
Yazar  : FutbolBot Geliştirici
Tarih  : 2026-02

Kullanım:
    python run.py
    # Tarayıcıda: http://localhost:8000
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
