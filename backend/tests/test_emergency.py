import pytest
from app.services.emergency_screener import EmergencyScreener

def test_screener_english_safe():
    is_emergency, category, guidance = EmergencyScreener.screen("I have a mild headache", "en")
    assert is_emergency is False
    assert category is None

def test_screener_english_emergency():
    is_emergency, category, guidance = EmergencyScreener.screen("My father has severe chest pain and can't breathe", "en")
    assert is_emergency is True
    assert category in ["Cardiovascular", "Respiratory"]
    assert "108" in guidance

def test_screener_telugu_emergency():
    # "గుండె నొప్పి" (chest pain)
    is_emergency, category, guidance = EmergencyScreener.screen("నాకు గుండె నొప్పి వస్తోంది", "te")
    assert is_emergency is True
    assert category == "Cardiovascular"
    assert "108" in guidance
    assert "క్లిష్టమైన హెచ్చరిక" in guidance # Telugu guidance

def test_screener_hindi_emergency():
    # "सांस नहीं आ रही" (not breathing/cant breathe)
    is_emergency, category, guidance = EmergencyScreener.screen("मुझे सांस नहीं आ रही है", "hi")
    assert is_emergency is True
    assert category == "Respiratory"
    assert "108" in guidance
    assert "गंभीर चेतावनी" in guidance # Hindi guidance

def test_screener_cross_lingual():
    # Telugu language session but user types English emergency word
    is_emergency, category, guidance = EmergencyScreener.screen("heart attack vachindi", "te")
    assert is_emergency is True
    assert category == "Cardiovascular"
    assert "108" in guidance
    assert "క్లిష్టమైన హెచ్చరిక" in guidance # Guidance should be in Telugu (UI Language)

def test_screener_empty_input():
    is_emergency, category, guidance = EmergencyScreener.screen("", "en")
    assert is_emergency is False
