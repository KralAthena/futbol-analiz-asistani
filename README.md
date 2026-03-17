# Futbol Analiz Asistanı

Lig ve takım istatistikleri üzerine soru-cevap yapan, AI destekli web uygulaması. Veri RapidAPI futbol API’sinden alınır; cevaplar kural tabanlı motor ve isteğe bağlı yerel LLM (Ollama) ile üretilir.

## Özellikler

- **AI desteği:** Kural tabanlı soru-cevap (lig gol ortalaması, ligde en çok gol atan takım, hangi ligler var) ve isteğe bağlı **yerel LLM (Ollama)** ile veriye dayalı esnek cevaplar. API anahtarı gerekmez.
- Sohbet arayüzü (React) ile soru sorup anında cevap alma
- Backend: FastAPI, SQLite, RapidAPI futbol verisi
- Veri yenileme endpoint’i ile lig/maç verisini güncelleme

## Teknolojiler

| Katman   | Kullanılan |
|----------|------------|
| Frontend | React, TypeScript, Vite, Axios |
| Backend  | FastAPI, SQLAlchemy, Pydantic, httpx |
| Veri     | SQLite, RapidAPI (futbol) |
| AI       | Kural tabanlı QA + isteğe bağlı Ollama (yerel) |

## Kurulum

1. **Gereksinimler:** Node.js, Python 3.10+, RapidAPI hesabı (futbol API’si için).

2. **Proje kökünde `.env` oluştur** (`.env.example` dosyasını kopyalayıp düzenle):
   ```env
   rapidapi_key=YOUR_RAPIDAPI_KEY
   rapidapi_host=free-api-live-football-data.p.rapidapi.com
   ```
   İsteğe bağlı yerel AI için: [backend/OLLAMA.md](backend/OLLAMA.md).

3. **Backend:**
   ```bash
   cd backend
   pip install -r ../requirements.txt
   uvicorn app.main:app --reload --app-dir .
   ```
   Veya proje kökünden: `uvicorn app.main:app --reload --app-dir backend`

4. **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Vite proxy ile API istekleri backend’e yönlendirilir.

5. Tarayıcıda uygulamayı açıp bir soru yaz (örn. “En golcü lig hangisi?”, “Hangi ligler var?”). Önce **Veri yenile** (veya `/api/refresh-data`) ile veri doldurulmalıdır.

## Proje yapısı

```
python_proje3/
├── backend/
│   ├── app/
│   │   ├── ai/           # QA motoru + yerel LLM (Ollama)
│   │   ├── api/          # FastAPI route’lar
│   │   ├── core/         # Config
│   │   ├── db/           # Modeller ve session
│   │   └── services/     # Futbol API, veri yenileme, istatistik
│   └── OLLAMA.md         # Yerel AI kurulumu
├── frontend/
│   └── src/              # React uygulaması
├── .env.example
└── requirements.txt
```

## API özeti

| Method | Endpoint            | Açıklama                    |
|--------|---------------------|-----------------------------|
| GET    | `/api/health`       | Sağlık kontrolü             |
| POST   | `/api/ask`          | Soru gönder, cevap + bullets al |
| POST   | `/api/refresh-data` | Lig/maç verisini yenile     |
| GET    | `/api/test-football-api?query=Messi` | RapidAPI test |

## Lisans

Proje eğitim/portfolyo amaçlıdır.
