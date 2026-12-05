# AI Symptom Analysis: ML Architecture & Safety Design

## 1. Safety & Compliance First (Zero-Diagnostic Rule)
The AI module is explicitly designed **not** to diagnose. It serves as an intelligent triage and informational tool.
* **Emergency Override Pipeline**: A deterministic rule-based engine sits *in front* of the ML model. If critical keywords (e.g., "chest pain", "breathlessness", "గుండె నొప్పి") are detected, the system bypasses standard ML analysis and triggers an immediate "Red Flag" emergency alert.
* **Uncertainty Handling**: A minimum confidence threshold (e.g., 40%) is enforced. If the model's top prediction is below this, it defaults to an "Unclear Input" state, prompting the user for more details rather than guessing randomly.

## 2. ML Workflow Architecture
### A. Data Layer (Synthetic & Safe)
Due to privacy and sandbox constraints, the model will be trained on a strictly controlled, synthetic dataset. 
* Contains structured mappings of raw phrases (in English, Telugu, and Hindi).
* Handles transliterations (e.g., "mujhe bukhar hai") and common misspellings.

### B. Preprocessing & Feature Engineering
* **Vectorization**: TF-IDF (Term Frequency-Inverse Document Frequency) using character n-grams (ranges 3-5). Character n-grams are highly robust against spelling mistakes and transliterations in cross-lingual settings.
* **Normalization**: Input text is lowercased and stripped of excessive punctuation before vectorization.

### C. Model Selection
* **Classifier**: A `RandomForestClassifier` (or `LogisticRegression` for speed/calibration) will be trained. It provides robust probability estimates (`predict_proba`) across informational symptom clusters (e.g., "Respiratory", "Gastrointestinal", "Musculoskeletal").
* **Persistence**: The trained model and TF-IDF vectorizer will be serialized using `joblib` and stored in `backend/app/ml/models/`.

## 3. System Integration
* **Inference Service**: A dedicated `ml_service.py` will load the models into memory on FastAPI startup.
* **Database Tracking**: A new SQLite table (`symptom_logs`) will securely record the sanitized input, detected language, model version, and predicted outcome to audit system performance.
* **Frontend**: The React `SymptomAnalysis.jsx` component will pass the voice-transcribed or typed text to `POST /api/symptoms/analyze` and render the probabilities and safety disclaimers seamlessly.
