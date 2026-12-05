# Multilingual Voice-Enabled Telehealth Platform - System Architecture & Specification

## 1. Executive Summary
The **Multilingual Voice-Enabled Telehealth Platform Using ML and Generative AI** is a robust, privacy-conscious clinical triage and consultation assistant designed for college-level research and demonstration. It supports **English (`en-IN`)**, **Telugu (`te-IN`)**, and **Hindi (`hi-IN`)**.

### Fundamental Engineering & Safety Principles
1. **Clean Monolithic Architecture**: Simple, cohesive two-tier architecture (React + Vite SPA frontend, Python + FastAPI backend). No microservice sprawl, container orchestration complexity, or external managed cloud databases.
2. **Local Persistence with SQLite + SQLAlchemy + Alembic**: Local file-based database (`telehealth.db`) with full ACID compliance, version-controlled migrations via Alembic, and zero dependency on Supabase/Firebase.
3. **Clinical Decision Support Only (Non-Diagnostic)**: The system strictly provides triage risk stratification and informational suggestions. It never claims to provide medical diagnoses or prescriptions.
4. **Verbatim Transcript & Script Preservation**: The user's original speech transcript and manual corrections are preserved immutably alongside the language tag in original script (Telugu, Devanagari, or Latin).
5. **Entity Normalization Over Blind Translation**: Machine translation is never used as direct input to the ML classifier. Multilingual prose is normalized into canonical clinical tokens first.
6. **Isolated Emergency Safety Layer**: Deterministic tripwire regex rules run in `< 50ms` in English, Telugu, and Hindi, independently of external LLM or ML calls.
7. **Strictly Synthetic Data**: 100% of patient records, doctor profiles, and ML training sets are synthetic.

---

## 2. Technology Stack & Design Decisions

| Component | Selected Technology | Rationale & Architectural Choice |
|---|---|---|
| **Frontend** | React 18 + Vite | Fast HMR, lightweight bundle, responsive Tailwind CSS styling, Lucide icons. |
| **Backend** | Python 3.10+ + FastAPI | High-performance async ASGI server, automatic OpenAPI/Swagger docs, native Pydantic validation. |
| **Database** | SQLite + SQLAlchemy ORM | Local, zero-configuration, file-based relational database (`telehealth.db`). Zero external dependencies. |
| **Migrations** | Alembic | Production-grade, versioned schema migrations tracking schema evolution. |
| **ML Engine** | Scikit-learn (`RandomForestClassifier`) | Fast, interpretable, deterministic risk tier and correlated condition classification on canonical feature vectors. |
| **Generative AI** | Google Gemini API (via `google-genai`) | Clinical entity extraction into canonical JSON, empathetic patient advice in native scripts, and code-switching comprehension. |
| **Auth & Security** | JWT + `passlib` (bcrypt) | Stateless authentication, Role-Based Access Control (`patient`, `doctor`, `admin`), secure salted password hashing. |
| **Speech-to-Text (STT)** | Web Speech API + FastAPI Fallback | Browser-native speech recognition with BCP-47 language tags; backend multimodal audio fallback. |
| **Text-to-Speech (TTS)** | Web Speech API (`SpeechSynthesis`) | Browser-native voice output in `en-IN`, `te-IN`, `hi-IN` with configurable voice and pitch. |
| **Configuration** | `python-dotenv` & `.env` | All secrets, API keys, and environment toggles loaded via environment variables. |

---

## 3. Proposed Project Directory Structure

