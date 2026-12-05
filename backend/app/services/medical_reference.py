"""
Medical Reference Knowledge Base
=================================
A curated symptom → condition → specialist mapping based on standard
clinical practice. This serves as the "ground truth" layer that:

1. Validates dataset candidates (filters out nonsensical synthetic matches)
2. Provides clinically accurate fallback conditions when no LLM is available
3. Maps each condition to the correct medical specialist

The synthetic Healthcare CSV dataset contains randomly assigned symptom-disease
pairs (e.g. "rash" → "Stroke"). This module ensures the system NEVER returns
such absurd results regardless of whether Gemini is available.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class MedicalCondition:
    """A clinically plausible condition for a set of symptoms."""
    name: str
    specialist: str
    description: str
    key_symptoms: List[str]
    follow_up_questions: List[str] = field(default_factory=list)
    urgency: str = "routine"


# ─────────────────────────────────────────────────────────────────────
#  SYMPTOM → CONDITION REFERENCE
#  Each key is a canonical symptom (lowercase). The value is a list of
#  MedicalCondition objects ordered by clinical likelihood.
# ─────────────────────────────────────────────────────────────────────

SYMPTOM_CONDITIONS: Dict[str, List[MedicalCondition]] = {
    # ── Skin / Dermatological ─────────────────────────────────────────
    "rash": [
        MedicalCondition(
            name="Contact Dermatitis",
            specialist="Dermatologist",
            description="Skin inflammation caused by contact with an irritant or allergen, commonly appearing on hands.",
            key_symptoms=["rash", "itching", "redness", "swelling"],
            follow_up_questions=[
                "Did you recently use any new soaps, detergents, or chemicals?",
                "Is the rash itchy, burning, or painful?",
                "How long have you had the rash?",
                "Has the rash spread to other areas?",
            ],
        ),
        MedicalCondition(
            name="Eczema (Atopic Dermatitis)",
            specialist="Dermatologist",
            description="A chronic skin condition causing dry, itchy, inflamed patches, often on hands and arms.",
            key_symptoms=["rash", "itching", "dry skin", "redness"],
            follow_up_questions=[
                "Do you have a history of allergies or asthma?",
                "Is the skin dry, cracked, or flaky?",
                "Does the rash come and go, or is it constant?",
            ],
        ),
        MedicalCondition(
            name="Fungal Skin Infection",
            specialist="Dermatologist",
            description="A skin infection caused by fungi, presenting as red, itchy, ring-shaped rashes.",
            key_symptoms=["rash", "itching", "redness", "ring-shaped lesion"],
            follow_up_questions=[
                "Is the rash circular or ring-shaped?",
                "Have you been in contact with animals or damp environments?",
                "Is the area warm or moist?",
            ],
        ),
    ],
    "skin rash": [  # alias
        MedicalCondition(
            name="Contact Dermatitis",
            specialist="Dermatologist",
            description="Skin inflammation from irritant or allergen contact.",
            key_symptoms=["rash", "itching", "redness"],
            follow_up_questions=["Did you recently use any new products on your skin?"],
        ),
    ],
    "itching": [
        MedicalCondition(
            name="Allergic Dermatitis",
            specialist="Dermatologist",
            description="Skin irritation from an allergic reaction.",
            key_symptoms=["itching", "rash", "redness"],
            follow_up_questions=[
                "Is the itching localized or all over?",
                "Have you started any new medications recently?",
            ],
        ),
        MedicalCondition(
            name="Urticaria (Hives)",
            specialist="Dermatologist",
            description="Raised, itchy welts on the skin, often triggered by allergens.",
            key_symptoms=["itching", "rash", "swelling"],
            follow_up_questions=["Did you eat anything unusual recently?"],
        ),
    ],

    # ── Respiratory ───────────────────────────────────────────────────
    "runny nose": [
        MedicalCondition(
            name="Common Cold",
            specialist="General Physician",
            description="Viral upper respiratory infection causing runny nose, nasal congestion, sneezing, and mild throat irritation.",
            key_symptoms=["runny nose", "sneezing", "sore throat", "cough", "fatigue"],
            follow_up_questions=[
                "How many days have you had the cold?",
                "Do you have a fever, body aches, or sore throat?",
                "Is the nasal discharge clear, yellow, or green?",
            ],
        ),
        MedicalCondition(
            name="Allergic Rhinitis",
            specialist="Allergist",
            description="Allergic response to airborne allergens causing persistent runny nose, sneezing, and itchy eyes.",
            key_symptoms=["runny nose", "sneezing", "itching", "watery eyes"],
            follow_up_questions=[
                "Do you notice symptoms worsen around dust, pollen, or pets?",
                "Are your eyes also itchy or watery?",
            ],
        ),
        MedicalCondition(
            name="Acute Sinusitis",
            specialist="ENT Specialist",
            description="Inflammation of sinus cavities leading to nasal congestion, facial pressure, and runny nose.",
            key_symptoms=["runny nose", "headache", "facial pressure", "fever"],
            follow_up_questions=[
                "Do you have pain or pressure around your cheeks or forehead?",
                "Has the runny nose lasted for more than 10 days?",
            ],
        ),
    ],
    "cold": [
        MedicalCondition(
            name="Common Cold",
            specialist="General Physician",
            description="Viral upper respiratory infection causing runny nose, sneezing, sore throat, and mild cough.",
            key_symptoms=["runny nose", "sneezing", "sore throat", "cough", "fatigue"],
            follow_up_questions=[
                "How many days have you had the cold?",
                "Do you have a fever or body aches?",
                "Are you experiencing throat pain or coughing?",
            ],
        ),
        MedicalCondition(
            name="Influenza (Flu)",
            specialist="General Physician",
            description="Viral respiratory infection with sudden fever, chills, body ache, and cold symptoms.",
            key_symptoms=["fever", "cough", "muscle pain", "fatigue", "runny nose"],
            follow_up_questions=[
                "Did your symptoms start very suddenly?",
                "Do you have high fever and severe body pain?",
            ],
        ),
        MedicalCondition(
            name="Allergic Rhinitis",
            specialist="Allergist",
            description="Allergic reaction causing sneezing, nasal discharge, and congestion.",
            key_symptoms=["runny nose", "sneezing", "itching"],
            follow_up_questions=["Do you have allergies or seasonal flare-ups?"],
        ),
    ],
    "sneezing": [
        MedicalCondition(
            name="Allergic Rhinitis",
            specialist="Allergist",
            description="Allergic reaction causing sneezing, runny nose, and nasal itching.",
            key_symptoms=["sneezing", "runny nose", "itching"],
            follow_up_questions=["Is sneezing triggered by dust, pollen, or cold air?"],
        ),
        MedicalCondition(
            name="Common Cold",
            specialist="General Physician",
            description="Upper respiratory viral infection causing sneezing and nasal drip.",
            key_symptoms=["sneezing", "runny nose", "sore throat"],
            follow_up_questions=["Do you have a sore throat or runny nose?"],
        ),
    ],
    "cough": [
        MedicalCondition(
            name="Upper Respiratory Infection",
            specialist="General Physician",
            description="Common cold or viral infection of the upper airways.",
            key_symptoms=["cough", "sore throat", "runny nose", "fever"],
            follow_up_questions=[
                "Is the cough dry or producing mucus?",
                "How long have you had the cough?",
                "Do you have a sore throat or runny nose?",
            ],
        ),
        MedicalCondition(
            name="Bronchitis",
            specialist="Pulmonologist",
            description="Inflammation of the bronchial tubes causing persistent cough.",
            key_symptoms=["cough", "mucus", "chest discomfort", "fatigue"],
            follow_up_questions=[
                "Is the cough getting worse?",
                "Are you coughing up colored mucus?",
            ],
        ),
        MedicalCondition(
            name="Pneumonia",
            specialist="Pulmonologist",
            description="Lung infection causing cough, fever, and difficulty breathing.",
            key_symptoms=["cough", "fever", "difficulty breathing", "chest pain"],
            follow_up_questions=[
                "Do you have difficulty breathing?",
                "Do you have chest pain when coughing?",
            ],
            urgency="urgent",
        ),
    ],

    # ── Fever ─────────────────────────────────────────────────────────
    "fever": [
        MedicalCondition(
            name="Viral Fever",
            specialist="General Physician",
            description="Fever caused by a viral infection, usually self-limiting.",
            key_symptoms=["fever", "body aches", "fatigue", "headache"],
            follow_up_questions=[
                "What is your temperature?",
                "How long have you had the fever?",
                "Do you have body aches or chills?",
                "Have you been in contact with anyone who is sick?",
            ],
        ),
        MedicalCondition(
            name="Influenza (Flu)",
            specialist="General Physician",
            description="A common viral infection with high fever, body aches, and respiratory symptoms.",
            key_symptoms=["fever", "cough", "body aches", "fatigue", "headache"],
            follow_up_questions=[
                "Did the fever start suddenly?",
                "Do you have muscle or joint pain?",
            ],
        ),
        MedicalCondition(
            name="Dengue Fever",
            specialist="General Physician",
            description="Mosquito-borne viral illness with high fever and severe body pain.",
            key_symptoms=["fever", "headache", "joint pain", "rash", "fatigue"],
            follow_up_questions=[
                "Have you noticed any bleeding from gums or nose?",
                "Is there a rash on your body?",
                "Do you live in or have you traveled to a mosquito-prone area?",
            ],
            urgency="urgent",
        ),
    ],

    # ── Headache ──────────────────────────────────────────────────────
    "headache": [
        MedicalCondition(
            name="Tension Headache",
            specialist="General Physician",
            description="The most common type of headache, caused by muscle tension and stress.",
            key_symptoms=["headache", "neck pain", "stress"],
            follow_up_questions=[
                "Where exactly is the pain (forehead, temples, back of head)?",
                "How severe is the pain on a scale of 1–10?",
                "How long have you had it?",
                "Are you under unusual stress?",
            ],
        ),
        MedicalCondition(
            name="Migraine",
            specialist="Neurologist",
            description="A neurological condition causing severe, throbbing headaches, often with nausea and light sensitivity.",
            key_symptoms=["headache", "nausea", "light sensitivity", "visual disturbances"],
            follow_up_questions=[
                "Is the pain on one side of your head?",
                "Do you have nausea or sensitivity to light?",
                "Have you experienced migraines before?",
            ],
        ),
        MedicalCondition(
            name="Sinusitis",
            specialist="ENT Specialist",
            description="Inflammation of the sinuses causing headache and facial pressure.",
            key_symptoms=["headache", "facial pain", "nasal congestion", "fever"],
            follow_up_questions=[
                "Do you have nasal congestion or a runny nose?",
                "Is there pain or pressure around your eyes or cheeks?",
            ],
        ),
    ],

    # ── Joint / Musculoskeletal ────────────────────────────────────────
    "joint pain": [
        MedicalCondition(
            name="Osteoarthritis",
            specialist="Orthopedist",
            description="Degenerative joint disease causing pain and stiffness, especially in weight-bearing joints.",
            key_symptoms=["joint pain", "stiffness", "swelling", "reduced mobility"],
            follow_up_questions=[
                "Which joints are affected?",
                "Is the pain worse in the morning or after activity?",
                "Do you have any swelling or redness in the joints?",
                "How long have you had these symptoms?",
            ],
        ),
        MedicalCondition(
            name="Rheumatoid Arthritis",
            specialist="Rheumatologist",
            description="An autoimmune condition causing joint inflammation, pain, and deformity.",
            key_symptoms=["joint pain", "swelling", "stiffness", "fatigue"],
            follow_up_questions=[
                "Are multiple joints affected symmetrically (both hands, both knees)?",
                "Is stiffness worse in the morning and lasting more than 30 minutes?",
                "Do you have fatigue or general malaise?",
            ],
        ),
        MedicalCondition(
            name="Gout",
            specialist="Rheumatologist",
            description="A form of arthritis caused by uric acid crystal deposits, often affecting the big toe.",
            key_symptoms=["joint pain", "swelling", "redness", "warmth"],
            follow_up_questions=[
                "Did the pain start suddenly, especially at night?",
                "Is the affected joint red, warm, and extremely tender?",
                "Which joint is affected (big toe, ankle, knee)?",
            ],
        ),
    ],
    "swelling": [
        MedicalCondition(
            name="Rheumatoid Arthritis",
            specialist="Rheumatologist",
            description="Autoimmune joint inflammation causing swelling and pain.",
            key_symptoms=["swelling", "joint pain", "stiffness"],
            follow_up_questions=[
                "Which joints are swollen?",
                "Is there redness or warmth?",
                "Is the swelling in both sides of the body?",
            ],
        ),
        MedicalCondition(
            name="Osteoarthritis",
            specialist="Orthopedist",
            description="Wear-and-tear joint disease causing swelling and stiffness.",
            key_symptoms=["swelling", "joint pain", "stiffness"],
            follow_up_questions=["Is the swelling worse after activity?"],
        ),
    ],

    # ── Gastrointestinal ──────────────────────────────────────────────
    "abdominal pain": [
        MedicalCondition(
            name="Gastritis",
            specialist="Gastroenterologist",
            description="Inflammation of the stomach lining causing pain, nausea, and bloating.",
            key_symptoms=["abdominal pain", "nausea", "bloating", "indigestion"],
            follow_up_questions=[
                "Where is the pain (upper, lower, left, right)?",
                "Is the pain related to eating?",
                "Do you have nausea or vomiting?",
            ],
        ),
        MedicalCondition(
            name="Acid Reflux (GERD)",
            specialist="Gastroenterologist",
            description="Stomach acid flowing back into the esophagus causing heartburn.",
            key_symptoms=["abdominal pain", "heartburn", "regurgitation"],
            follow_up_questions=["Do you experience heartburn or a burning sensation in your chest?"],
        ),
    ],
    "nausea": [
        MedicalCondition(
            name="Gastritis",
            specialist="Gastroenterologist",
            description="Stomach lining inflammation.",
            key_symptoms=["nausea", "abdominal pain", "bloating"],
            follow_up_questions=["Have you eaten anything unusual?", "Do you have abdominal pain?"],
        ),
        MedicalCondition(
            name="Food Poisoning",
            specialist="General Physician",
            description="Illness from contaminated food or water.",
            key_symptoms=["nausea", "vomiting", "diarrhea", "abdominal pain"],
            follow_up_questions=["Did you eat anything unusual in the last 24 hours?"],
        ),
    ],
    "vomiting": [
        MedicalCondition(
            name="Gastroenteritis",
            specialist="Gastroenterologist",
            description="Inflammation of the stomach and intestines, often from infection.",
            key_symptoms=["vomiting", "diarrhea", "abdominal pain", "fever"],
            follow_up_questions=["Do you also have diarrhea?", "Have you been exposed to anyone sick?"],
        ),
    ],
    "diarrhea": [
        MedicalCondition(
            name="Gastroenteritis",
            specialist="Gastroenterologist",
            description="Stomach and intestinal infection causing diarrhea and vomiting.",
            key_symptoms=["diarrhea", "vomiting", "fever", "abdominal pain"],
            follow_up_questions=["Is there blood in the stool?", "How many times a day?"],
        ),
    ],

    # ── Cardiovascular ────────────────────────────────────────────────
    "chest pain": [
        MedicalCondition(
            name="Angina / Cardiac Evaluation",
            specialist="Cardiologist",
            description="Chest pain that may indicate reduced blood flow to the heart.",
            key_symptoms=["chest pain", "shortness of breath", "fatigue"],
            follow_up_questions=[
                "Does the pain radiate to your arm, jaw, or back?",
                "Does it worsen with exertion?",
                "Do you have shortness of breath?",
            ],
            urgency="urgent",
        ),
        MedicalCondition(
            name="Acid Reflux (GERD)",
            specialist="Gastroenterologist",
            description="Non-cardiac chest pain from stomach acid.",
            key_symptoms=["chest pain", "heartburn", "regurgitation"],
            follow_up_questions=["Does the pain worsen when lying down or after eating?"],
        ),
    ],

    # ── Eye ────────────────────────────────────────────────────────────
    "eye pain": [
        MedicalCondition(
            name="Conjunctivitis",
            specialist="Ophthalmologist",
            description="Eye inflammation (pink eye).",
            key_symptoms=["eye pain", "redness", "discharge"],
            follow_up_questions=["Is there discharge from the eye?", "Is the eye red?"],
        ),
    ],
    "blurred vision": [
        MedicalCondition(
            name="Refractive Error",
            specialist="Ophthalmologist",
            description="Vision problem requiring correction.",
            key_symptoms=["blurred vision", "eye strain", "headache"],
            follow_up_questions=["Is it in one eye or both?", "Did it come on suddenly?"],
        ),
    ],

    # ── Respiratory (shortness of breath) ─────────────────────────────
    "shortness of breath": [
        MedicalCondition(
            name="Asthma",
            specialist="Pulmonologist",
            description="Chronic airway inflammation causing breathing difficulty.",
            key_symptoms=["shortness of breath", "wheezing", "cough", "chest tightness"],
            follow_up_questions=[
                "Do you hear wheezing when you breathe?",
                "Is it worse at night or during exercise?",
            ],
        ),
        MedicalCondition(
            name="Cardiac Evaluation",
            specialist="Cardiologist",
            description="Breathing difficulty that may indicate heart problems.",
            key_symptoms=["shortness of breath", "chest pain", "fatigue", "swelling"],
            follow_up_questions=["Do you have ankle swelling?", "Does it worsen when lying flat?"],
            urgency="urgent",
        ),
    ],
    "difficulty breathing": [
        MedicalCondition(
            name="Asthma",
            specialist="Pulmonologist",
            description="Airway inflammation causing breathing difficulty.",
            key_symptoms=["difficulty breathing", "wheezing", "cough"],
            follow_up_questions=["Do you have a history of asthma?"],
            urgency="urgent",
        ),
    ],

    # ── ENT ────────────────────────────────────────────────────────────
    "sore throat": [
        MedicalCondition(
            name="Pharyngitis",
            specialist="ENT Specialist",
            description="Throat inflammation, often from viral or bacterial infection.",
            key_symptoms=["sore throat", "fever", "difficulty swallowing"],
            follow_up_questions=["Do you have fever?", "Is it painful to swallow?"],
        ),
    ],
    "ear pain": [
        MedicalCondition(
            name="Otitis Media",
            specialist="ENT Specialist",
            description="Middle ear infection.",
            key_symptoms=["ear pain", "fever", "hearing difficulty"],
            follow_up_questions=["Is there fluid draining from the ear?"],
        ),
    ],
    "acidity": [
        MedicalCondition(
            name="Gastroesophageal Reflux Disease (GERD)",
            specialist="Gastroenterologist",
            description="Acid reflux causing heartburn, chest burning, and regurgitation.",
            key_symptoms=["acidity", "heartburn", "acid reflux", "chest burning", "indigestion"],
            follow_up_questions=[
                "Does the burning sensation worsen after meals or when lying down?",
                "Do you have a sour or bitter taste in your mouth?",
            ],
        ),
        MedicalCondition(
            name="Gastritis",
            specialist="Gastroenterologist",
            description="Stomach lining irritation causing burning pain and indigestion.",
            key_symptoms=["acidity", "abdominal pain", "bloating", "nausea"],
            follow_up_questions=["Do spicy foods or caffeine worsen the pain?"],
        ),
    ],
    "acid reflux": [
        MedicalCondition(
            name="Gastroesophageal Reflux Disease (GERD)",
            specialist="Gastroenterologist",
            description="Stomach acid flows backward into esophagus causing burning sensation.",
            key_symptoms=["acid reflux", "heartburn", "acidity", "chest burning"],
            follow_up_questions=["Does it occur more frequently at night or after heavy meals?"],
        ),
    ],
    "toothache": [
        MedicalCondition(
            name="Dental Caries / Pulpitis",
            specialist="Dentist",
            description="Tooth decay or inflammation of the dental pulp causing severe localized tooth pain.",
            key_symptoms=["toothache", "dental pain", "jaw pain", "sensitivity"],
            follow_up_questions=[
                "Is the pain sensitive to hot or cold food/drinks?",
                "Do you have visible cavities or swelling around the gums?",
            ],
        ),
    ],

    # ── Neurological ──────────────────────────────────────────────────
    "dizziness": [
        MedicalCondition(
            name="Vertigo (BPPV)",
            specialist="ENT Specialist",
            description="A sensation of spinning or imbalance, often related to inner ear issues.",
            key_symptoms=["dizziness", "nausea", "balance problems"],
            follow_up_questions=[
                "Does the room feel like it's spinning?",
                "Does it happen when you change position?",
            ],
        ),
    ],
    "numbness": [
        MedicalCondition(
            name="Peripheral Neuropathy",
            specialist="Neurologist",
            description="Nerve damage causing numbness and tingling in hands or feet.",
            key_symptoms=["numbness", "tingling", "weakness"],
            follow_up_questions=["Where is the numbness?", "Do you have diabetes?"],
        ),
    ],

    # ── Endocrine ─────────────────────────────────────────────────────
    "weight gain": [
        MedicalCondition(
            name="Hypothyroidism",
            specialist="Endocrinologist",
            description="Underactive thyroid causing weight gain, fatigue, and cold intolerance.",
            key_symptoms=["weight gain", "fatigue", "cold intolerance", "dry skin"],
            follow_up_questions=["Do you feel unusually tired?", "Are you sensitive to cold?"],
        ),
    ],
    "excessive thirst": [
        MedicalCondition(
            name="Diabetes Mellitus",
            specialist="Endocrinologist",
            description="Metabolic disorder causing high blood sugar.",
            key_symptoms=["excessive thirst", "frequent urination", "weight loss", "fatigue"],
            follow_up_questions=["Do you urinate more frequently than usual?"],
        ),
    ],
    "frequent urination": [
        MedicalCondition(
            name="Diabetes Mellitus",
            specialist="Endocrinologist",
            description="High blood sugar causing increased urination.",
            key_symptoms=["frequent urination", "excessive thirst", "fatigue"],
            follow_up_questions=["Do you feel thirstier than usual?"],
        ),
    ],

    # ── Mental Health ─────────────────────────────────────────────────
    "anxiety": [
        MedicalCondition(
            name="Generalized Anxiety Disorder",
            specialist="Psychiatrist",
            description="Excessive worry and anxiety affecting daily life.",
            key_symptoms=["anxiety", "restlessness", "difficulty sleeping", "irritability"],
            follow_up_questions=["How long have you been feeling anxious?", "Does it affect your sleep?"],
        ),
    ],
    "depression": [
        MedicalCondition(
            name="Major Depressive Disorder",
            specialist="Psychiatrist",
            description="Persistent feelings of sadness and loss of interest.",
            key_symptoms=["depression", "fatigue", "sleep changes", "appetite changes"],
            follow_up_questions=["How long have you been feeling this way?"],
        ),
    ],

    # ── Back / Spine ──────────────────────────────────────────────────
    "back pain": [
        MedicalCondition(
            name="Lumbar Strain",
            specialist="Orthopedist",
            description="Muscle or ligament strain in the lower back, often triggered by heavy lifting, sudden bending, or prolonged poor posture.",
            key_symptoms=["back pain", "stiffness", "muscle spasm"],
            follow_up_questions=[
                "Did the pain start after lifting something heavy or sudden physical exertion?",
                "Does the pain stay localized in your back or radiate down your leg?",
                "Is the pain worse when bending forward or sitting for long periods?",
            ],
        ),
        MedicalCondition(
            name="Lumbar Spondylosis",
            specialist="Orthopedist",
            description="Degenerative wear-and-tear of the lumbar vertebrae or spinal discs causing lower back stiffness and chronic aching.",
            key_symptoms=["back pain", "stiffness", "reduced mobility"],
            follow_up_questions=[
                "How long have you had this back stiffness or discomfort?",
                "Does the stiffness ease after gentle movement or walking?",
            ],
        ),
        MedicalCondition(
            name="Sciatica (Lumbar Radiculopathy)",
            specialist="Orthopedist",
            description="Compression or irritation of spinal nerve roots causing lower back pain that shoots into the buttock, thigh, or leg.",
            key_symptoms=["back pain", "numbness", "tingling", "leg pain"],
            follow_up_questions=[
                "Do you feel shooting pain, tingling, or numbness traveling down your leg or foot?",
                "Do you have any weakness in your legs or difficulty lifting your foot?",
            ],
        ),
    ],
    "muscle pain": [
        MedicalCondition(
            name="Muscle Strain (Myalgia)",
            specialist="General Physician",
            description="Muscle soreness, tension, or sprain from physical overexertion, unaccustomed workout, or poor ergonomics.",
            key_symptoms=["muscle pain", "fatigue", "body aches"],
            follow_up_questions=[
                "Did you engage in intense exercise or heavy physical activity recently?",
                "Do you also have a fever or chills?",
            ],
        ),
        MedicalCondition(
            name="Viral Myositis",
            specialist="General Physician",
            description="Generalized muscle inflammation and ache accompanying a viral infection or flu.",
            key_symptoms=["muscle pain", "fever", "fatigue", "body aches"],
            follow_up_questions=[
                "Do you have accompanying fever, cough, or runny nose?",
            ],
        ),
    ],

    # ── Fatigue ───────────────────────────────────────────────────────
    "fatigue": [
        MedicalCondition(
            name="Anemia",
            specialist="General Physician",
            description="Low red blood cell count causing tiredness and weakness.",
            key_symptoms=["fatigue", "weakness", "pale skin", "shortness of breath"],
            follow_up_questions=[
                "Do you feel weak or lightheaded?",
                "Have you noticed pale skin or shortness of breath?",
            ],
        ),
        MedicalCondition(
            name="Hypothyroidism",
            specialist="Endocrinologist",
            description="Underactive thyroid gland causing fatigue and weight gain.",
            key_symptoms=["fatigue", "weight gain", "cold intolerance"],
            follow_up_questions=["Have you gained weight unexpectedly?"],
        ),
    ],
}


# ─────────────────────────────────────────────────────────────────────
#  DISEASE → SPECIALIST quick-reference (for conditions Gemini may
#  return that aren't in the symptom map above)
# ─────────────────────────────────────────────────────────────────────

DISEASE_SPECIALIST: Dict[str, str] = {
    # Dermatology
    "dermatitis": "Dermatologist",
    "eczema": "Dermatologist",
    "psoriasis": "Dermatologist",
    "acne": "Dermatologist",
    "fungal infection": "Dermatologist",
    "skin infection": "Dermatologist",
    "urticaria": "Dermatologist",
    "hives": "Dermatologist",
    "contact dermatitis": "Dermatologist",
    "atopic dermatitis": "Dermatologist",
    # Orthopedics
    "osteoarthritis": "Orthopedist",
    "fracture": "Orthopedist",
    "lumbar strain": "Orthopedist",
    "lumbar spondylosis": "Orthopedist",
    "sciatica": "Orthopedist",
    "back pain": "Orthopedist",
    # Rheumatology
    "rheumatoid arthritis": "Rheumatologist",
    "gout": "Rheumatologist",
    "lupus": "Rheumatologist",
    # Cardiology
    "hypertension": "Cardiologist",
    "angina": "Cardiologist",
    "heart disease": "Cardiologist",
    # Pulmonology
    "asthma": "Pulmonologist",
    "pneumonia": "Pulmonologist",
    "bronchitis": "Pulmonologist",
    "copd": "Pulmonologist",
    # Gastroenterology
    "gastritis": "Gastroenterologist",
    "gerd": "Gastroenterologist",
    "acid reflux": "Gastroenterologist",
    "food poisoning": "Gastroenterologist",
    "ibs": "Gastroenterologist",
    # Neurology
    "migraine": "Neurologist",
    "epilepsy": "Neurologist",
    "neuropathy": "Neurologist",
    # ENT
    "sinusitis": "ENT Specialist",
    "pharyngitis": "ENT Specialist",
    "otitis": "ENT Specialist",
    "vertigo": "ENT Specialist",
    # Endocrinology
    "diabetes": "Endocrinologist",
    "hypothyroidism": "Endocrinologist",
    "hyperthyroidism": "Endocrinologist",
    # Ophthalmology
    "conjunctivitis": "Ophthalmologist",
    "glaucoma": "Ophthalmologist",
    # Psychiatry
    "depression": "Psychiatrist",
    "anxiety": "Psychiatrist",
    # General
    "viral fever": "General Physician",
    "influenza": "General Physician",
    "flu": "General Physician",
    "common cold": "General Physician",
    "dengue": "General Physician",
    "anemia": "General Physician",
}


# ─────────────────────────────────────────────────────────────────────
#  Clinically NONSENSICAL symptom-disease pairs in the synthetic dataset.
#  If a candidate from the CSV maps a symptom to one of these diseases,
#  the candidate should be REJECTED.
# ─────────────────────────────────────────────────────────────────────

NONSENSICAL_PAIRS: Dict[str, set] = {
    "rash": {"stroke", "dementia", "food poisoning", "parkinson's", "epilepsy",
             "chronic kidney disease", "anemia", "hypertension", "pneumonia",
             "asthma", "diabetes", "common cold", "anxiety", "arthritis", "ulcer", "ibs"},
    "skin rash": {"stroke", "dementia", "food poisoning", "parkinson's", "common cold", "anxiety", "ulcer"},
    "itching": {"stroke", "dementia", "parkinson's", "epilepsy", "ulcer", "hypertension"},
    "headache": {"gastritis", "dermatitis", "eczema", "psoriasis", "ulcer", "arthritis"},
    "joint pain": {"dermatitis", "stroke", "dementia", "food poisoning", "ulcer", "eczema"},
    "swelling": {"dermatitis", "stroke", "dementia", "food poisoning", "ulcer", "eczema"},
    "cough": {"stroke", "dementia", "dermatitis", "eczema", "ulcer", "arthritis"},
    "fever": {"parkinson's", "dementia", "stroke", "eczema", "dermatitis", "ulcer", "osteoarthritis"},
    "runny nose": {"stroke", "dementia", "gastritis", "dermatitis", "eczema", "osteoarthritis", "ulcer", "anemia", "diabetes", "hypertension", "arthritis"},
    "cold": {"stroke", "dementia", "gastritis", "dermatitis", "eczema", "osteoarthritis", "ulcer", "anemia", "diabetes", "hypertension", "arthritis"},
    "back pain": {"common cold", "influenza", "flu", "stroke", "dementia", "food poisoning",
                  "asthma", "pneumonia", "eczema", "dermatitis", "psoriasis", "acne", "diabetes",
                  "hypertension", "ulcer", "ibs", "conjunctivitis"},
    "muscle pain": {"dementia", "stroke", "eczema", "dermatitis", "psoriasis", "ulcer", "conjunctivitis", "acne"},
}


def is_nonsensical(symptom: str, disease: str) -> bool:
    """Check if a symptom-disease pair is clinically nonsensical."""
    symptom_lower = symptom.lower().strip()
    disease_lower = disease.lower().strip()
    blocked = NONSENSICAL_PAIRS.get(symptom_lower, set())
    return disease_lower in blocked


def get_reference_conditions(
    detected_symptoms: List[str],
    max_conditions: int = 3,
) -> List[MedicalCondition]:
    """
    Given a list of detected symptoms, return clinically plausible conditions
    from the medical reference knowledge base.

    Scores conditions by how many of the patient's symptoms match, then
    returns the top N distinct conditions.
    """
    if not detected_symptoms:
        return []

    # Score each candidate condition by number of symptom matches
    scored: Dict[str, tuple] = {}  # name → (score, MedicalCondition)

    for symptom in detected_symptoms:
        sym_lower = symptom.lower().strip()
        conditions = SYMPTOM_CONDITIONS.get(sym_lower, [])
        for cond in conditions:
            key = cond.name
            if key in scored:
                old_score, old_cond = scored[key]
                scored[key] = (old_score + 1, old_cond)
            else:
                scored[key] = (1, cond)

    if not scored:
        # No matches found — return a General Physician referral
        return [
            MedicalCondition(
                name="General Medical Evaluation",
                specialist="General Physician",
                description="No specific condition could be identified from the symptoms provided. A general evaluation is recommended.",
                key_symptoms=detected_symptoms,
                follow_up_questions=[
                    "Could you describe your symptoms in more detail?",
                    "How long have you been experiencing these symptoms?",
                    "Are you taking any medications currently?",
                ],
            )
        ]

    # Sort by score descending, then return top N
    ranked = sorted(scored.values(), key=lambda x: x[0], reverse=True)
    return [cond for _, cond in ranked[:max_conditions]]


def filter_nonsensical_candidates(
    detected_symptoms: List[str],
    candidates: List[dict],
) -> List[dict]:
    """
    Remove candidates from the dataset retrieval results that are
    clinically nonsensical for the given symptoms.
    """
    filtered = []
    for c in candidates:
        disease = c.get("disease", "")
        # Check if ANY detected symptom flags this disease as nonsensical
        dominated = any(is_nonsensical(sym, disease) for sym in detected_symptoms)
        if not dominated:
            filtered.append(c)
    return filtered
