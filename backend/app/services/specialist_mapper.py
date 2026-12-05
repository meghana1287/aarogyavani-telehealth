"""
Specialist Mapper — maps diagnosed conditions to the appropriate medical specialist.

This layer sits AFTER condition identification:

    Symptoms → Dataset candidates → Gemini analysis → Conditions
                                                          ↓
                                               SpecialistMapper
                                                          ↓
                                            condition + specialist + reason

Rules:
  - Every mapping is condition-specific, never symptom-based.
  - Joint conditions → Rheumatologist (NOT Dermatologist).
  - Skin conditions → Dermatologist.
  - Neurological conditions → Neurologist.
  - No single specialist is used for unrelated diseases.
  - Every mapping has a clinical reason.
"""

import logging
from typing import List, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SpecialistRecommendation:
    """Result of mapping a condition to a specialist."""

    condition: str
    recommended_specialist: str
    reason: str


# ══════════════════════════════════════════════════════════════════════
#  AUTHORITATIVE CONDITION → SPECIALIST MAP
#
#  Covers all 30 Healthcare-CSV diseases + 27 Training.csv-only diseases
#  = 57 total unique conditions across both datasets.
#
#  Each entry: "Condition Name": ("Specialist", "Clinical reason")
# ══════════════════════════════════════════════════════════════════════