```
project/
├── docs/
│   └── architecture.md               # This architectural specification
├── backend/
│   ├── alembic/                      # Alembic migration scripts
│   │   ├── env.py
│   │   └── versions/
│   ├── alembic.ini                   # Alembic configuration
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app entry point, middleware, CORS
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Pydantic BaseSettings loading .env
│   │   │   ├── database.py           # SQLAlchemy engine, SessionLocal, Base
│   │   │   └── security.py           # JWT generation/decoding, bcrypt password hashing
│   │   ├── models/                   # SQLAlchemy ORM models
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # User & DoctorProfile models
│   │   │   ├── assessment.py         # SymptomAssessment & Transcript metadata
│   │   │   ├── appointment.py        # Appointment scheduling model
│   │   │   ├── report.py             # MedicalReport model
│   │   │   ├── chat.py               # ChatSession & ChatMessage models
│   │   │   └── emergency.py          # EmergencyAlert model
│   │   ├── schemas/                  # Pydantic schemas for request/response validation
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── symptom.py
│   │   │   ├── chat.py
│   │   │   ├── appointment.py
│   │   │   ├── report.py
│   │   │   └── emergency.py
│   │   ├── routers/                  # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # Patient & Doctor registration and login
│   │   │   ├── symptoms.py           # Symptom analysis, transcript ingestion, ML inference
│   │   │   ├── chat.py               # Multilingual conversational triage chatbot
│   │   │   ├── voice.py              # Audio transcribe & synthesis fallback
│   │   │   ├── appointments.py       # Appointment booking & status management
│   │   │   ├── doctor.py             # Doctor dashboard & review endpoints
│   │   │   ├── reports.py            # Medical report generation
│   │   │   └── emergency.py          # Emergency trigger & alert acknowledgment
│   │   ├── services/                 # Core business & AI logic
│   │   │   ├── __init__.py
│   │   │   ├── emergency_service.py  # Deterministic regex red-flag tripwire
│   │   │   ├── normalization_service.py # LLM-driven clinical concept extraction
│   │   │   ├── ml_service.py         # Scikit-learn inference on canonical vectors
│   │   │   ├── gemini_service.py     # Gemini client for chat, advice & transcription
│   │   │   └── voice_service.py      # Audio processing helpers
│   │   └── ml/                       # Machine Learning training & artifacts
│   │       ├── __init__.py
│   │       ├── synthetic_data.py     # Synthetic clinical dataset generator (1000+ records)
│   │       ├── train_model.py        # Model training script
│   │       └── artifacts/
│   │           ├── triage_model.joblib # Trained Random Forest model
│   │           ├── vectorizer.joblib  # 45-feature canonical symptom vectorizer
│   │           └── metadata.json      # Model performance metrics & feature catalog
│   ├── tests/                        # Backend unit & integration tests
│   ├── .env.example                  # Template for environment variables
│   ├── requirements.txt              # Backend Python dependencies
│   └── seed_data.py                  # Database seeder for synthetic doctors and patients
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── common/               # Navbar, Footer, LanguageSelector, ProtectedRoute, AlertBanner
│   │   │   ├── voice/                # VoiceRecorder, TranscriptEditorModal, AudioWaveform, AudioPlayer
│   │   │   ├── symptoms/             # SymptomWizard, SymptomCard, RiskBadge, ConditionSummary
│   │   │   ├── chat/                 # ChatWidget, MessageBubble, ChatInput
│   │   │   ├── dashboard/            # PatientOverview, DoctorOverview, AppointmentList
│   │   │   └── emergency/            # EmergencySOSModal, EmergencyContactCard
│   │   ├── context/
│   │   │   ├── AuthContext.jsx       # User auth state, role, JWT token persistence
│   │   │   └── LanguageContext.jsx   # Selected language ('en-IN', 'te-IN', 'hi-IN'), i18n helper
│   │   ├── hooks/
│   │   │   ├── useSpeechRecognition.js # Web Speech API STT hook with language parameter
│   │   │   └── useSpeechSynthesis.js   # Web Speech API TTS hook for native voice playback
│   │   ├── i18n/
│   │   │   ├── en.json               # English translations
│   │   │   ├── te.json               # Telugu translations (తెలుగు)
│   │   │   └── hi.json               # Hindi translations (हिन्दी)
│   │   ├── pages/
│   │   │   ├── Home.jsx              # Landing page
│   │   │   ├── PatientLogin.jsx
│   │   │   ├── PatientRegister.jsx
│   │   │   ├── DoctorLogin.jsx
│   │   │   ├── DoctorRegister.jsx
│   │   │   ├── PatientDashboard.jsx  # Patient view: symptoms, history, appointments, reports
│   │   │   ├── DoctorDashboard.jsx   # Doctor view: triage review, transcripts, reports
│   │   │   ├── SymptomChecker.jsx    # Voice/Text symptom assessment page
│   │   │   ├── AppointmentBooking.jsx
│   │   │   ├── MedicalReports.jsx
│   │   │   └── EmergencyView.jsx
│   │   ├── services/
│   │   │   └── api.js                # Axios client with JWT interceptor
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css                 # Tailwind CSS directives
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
└── README.md
```

