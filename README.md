# AarogyaVani - Multilingual Telehealth Platform

> **⚠️ IMPORTANT DISCLAIMER:**  
> This application is a prototype built for educational and demonstration purposes only (e.g., college demonstrations). **It is NOT clinically certified, and it MUST NOT be used for real patient treatment, medical diagnosis, or emergency triage.** All medical information, analyses, and chatbot responses provided by this application are synthetic and illustrative. Always consult a qualified healthcare professional in real-life scenarios.

AarogyaVani is a full-stack, role-based telehealth platform designed to bridge language barriers in healthcare. It features separate dashboards for Patients and Doctors, multilingual support (English, Telugu, Hindi), AI-assisted symptom analysis, an intelligent chatbot, and an independent deterministic emergency warning layer.

---

## 📁 Complete Folder Structure

```text
project/
├── backend/
│   ├── alembic/                # Database migration scripts
│   ├── alembic.ini             # Alembic configuration
│   ├── app/
│   │   ├── api/                # API dependencies (Auth, DB)
│   │   ├── core/               # Configuration, security, DB setup
│   │   ├── ml/                 # ML models, training scripts, synthetic datasets
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── routers/            # FastAPI route controllers
│   │   ├── schemas/            # Pydantic validation schemas
│   │   └── services/           # Business logic (AI, STT, TTS, Screener)
│   ├── tests/                  # Pytest backend integration tests
│   ├── main.py                 # FastAPI application entry point
│   ├── requirements.txt        # Python dependencies
│   └── .env.example            # Example backend secrets
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable React UI components
│   │   ├── i18n/               # i18next configuration and localization JSONs
│   │   ├── pages/              # Role-based dashboard pages
│   │   ├── services/           # Axios API integrations
│   │   └── tests/              # Vitest UI tests
│   ├── package.json            # Node.js dependencies
│   ├── vite.config.js          # Vite build configuration
│   └── .env.example            # Example frontend variables
└── README.md                   # This documentation file
```

---

## ⚙️ Installation & Setup Instructions

### Prerequisites
* **Node.js** (v18+ recommended)
* **Python** (v3.10+ recommended)
* **FFmpeg** (Required for Audio/Voice transcription processing)

### 1. Clone & Environment Configuration

**Backend Variables (`backend/.env`):**
Copy the `backend/.env.example` to `backend/.env`:
```env
PROJECT_NAME="AarogyaVani API"
API_V1_PREFIX="/api"
JWT_SECRET="a-long-random-string"
ALLOW_ADMIN_REGISTRATION=true     # local computer only! keep it false/unset online
GEMINI_API_KEY="your-google-gemini-api-key"
# DATABASE_URL is optional. Without it, a local SQLite file is used.
```
*(Set `GEMINI_API_KEY` to enable the Gemini chatbot. Never put it in the frontend or commit it to Git. The real `.env` files are ignored by `.gitignore`; only `.env.example` is uploaded.)*

**Frontend Variables (`frontend/.env`):**
Copy `frontend/.env.example` to `frontend/.env`:
```env
VITE_API_URL=http://localhost:8000/api
```

---

### 2. Backend Setup & Database Migrations

1. Open a terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Mac/Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. **Database Setup (Migrations):**
   The project uses SQLite for local demonstrations. Run Alembic to construct the schema:
   ```bash
   alembic upgrade head
   ```
5. *(Optional)* Load demo doctors and demo accounts into an empty local database:
   ```bash
   python seed_demo_data.py
   ```
   *(Warning: this script deletes all existing tables first. On an online database it refuses to run unless you set `CONFIRM_RESET=yes` and `ADMIN_PASSWORD`.)*

### 3. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```

---

## 🚀 Running the Application

### Start the Backend Server
From the `backend` directory (with your virtual environment activated):
```bash
uvicorn app.main:app --reload
```
The API will be available at: `http://localhost:8000`
Swagger Documentation: `http://localhost:8000/docs`

### Start the Frontend Server
From the `frontend` directory:
```bash
npm run dev
```
The UI will be available at the local URL provided by Vite (usually `http://localhost:5173`).

---

## ☁️ Deployment Notes

| Part | Suggested host | Key settings |
|---|---|---|
| Frontend (`frontend/`) | Vercel or Netlify | Build: `npm run build`, output folder: `dist`, env var `VITE_API_URL=https://YOUR-BACKEND/api` |
| Backend (`backend/`) | Render (or similar) | Build: `pip install -r requirements.txt`, start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Database | PostgreSQL (e.g. Neon) | env var `DATABASE_URL` (the app creates its tables on first start) |

Backend environment variables to set on the host: `JWT_SECRET`, `DATABASE_URL`, `GEMINI_API_KEY`, `CORS_ORIGINS` (your frontend address, e.g. `https://your-app.vercel.app`). Leave `ALLOW_ADMIN_REGISTRATION` unset so strangers cannot create admin accounts. Use Python 3.12 on the host.

Do not run `alembic upgrade head` on an online database that the app already created. The app builds its own tables on startup.

---

## 🧪 Testing Instructions

**Backend Integration Tests (Pytest):**
```bash
cd backend
pytest tests/ -v
```
*(Tip: if tests fail when run together, run each file on its own, e.g. `pytest tests/test_auth.py`. The test files share global state.)*
*(Tests cover JWT Auth, RBAC, Data Isolation, Emergency Overrides, and ML Fallbacks).*

**Frontend UI Tests (Vitest):**
```bash
cd frontend
npm test
```
*(Tests cover i18n fallback rendering, UI components, and Unicode integrity).*

---

## 💾 Database Backup Instructions (SQLite)

Because this project uses SQLite for local demonstrations, the entire database is stored in a single file located at `backend/telehealth.db`.

To create a backup:
1. Ensure the FastAPI backend is temporarily stopped to prevent mid-write corruption.
2. Simply copy the file to a secure backup location:
   ```bash
   # Windows
   copy backend\telehealth.db backend\telehealth_backup.db
   
   # Mac/Linux
   cp backend/telehealth.db backend/telehealth_backup.db
   ```
To restore a backup, rename `telehealth_backup.db` back to `telehealth.db`.

---

## 🛡️ Project Limitations

* **Medical Disclaimer:** The Symptom ML model is trained on a tiny, synthetic dataset and cannot diagnose real medical conditions.
* **Deterministic Emergency Screener:** The emergency warning layer uses exact string matching. It is blind to context (e.g., "I am not having a heart attack" will trigger the emergency warning because "heart attack" is present). This is an intentional fail-safe limitation.
* **SQLite Concurrency:** SQLite is excellent for local demonstrations but will lock the database under heavy concurrent write loads.
* **File Storage:** Medical report uploads are currently stored on the local disk. They are completely synthetic.

## 🔮 Future Improvements

1. **Database Migration:** Migrate from SQLite to PostgreSQL for production-ready concurrency and scaling.
2. **Cloud Storage Integration:** Integrate Google Cloud Storage (GCS) or AWS S3 for secure, encrypted medical report storage.
3. **Advanced ML Pipeline:** Replace the TF-IDF Random Forest model with a medically fine-tuned, robust NLP model (like Med-PaLM) once clinical safety compliance is achieved.
4. **WebRTC Video Calls:** Integrate real-time peer-to-peer video consultations between Patients and Doctors directly within the dashboards.
5. **Real-time Notifications:** Add WebSocket integrations to push instant appointment status updates and chat messages.