CONDITION_SPECIALIST_MAP: Dict[str, tuple] = {
    # ── Healthcare CSV diseases (30) ──────────────────────────────────
    "Allergy": (
        "Allergist",
        "Allergists specialize in immune-mediated hypersensitivity reactions "
        "including allergic rhinitis, food allergies, and drug allergies.",
    ),
    "Anemia": (
        "Hematologist",
        "Hematologists manage blood disorders including iron-deficiency, "
        "vitamin B12 deficiency, and hemolytic anemias.",
    ),
    "Anxiety": (
        "Psychiatrist",
        "Psychiatrists diagnose and treat anxiety disorders with therapy "
        "and medication management for generalized anxiety, panic disorder, and phobias.",
    ),
    "Arthritis": (
        "Rheumatologist",
        "Rheumatologists specialize in inflammatory and autoimmune joint diseases "
        "including rheumatoid arthritis, psoriatic arthritis, and gout.",
    ),
    "Asthma": (
        "Pulmonologist",
        "Pulmonologists manage chronic airway diseases including asthma, "
        "providing bronchodilator therapy and long-term control strategies.",
    ),
    "Bronchitis": (
        "Pulmonologist",
        "Pulmonologists treat acute and chronic bronchial inflammation, "
        "managing airway obstruction and preventing complications.",
    ),
    "COVID-19": (
        "Infectious Disease Specialist",
        "Infectious disease specialists manage viral respiratory infections "
        "including SARS-CoV-2, monitoring for complications and post-COVID sequelae.",
    ),
    "Chronic Kidney Disease": (
        "Nephrologist",
        "Nephrologists manage progressive kidney function decline, "
        "monitoring GFR, managing electrolyte imbalances, and planning dialysis if needed.",
    ),
    "Common Cold": (
        "General Physician",
        "Common cold is a self-limiting viral upper respiratory infection "
        "managed with symptomatic treatment by a general physician.",
    ),
    "Dementia": (
        "Neurologist",
        "Neurologists diagnose and manage cognitive decline syndromes "
        "including Alzheimer's disease, vascular dementia, and Lewy body dementia.",
    ),
    "Depression": (
        "Psychiatrist",
        "Psychiatrists provide comprehensive treatment for major depressive disorder "
        "including pharmacotherapy, psychotherapy, and crisis intervention.",
    ),
    "Dermatitis": (
        "Dermatologist",
        "Dermatologists treat inflammatory skin conditions including "
        "atopic dermatitis, contact dermatitis, and seborrheic dermatitis.",
    ),
    "Diabetes": (
        "Endocrinologist",
        "Endocrinologists manage glucose metabolism disorders including "
        "Type 1, Type 2, and gestational diabetes with insulin and oral hypoglycemics.",
    ),
    "Epilepsy": (
        "Neurologist",
        "Neurologists diagnose seizure disorders through EEG evaluation "
        "and manage with antiepileptic medications and surgical referral if refractory.",
    ),
    "Food Poisoning": (
        "Gastroenterologist",
        "Gastroenterologists manage acute gastrointestinal infections, "
        "dehydration, and complications from foodborne pathogens.",
    ),
    "Gastritis": (
        "Gastroenterologist",
        "Gastroenterologists diagnose and treat stomach lining inflammation "
        "with endoscopy, H. pylori testing, and acid-suppression therapy.",
    ),
    "Heart Disease": (
        "Cardiologist",
        "Cardiologists manage coronary artery disease, heart failure, "
        "and valvular disorders through imaging, catheterization, and medication.",
    ),
    "Hypertension": (
        "Cardiologist",
        "Cardiologists manage persistent high blood pressure to reduce "
        "cardiovascular risk through antihypertensive therapy and lifestyle modification.",
    ),
    "IBS": (
        "Gastroenterologist",
        "Gastroenterologists diagnose and manage irritable bowel syndrome "
        "with dietary modification, motility agents, and symptom-targeted therapy.",
    ),
    "Influenza": (
        "General Physician",
        "Influenza is managed with antivirals and supportive care "
        "by a general physician, with hospital referral for high-risk patients.",
    ),
    "Liver Disease": (
        "Hepatologist",
        "Hepatologists specialize in liver pathology including fatty liver, "
        "cirrhosis, and hepatic failure, managing with imaging and liver function tests.",
    ),
    "Migraine": (
        "Neurologist",
        "Neurologists treat recurrent headache disorders with acute abortive therapy "
        "and preventive medications for chronic migraine.",
    ),
    "Obesity": (
        "Endocrinologist",
        "Endocrinologists evaluate metabolic and hormonal contributors to obesity "
        "and manage with pharmacotherapy, dietary intervention, and bariatric referral.",
    ),
    "Parkinson's": (
        "Neurologist",
        "Neurologists diagnose and manage Parkinson's disease with dopaminergic therapy, "
        "deep brain stimulation evaluation, and motor symptom management.",
    ),
    "Pneumonia": (
        "Pulmonologist",
        "Pulmonologists manage lower respiratory tract infections with antibiotic therapy, "
        "oxygen supplementation, and monitoring for complications like empyema.",
    ),
    "Sinusitis": (
        "ENT Specialist",
        "ENT specialists diagnose and treat paranasal sinus inflammation "
        "with nasal endoscopy, antibiotics, and surgical intervention if chronic.",
    ),
    "Stroke": (
        "Neurologist",
        "Neurologists provide acute stroke management including thrombolysis, "
        "thrombectomy referral, and post-stroke rehabilitation planning.",
    ),
    "Thyroid Disorder": (
        "Endocrinologist",
        "Endocrinologists manage thyroid dysfunction including hypo/hyperthyroidism, "
        "thyroid nodules, and autoimmune thyroid diseases with hormone therapy.",
    ),
    "Tuberculosis": (
        "Pulmonologist",
        "Pulmonologists manage mycobacterial infections with multi-drug anti-TB regimens, "
        "sputum monitoring, and treatment adherence programs.",
    ),
    "Ulcer": (
        "Gastroenterologist",
        "Gastroenterologists diagnose peptic and gastric ulcers via endoscopy "
        "and treat with PPI therapy and H. pylori eradication.",
    ),
    # ── Training.csv-only diseases (27 additional) ────────────────────
    "(vertigo) Paroymsal  Positional Vertigo": (
        "ENT Specialist",
        "ENT specialists diagnose BPPV with the Dix-Hallpike test "
        "and treat with canalith repositioning maneuvers (Epley maneuver).",
    ),
    "AIDS": (
        "Infectious Disease Specialist",
        "Infectious disease specialists manage HIV/AIDS with antiretroviral therapy, "
        "opportunistic infection prophylaxis, and CD4 monitoring.",
    ),
    "Acne": (
        "Dermatologist",
        "Dermatologists treat acne vulgaris with topical retinoids, antibiotics, "
        "and isotretinoin for severe nodulocystic presentations.",
    ),
    "Alcoholic hepatitis": (
        "Hepatologist",
        "Hepatologists manage alcohol-induced liver inflammation "
        "with abstinence support, corticosteroids, and liver function monitoring.",
    ),
    "Bronchial Asthma": (
        "Pulmonologist",
        "Pulmonologists manage allergic and non-allergic asthma subtypes "
        "with stepwise inhaler therapy and biologics for severe cases.",
    ),
    "Cervical spondylosis": (
        "Orthopedist",
        "Orthopedists manage degenerative cervical spine disease "
        "with physical therapy, pain management, and surgical decompression if needed.",
    ),
    "Chicken pox": (
        "General Physician",
        "Varicella is a self-limiting viral illness managed with antivirals "
        "and symptomatic care by a general physician.",
    ),
    "Chronic cholestasis": (
        "Hepatologist",
        "Hepatologists investigate and manage impaired bile flow "
        "with ursodeoxycholic acid and treatment of underlying liver disease.",
    ),
    "Dengue": (
        "Infectious Disease Specialist",
        "Infectious disease specialists manage dengue fever with fluid resuscitation, "
        "platelet monitoring, and hemorrhagic complication prevention.",
    ),
    "Dimorphic hemmorhoids(piles)": (
        "Gastroenterologist",
        "Gastroenterologists manage hemorrhoidal disease with banding, "
        "sclerotherapy, and surgical referral for grade III-IV hemorrhoids.",
    ),
    "Drug Reaction": (
        "Allergist",
        "Allergists evaluate drug hypersensitivity reactions, perform "
        "skin testing and drug challenges, and identify safe alternatives.",
    ),
    "Fungal infection": (
        "Dermatologist",
        "Dermatologists diagnose cutaneous fungal infections via KOH prep "
        "and treat with topical or systemic antifungal therapy.",
    ),
    "GERD": (
        "Gastroenterologist",
        "Gastroenterologists manage gastroesophageal reflux with PPI therapy, "
        "endoscopic evaluation, and anti-reflux surgery referral if refractory.",
    ),
    "Gastroenteritis": (
        "Gastroenterologist",
        "Gastroenterologists manage acute infectious gastroenteritis "
        "with fluid replacement, electrolyte correction, and pathogen-specific treatment.",
    ),
    "Heart attack": (
        "Cardiologist",
        "Cardiologists provide acute MI management with PCI, thrombolysis, "
        "and cardiac rehabilitation for secondary prevention.",
    ),
    "Hepatitis A": (
        "Hepatologist",
        "Hepatologists manage hepatitis A with supportive care, liver function monitoring, "
        "and fulminant hepatitis management in severe cases.",
    ),
    "Hepatitis B": (
        "Hepatologist",
        "Hepatologists manage chronic hepatitis B with antiviral nucleos(t)ide analogues, "
        "HBV DNA monitoring, and hepatocellular carcinoma screening.",
    ),
    "Hepatitis C": (
        "Hepatologist",
        "Hepatologists treat hepatitis C with direct-acting antiviral regimens "
        "achieving >95% SVR rates and monitoring for liver fibrosis.",
    ),
    "Hepatitis D": (
        "Hepatologist",
        "Hepatologists manage HDV co-infection with pegylated interferon "
        "and monitor for accelerated liver fibrosis progression.",
    ),
    "Hepatitis E": (
        "Hepatologist",
        "Hepatologists manage hepatitis E with supportive care and ribavirin "
        "for chronic HEV in immunocompromised patients.",
    ),
    "Hyperthyroidism": (
        "Endocrinologist",
        "Endocrinologists manage thyroid hormone excess with antithyroid drugs, "
        "radioactive iodine, or surgical thyroidectomy.",
    ),
    "Hypoglycemia": (
        "Endocrinologist",
        "Endocrinologists investigate causes of low blood glucose including "
        "insulinoma, medication effects, and adrenal insufficiency.",
    ),
    "Hypothyroidism": (
        "Endocrinologist",
        "Endocrinologists manage thyroid hormone deficiency with levothyroxine "
        "replacement and TSH-guided dose titration.",
    ),
    "Impetigo": (
        "Dermatologist",
        "Dermatologists diagnose and treat this superficial bacterial skin infection "
        "with topical or oral antibiotics.",
    ),
    "Jaundice": (
        "Hepatologist",
        "Hepatologists evaluate elevated bilirubin, differentiating pre-hepatic, "
        "hepatic, and post-hepatic causes with LFTs and imaging.",
    ),
    "Malaria": (
        "Infectious Disease Specialist",
        "Infectious disease specialists manage malaria with species-specific "
        "antimalarial therapy and monitoring for severe complications.",
    ),
    "Osteoarthristis": (
        "Rheumatologist",
        "Rheumatologists manage degenerative joint disease with analgesics, "
        "physical therapy, intra-articular injections, and surgical referral.",
    ),
    "Paralysis (brain hemorrhage)": (
        "Neurologist",
        "Neurologists manage hemorrhagic stroke with acute neurosurgical coordination, "
        "intracranial pressure management, and rehabilitation.",
    ),
    "Peptic ulcer diseae": (
        "Gastroenterologist",
        "Gastroenterologists diagnose peptic ulcer disease via endoscopy "
        "and treat with PPI therapy and H. pylori eradication.",
    ),
    "Psoriasis": (
        "Dermatologist",
        "Dermatologists manage this chronic autoimmune skin condition "
        "with topical therapies, phototherapy, and biologic agents.",
    ),
    "Typhoid": (
        "Infectious Disease Specialist",
        "Infectious disease specialists manage Salmonella typhi infection "
        "with fluoroquinolone or azithromycin therapy and complication monitoring.",
    ),
    "Urinary tract infection": (
        "Urologist",
        "Urologists manage recurrent or complicated UTIs with culture-guided antibiotics, "
        "imaging for structural abnormalities, and preventive strategies.",
    ),
    "Varicose veins": (
        "Vascular Surgeon",
        "Vascular surgeons evaluate venous insufficiency with duplex ultrasound "
        "and treat with sclerotherapy, endovenous ablation, or surgical stripping.",
    ),
    "hepatitis A": (
        "Hepatologist",
        "Hepatologists manage hepatitis A with supportive care and liver function monitoring.",
    ),
    "Dental Caries / Pulpitis": (
        "Dentist",
        "Dentists diagnose tooth decay and inflammation of the dental pulp, providing restorations, root canals, or extractions.",
    ),
    "Gastroesophageal Reflux Disease (GERD)": (
        "Gastroenterologist",
        "Gastroenterologists evaluate and treat acid reflux, esophageal mucosal injury, and lifestyle management.",
    ),
    "Otitis Media": (
        "ENT Specialist",
        "ENT specialists diagnose and manage middle ear infections and associated hearing or tympanic complications.",
    ),
}