---

## 4. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client ["Frontend (React + Vite SPA)"]
        UI["Tailwind CSS Multilingual UI"]
        LangContext["Language Context ('en-IN', 'te-IN', 'hi-IN')"]
        WebSTT["Web Speech API (STT)"]
        ReviewModal["Transcript Review & Editor Modal"]
        WebTTS["Web Speech API (TTS Output)"]
    end

    subgraph Backend ["FastAPI Monolith Backend (app/)"]
        subgraph SecurityLayer ["Security & Routing"]
            CORS["CORS & Request Validation"]
            JWT["JWT Authentication & RBAC"]
        end

        subgraph Routers ["FastAPI Routers"]
            R_Auth["/api/auth"]
            R_Sym["/api/symptoms"]
            R_Chat["/api/chat"]
            R_Voice["/api/voice"]
            R_Appt["/api/appointments"]
            R_Doc["/api/doctor"]
            R_Rep["/api/reports"]
            R_Emerg["/api/emergency"]
        end

        subgraph CoreLogic ["Business & Clinical Safety Logic"]
            Tripwire["Emergency Tripwire Engine (Sub-50ms Regex)"]
            Extractor["Concept Normalizer (Gemini API)"]
            ML["ML Risk Classifier (Scikit-Learn)"]
            GenAdvice["Localized Advice Generator (Gemini API)"]
        end
    end

    subgraph Persistence ["Data Tier (SQLite + SQLAlchemy)"]
        SQLiteDB[("SQLite Database: telehealth.db")]
        Alembic["Alembic Migrations"]
    end

    subgraph ExternalAI ["External Generative AI"]
        GeminiAPI["Google Gemini API (via google-genai)"]
    end

    UI --> WebSTT
    WebSTT --> ReviewModal
    ReviewModal --> R_Sym
    UI --> R_Chat
    UI --> R_Auth
    UI --> R_Appt

    R_Sym --> Tripwire
    Tripwire -- "Emergency Red-Flag" --> R_Emerg
    Tripwire -- "Safe" --> Extractor
    Extractor --> GeminiAPI
    Extractor --> ML
    ML --> GenAdvice
    GenAdvice --> GeminiAPI
    GenAdvice --> UI
    UI --> WebTTS

    Routers --> SQLiteDB
    Alembic -.-> SQLiteDB
```

---

## 5. End-to-End Voice & Symptom Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor Patient as Patient
    participant UI as React UI
    participant STT as Web Speech API
    participant Review as Review/Edit Modal
    participant API as FastAPI Backend
    participant RedFlag as Emergency Tripwire
    participant Gemini as Gemini AI
    participant ML as Scikit-Learn (Random Forest)
    participant DB as SQLite (telehealth.db)
    participant TTS as Web Speech TTS

    Patient->>UI: Selects Language (e.g. Telugu: 'te-IN')
    Patient->>UI: Clicks Microphone Button & Speaks
    UI->>STT: Starts listening with recognition.lang = 'te-IN'
    STT-->>UI: Returns raw transcript in Telugu script
    
    UI->>Review: Opens Review & Edit Modal
    Note over Patient, Review: Step 4: Patient inspects and corrects any transcription errors
    Patient->>Review: Edits text if needed & clicks "Submit"
    
    Review->>API: POST /api/symptoms/analyze { original_transcript, corrected_transcript, language: 'te-IN' }
    
    API->>DB: Save immutable record (original_transcript, corrected_transcript, 'te-IN')
    
    API->>RedFlag: Scan corrected transcript with Telugu/Hindi/English emergency regex
    alt Emergency Keyword Detected (Tripwire)
        RedFlag-->>API: EMERGENCY DETECTED (Immediate Alert)
        API->>DB: Insert EmergencyAlert record
        API-->>UI: Return Emergency Payload (Priority: CRITICAL)
        UI->>Patient: Full-screen Red Alert + 108/112 Quick Call + Localized Speech Alert
    else No Emergency Detected
        API->>Gemini: Prompt with transcript -> Extract Canonical Concepts JSON
        Gemini-->>API: { canonical_symptoms: ["fever", "cough_dry"], duration_days: 3, severity: "mild" }
        
        API->>ML: Vectorize canonical tokens into 45-dim binary vector -> Run Classifier
        ML-->>API: Predicted Risk Tier (e.g. 'routine') & Correlated Conditions
        
        API->>Gemini: Generate patient-facing explanation & care guidance in Telugu
        Gemini-->>API: Localized explanation with non-diagnostic triage disclaimers
        
        API->>DB: Update assessment record with canonical tokens, ML score & advice
        API-->>UI: Return full assessment JSON
        
        UI->>Patient: Displays Telugu advice, condition likelihoods, and triage level
        opt Spoken Audio Requested
            UI->>TTS: Invoke SpeechSynthesis(voice='te-IN', text=localized_advice)
            TTS-->>Patient: Speaks advice clearly in Telugu
        end
    end
```

