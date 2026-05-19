# 🌤️ VejrDashboard

Interaktivt vejrdata-analyse- og prognoseværktøj bygget med Python.

Brugeren søger på en by og får vist historiske vejrdata samt en 7-dages prognose som interaktive grafer. En AI-assistent svarer på natursproglige spørgsmål om vejrdataene på dansk.

---

## Funktioner

- **Bysøgning** — søg på enhver by i verden via Open-Meteo Geocoding API
- **Historiske data** — vælg en periode og se daglige temperaturer, nedbør og vindforhold
- **7-dages prognose** — visualiseret som grafer
- **Statistik** — gennemsnit, standardafvigelse, maks/min beregnet med NumPy
- **AI-assistent** — stil spørgsmål på dansk om vejrdataene (via Ollama eller Mistral)

---

## Teknologier

| Teknologi | Rolle |
|---|---|
| **Streamlit** | Frontend — interaktivt dashboard i browseren |
| **FastAPI** | Backend — REST API der henter og behandler data |
| **Pandas** | Strukturering og rensning af vejrdata |
| **NumPy** | Statistiske beregninger (mean, std, sum) |
| **Matplotlib** | Grafer over temperatur, nedbør og vind |
| **Ollama / Mistral** | LLM til natursproglig vejrforklaring på dansk |
| **Open-Meteo API** | Gratis vejrdata og geocoding — ingen API-nøgle krævet |
| **Docker Compose** | Orkestrering af frontend, backend og Ollama |
| **pytest** | Unit tests af databehandling og API-kald |
| **mypy** | Statisk typetjek |
| **ruff** | Kodeanalyse og ensartet kodestil |

---

## Arkitektur

```
┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐
│                 │  HTTP  │                 │  HTTP  │                 │
│  Streamlit      │───────▶│  FastAPI        │───────▶│  Open-Meteo API │
│  (frontend)     │        │  (backend)      │        │  (vejrdata)     │
│  port 8501      │        │  port 8000      │        │                 │
└─────────────────┘        └────────┬────────┘        └─────────────────┘
                                    │ HTTP
                                    ▼
                           ┌─────────────────┐
                           │  Ollama          │
                           │  (LLM, lokalt)  │
                           │  port 11434     │
                           └─────────────────┘
```

Alle tre services kører i Docker-containere og kommunikerer via et internt Docker-netværk.

---

## Kom i gang

### Krav

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installeret og kørende

### 1. Klon projektet

```bash
git clone <dit-repo-url>
cd vejrdashboard
```

### 2. Lav konfigurationsfil

```bash
cp .env.example .env
```

### 3. Start applikationen

```bash
docker compose up --build
```

Første gang tager det et par minutter mens Docker henter og bygger alt.

### 4. Download AI-modellen (kun første gang)

```bash
docker exec vejrdashboard-ollama ollama pull llama3.2
```

### 5. Åbn dashboardet

Gå til [http://localhost:8501](http://localhost:8501) i din browser.

### Stop applikationen

```bash
docker compose down
```

---

## Skift til Mistral (valgfrit)

Hvis du har en [Mistral API-nøgle](https://console.mistral.ai/), kan du bruge den i stedet for Ollama. Åbn `.env` og sæt:

```
LLM_PROVIDER=mistral
MISTRAL_API_KEY=din-nøgle-her
```

Genstart derefter med `docker compose up`.

---

## Tests, typetjek og kodeanalyse

Installer udviklingsafhængigheder (kræver Python 3.12):

```bash
pip install -r requirements-dev.txt
```

Kør unit tests:

```bash
PYTHONPATH=. pytest tests/ -v
```

Kør typetjek med mypy:

```bash
mypy backend/
```

Kør kodeanalyse med ruff:

```bash
ruff check backend/
```

---

## Projektstruktur

```
vejrdashboard/
├── docker-compose.yml          # Orkestrerer alle services
├── .env.example                # Skabelon til konfiguration
├── pyproject.toml              # Konfiguration til ruff, mypy og pytest
├── requirements-dev.txt        # Udviklingsafhængigheder
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                 # FastAPI app med alle endpoints
│   ├── models/
│   │   └── schemas.py          # Pydantic request/response-modeller
│   ├── services/
│   │   ├── geocoding.py        # Open-Meteo Geocoding API
│   │   ├── weather.py          # Open-Meteo historik + prognose
│   │   └── llm.py              # Ollama / Mistral integration
│   └── utils/
│       └── data_processing.py  # Pandas + NumPy databehandling
│
├── frontend/
│   ├── Dockerfile
│   └── app.py                  # Streamlit dashboard
│
└── tests/
    ├── test_data_processing.py  # Tests for Pandas/NumPy-funktioner
    ├── test_geocoding.py        # Tests for geocoding-service
    └── test_weather_api.py      # Tests for vejr-API-kald
```

---

## Data og API

Projektet bruger [Open-Meteo](https://open-meteo.com/) som er et gratis, open-source vejr-API uden behov for API-nøgle:

- **Archive API** — historiske vejrdata tilbage til 1940
- **Forecast API** — prognoser op til 16 dage frem
- **Geocoding API** — konverterer bynavne til koordinater
