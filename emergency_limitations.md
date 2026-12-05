# Emergency Screening Layer: Limitations & Documentation

## Overview
The `EmergencyScreener` is a deterministic, rule-based safety layer that intercepts user input (typed or voice transcript) before it reaches any Generative AI or Machine Learning models. It acts as a strict short-circuit designed to instantly recommend professional emergency care (e.g., dialing 108) when explicit warning signs are detected.

## Recognized Categories
1. **Cardiovascular**: Chest pain, cardiac arrest.
2. **Respiratory**: Breathing difficulty, choking.
3. **Neurological**: Stroke, unconsciousness, paralysis.
4. **Trauma & Psychiatric**: Severe bleeding, suicide, poisoning.

## Known Limitations (Safety Disclosure)

### 1. Incomplete Coverage
This screener is **not exhaustive**. It relies entirely on a predefined keyword dictionary. 
* It cannot and does not detect *every* possible medical emergency.
* A user might describe a life-threatening condition using unusual phrasing or colloquialisms that bypass the strict string-matching rules.

### 2. Context Blindness
The rules are purely deterministic. It does not understand negation or complex context (unlike an LLM).
* **False Positives**: If a user says, "I am *not* having chest pain," the screener will trigger because "chest pain" is present in the string. (This is considered an acceptable trade-off; erring on the side of caution is preferable in triage).
* **No Diagnostic Capability**: The screener assigns a rough category (e.g., "Cardiovascular") purely for metadata tracking. This is **not a diagnosis** and is never presented to the user as one.

### 3. Translation & Transliteration Limitations
While the screener supports cross-lingual checks (e.g., detecting English trigger words during a Telugu session), it cannot catch deeply misspelled or phonetically transliterated non-English words (e.g., typing "gunde noppi" in Latin characters instead of "గుండె నొప్పి"). 

### 4. Speech-to-Text (Voice) Fallibility
If the user's voice input is severely mumbled, obscured by background noise, or fails to transcribe due to network timeouts, the resulting text may be empty or mangled. The screener cannot identify an emergency from garbled or empty text.

## Conclusion
The `EmergencyScreener` must always be framed as a fallback safety net, not a replacement for human judgment. The user interface must prominently display a persistent disclaimer advising users to contact local emergency services immediately if they *believe* they are experiencing a medical emergency, regardless of the app's output.