---

## 6. Detailed Architectural Decisions

### 6.1 Voice Processing & Verification Workflow
1. **Explicit Language Selection**: User selects language (`en-IN`, `te-IN`, `hi-IN`) from the header dropdown. All UI strings and speech recognition parameters adapt immediately.
2. **Speech-to-Text Ingestion**: Browser Web Speech API listens with the specified language locale. Interim transcripts provide real-time visual feedback.
3. **Mandatory Patient Review & Edit**: Before any clinical computation occurs, the transcribed text is displayed in a prominent **Transcript Editor Modal**. The patient can review, type to fix medical names or dialect nuances, or choose to re-record.
4. **Verbatim Preservation**: Both the initial audio transcript (`original_transcript`) and the patient-verified transcript (`corrected_transcript`) are saved to the database. The original language code and script are never discarded or translated into English in place.
5. **Text-to-Speech Output**: Upon receiving the AI triage response, the patient can click "Listen" to trigger speech synthesis in their native language with natural pacing.

### 6.2 Normalization vs. Machine Translation: The Critical Distinction
- **Why Blind Translation is Avoided**:
  - Medical terminology and Indian cultural metaphors do not translate literally.
  - In Telugu: *"గుండెల్లో మంట"* literally translates to *"fire in the heart"*, which colloquial speakers use for **heartburn / acid reflux**, not cardiac arrest.
  - In Hindi: *"जी घबराना"* means **anxiety / restlessness**, but naive translation may render it as heart disease.
- **Canonical Concept Normalization Strategy**:
  - We define a controlled clinical vocabulary of 45 standardized medical tokens (e.g., `chest_pain_crushing`, `burning_sensation_substernal`, `cough_dry`, `fever_high`, `dysuria`, etc.).
  - Generative AI is used strictly as an **Entity Extractor & Semantic Normalizer**, converting multilingual colloquial phrasing into exact canonical token sets.
  - The Scikit-learn classifier operates **exclusively** on this standardized binary feature vector $[0, 1, 0, 0, 1, \dots]$.

### 6.3 Isolated Emergency Safety Layer
- **Architecture**: A zero-latency, deterministic safety gate placed in front of all AI and ML models.
- **Execution**: Runs in `< 50ms` using pre-compiled regex dictionaries covering life-threatening conditions in English, Telugu, and Hindi:
  - English: `chest pain`, `radiating to left arm`, `difficulty breathing`, `unconscious`, `severe bleeding`, `stroke`.
  - Telugu: `గుండె నొప్పి`, `శ్వాస ఆడకపోవడం`, `స్పృహ తప్పడం`, `రక్తం కారడం`, `పక్షవాతం`.
  - Hindi: `छाती में तेज दर्द`, `सांस लेने में भारी तकलीफ`, `बेहोश`, `खून बहना`, `लकवा`.