# ══════════════════════════════════════════════════════════════════════
#  KEYWORD-BASED FALLBACK for conditions not in the explicit map.
#  Order matters — first match wins.
# ══════════════════════════════════════════════════════════════════════

DEFAULT_SPECIALIST = "General Physician"
DEFAULT_REASON = (
    "A General Physician can perform initial evaluation, order diagnostic tests, "
    "and provide appropriate specialist referral based on findings."
)


# ══════════════════════════════════════════════════════════════════════
#  PUBLIC API
# ══════════════════════════════════════════════════════════════════════

def map_specialist(condition: str) -> SpecialistRecommendation:
    """
    Map a single diagnosed condition to the appropriate specialist.

    Lookup order:
      1. Exact match in CONDITION_SPECIALIST_MAP
      2. Case-insensitive match
      3. Default → General Physician

    Parameters
    ----------
    condition : Disease/condition name (exactly as identified by the analysis).

    Returns
    -------
    SpecialistRecommendation with condition, recommended_specialist, reason.
    """
    if not condition or not condition.strip():
        return SpecialistRecommendation(
            condition=condition or "",
            recommended_specialist=DEFAULT_SPECIALIST,
            reason=DEFAULT_REASON,
        )

    # 1. Exact match
    if condition in CONDITION_SPECIALIST_MAP:
        specialist, reason = CONDITION_SPECIALIST_MAP[condition]
        return SpecialistRecommendation(
            condition=condition,
            recommended_specialist=specialist,
            reason=reason,
        )

    # 2. Case-insensitive match
    condition_lower = condition.strip().lower()
    for key, (specialist, reason) in CONDITION_SPECIALIST_MAP.items():
        if key.lower() == condition_lower:
            return SpecialistRecommendation(
                condition=condition,
                recommended_specialist=specialist,
                reason=reason,
            )

    # 3. Substring match
    for key, (specialist, reason) in CONDITION_SPECIALIST_MAP.items():
        if key.lower() in condition_lower or condition_lower in key.lower():
            return SpecialistRecommendation(
                condition=condition,
                recommended_specialist=specialist,
                reason=reason,
            )

    # 4. Default
    logger.info("No specialist mapping for '%s', defaulting to General Physician", condition)
    return SpecialistRecommendation(
        condition=condition,
        recommended_specialist=DEFAULT_SPECIALIST,
        reason=DEFAULT_REASON,
    )


def map_specialists(conditions: List[str]) -> List[SpecialistRecommendation]:
    """Map a list of conditions to specialists."""
    return [map_specialist(c) for c in conditions]


def get_specialist_for(condition: str) -> str:
    """Shorthand: return just the specialist name for a condition."""
    return map_specialist(condition).recommended_specialist


def get_all_mapped_conditions() -> Dict[str, str]:
    """Return a flat {condition: specialist} dict of all explicit mappings."""
    return {k: v[0] for k, v in CONDITION_SPECIALIST_MAP.items()}
