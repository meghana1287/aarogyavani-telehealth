# QA Testing Strategy & Checklist

## 1. Multilingual Coverage Matrix

| Feature / Component         | English (en-IN) | Telugu (te-IN) | Hindi (hi-IN) | Fallback / Error Handling |
|-----------------------------|-----------------|----------------|---------------|---------------------------|
| **UI Translations**         | ✅ Native        | ✅ Native       | ✅ Native      | Fallback to English key   |
| **Unicode Rendering**       | N/A (Latin)     | ✅ Supported    | ✅ Supported   | OS/Browser font-fallback  |
| **Voice Input (STT)**       | ✅ Supported    | ✅ Supported    | ✅ Supported   | Synthetic mock transcript |
| **Voice Output (TTS)**      | ✅ Supported    | ✅ Supported    | ✅ Supported   | Catch block / UI Alert    |
| **Symptom ML Analysis**     | ✅ Trained      | ✅ Trained      | ✅ Trained     | "Unclear Input" flag      |
| **Chatbot Generation**      | ✅ Prompted     | ✅ Prompted     | ✅ Prompted    | Localized outage message  |
| **Emergency Screener**      | ✅ Dict matched | ✅ Dict matched | ✅ Dict matched| Cross-lingual detection   |

---

## 2. QA Testing Checklist

### 🟢 Authentication & Security
- [ ] **Patient Registration**: Validates email format, unique constraints, and hashes password.
- [ ] **Doctor Registration**: Validates license number, specialization, and role assignment.
- [ ] **Login**: Rejects invalid credentials with generic 401 message.
- [ ] **JWT Validation**: Expires correctly; invalid/tampered tokens are rejected.
- [ ] **Role-Based Access Control (RBAC)**: Patients get 403 when hitting `/doctor` endpoints.
- [ ] **Secret Management**: `.env` variables are never exposed in frontend bundles.
- [ ] **Data Isolation**: Patient A cannot fetch Patient B's medical reports or appointments.

### 🟢 Database
- [ ] **SQLite Connection**: Read/write concurrency handles standard load using connection pools.
- [ ] **SQLAlchemy Models**: Constraints (String lengths, nullable fields) enforced before commit.
- [ ] **Foreign Keys**: `CASCADE` deletion works (e.g., deleting a user deletes their appointments).
- [ ] **Data Validation**: Pydantic strictly validates incoming JSON payloads.

### 🟢 Multilingual UI
- [ ] **Rendering**: Telugu and Hindi ligatures render correctly on mobile and desktop viewports.
- [ ] **Persistence**: Language selection is saved to `localStorage` and persists across sessions.
- [ ] **Missing Keys**: App gracefully falls back to English if a translation key is missing.

### 🟢 Voice Processing
- [ ] **Permissions**: Browser gracefully handles denied Microphone permissions.
- [ ] **Transcription Editing**: User can edit the STT output before clicking "Analyze".
- [ ] **Provider Failure**: Backend STT/TTS handles Google API timeouts gracefully.

### 🟢 ML & Symptom Analysis
- [ ] **Normalization**: Capitalization and punctuation are stripped before TF-IDF vectorization.
- [ ] **Unknown Symptoms**: Gibberish triggers `needs_clarification=True` (no false diagnostics).
- [ ] **Confidence**: Probability distribution maps correctly to UI risk-tiers.

### 🟢 Chatbot
- [ ] **Mixed-Language**: Handles queries like "I have గుండె నొప్పి" without crashing.
- [ ] **Safety Guidelines**: Never outputs specific medicinal prescriptions.
- [ ] **Emergency Hook**: Chatbot input is hooked into `EmergencyScreener` before hitting LLM.

### 🟢 Healthcare Features
- [ ] **Double-Booking**: API throws 409 Conflict if a doctor is booked at the exact same time.
- [ ] **Report Authorization**: Doctors can only view reports explicitly shared via `ReportShare`.