- **Immediate Action**:
  - Triggers an instant full-screen emergency modal with one-touch calling for **108 (Ambulance)** and **112 (National Emergency)**.
  - Generates an immediate high-priority audio alert in the patient's language.
  - Creates a critical alert log in SQLite for attending doctors.
  - Blocks non-urgent appointment booking and directs the patient to the nearest emergency facility.

### 6.4 SQLite Database Schema & Audit Metadata (SQLAlchemy)

The database schema is designed with SQLAlchemy ORM and managed via Alembic:

- **`users`**: `id` (Integer/UUID), `email`, `hashed_password`, `role` (`'patient' | 'doctor' | 'admin'`), `full_name`, `phone`, `preferred_language` (`'en-IN' | 'te-IN' | 'hi-IN'`), `created_at`.
- **`doctor_profiles`**: `id`, `user_id` (FK to `users`), `specialization`, `license_number`, `languages_spoken` (JSON list), `is_available` (Boolean), `clinic_address`.
- **`symptom_assessments`**:
  - Ingestion: `patient_id` (FK), `input_modality` (`'voice' | 'text'`), `input_language` (`'en-IN' | 'te-IN' | 'hi-IN'`).
  - Transcripts: `original_transcript` (Text), `corrected_transcript` (Text).
  - Canonical Data: `canonical_symptoms` (JSON list of tokens), `symptom_attributes` (JSON: severity, duration).
  - ML Output: `ml_model_version`, `predicted_risk_tier` (`'routine' | 'moderate' | 'urgent' | 'emergency'`), `top_predicted_conditions` (JSON).
  - Generative AI Output: `ai_response_language`, `ai_response_text`, `ai_disclaimer_version`.
  - Safety: `is_emergency` (Boolean), `emergency_reason`.
- **`emergency_alerts`**: `id`, `assessment_id` (FK), `patient_id` (FK), `language`, `trigger_type` (`'regex_tripwire' | 'llm_extraction' | 'manual_sos'`), `trigger_detail`, `status` (`'active' | 'handled'`), `created_at`.
- **`appointments`**: `id`, `patient_id` (FK), `doctor_id` (FK), `assessment_id` (FK nullable), `appointment_time`, `status` (`'scheduled' | 'completed' | 'cancelled'`), `consultation_notes`.
- **`medical_reports`**: `id`, `assessment_id` (FK), `patient_id` (FK), `doctor_id` (FK), `summary_english` (Doctor review), `summary_patient_language` (Patient copy), `patient_language`, `created_at`.
- **`chat_sessions` & `chat_messages`**: `id`, `session_id`, `user_id`, `sender_type` (`'patient' | 'assistant'`), `language`, `message_text`, `modality`.

### 6.5 Synthetic Data Strategy & Non-Diagnostic Guardrails
1. **Synthetic Clinical Dataset**:
   - `backend/app/ml/synthetic_data.py` generates 1,200 synthetic clinical cases across 15 common primary care conditions (Common Cold, Acute Bronchitis, Migraine, Acid Peptic Disease, Tension Headache, Allergic Rhinitis, Viral Gastroenteritis, UTI, etc.).
   - Each case maps canonical symptom flags to risk tiers and conditions with clinical plausibility.
2. **Model Training**:
   - `backend/app/ml/train_model.py` trains a Scikit-learn `RandomForestClassifier` on the canonical 45-feature matrix.
   - Evaluates multiclass accuracy, precision, recall, and logs metrics to `metadata.json`.
3. **Medical Disclaimer Enforcement**:
   - Every UI screen, report, chat message, and audio summary contains a mandatory disclaimer:
     > *"This platform is an AI triage and decision-support tool. It does not provide medical diagnosis or replace consultation with a qualified doctor."*

---

## 7. Next Steps After Approval
1. Initialize backend environment (`FastAPI`, `SQLAlchemy`, `Alembic`, `requirements.txt`, `.env.example`).
2. Implement synthetic data generation and train the Scikit-learn ML model.
3. Build the core services (Emergency Tripwire, Gemini Normalizer, ML inference, Auth).
4. Implement the React + Vite frontend with the multilingual voice pipeline, transcript editor, and dashboards.
5. Seed initial synthetic data and verify all flows across English, Telugu, and Hindi.
