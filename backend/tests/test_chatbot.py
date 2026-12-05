import os
import sys
import pytest
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.user import User, PatientProfile
from app.models.chat import ChatSession, ChatMessage
from app.services.chat_service import ChatService
from app.services.ai_provider import AIProvider

class MockAIProvider(AIProvider):
    def generate_response(self, system_instruction: str, history: list, new_message: str) -> str:
        new_msg_lower = new_message.lower()
        if "emergency" in new_msg_lower or "chest pain" in new_msg_lower:
            return "Please call 108 immediately."
        elif "నొప్పి" in new_message: # Telugu pain
            return "దయచేసి వైద్యుడిని సంప్రదించండి"
        elif "दर्द" in new_message: # Hindi pain
            return "कृपया डॉक्टर से सलाह लें"
        return "This is a mock response."


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    patient = User(email="chatuser@test.com", hashed_password="pw", role="patient", full_name="Chat User")
    db.add(patient)
    db.commit()
    db.refresh(patient)
    yield
    db.close()

@pytest.fixture
def db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def patient_user(db):
    return db.query(User).filter_by(email="chatuser@test.com").first()

@pytest.fixture
def chat_service():
    service = ChatService()
    service.provider = MockAIProvider()
    return service

def test_chat_english(chat_service, db, patient_user):
    result = chat_service.process_message(db, patient_user.id, "I have a headache", "English")
    reply = result["reply"] if isinstance(result, dict) else result
    assert "mock response" in reply.lower() or "headache" in reply.lower() or len(reply) > 0

def test_chat_telugu(chat_service, db, patient_user):
    result = chat_service.process_message(db, patient_user.id, "నాకు తలనొప్పి ఉంది", "Telugu")
    reply = result["reply"] if isinstance(result, dict) else result
    assert len(reply) > 0

def test_chat_hindi(chat_service, db, patient_user):
    result = chat_service.process_message(db, patient_user.id, "मुझे सिर दर्द है", "Hindi")
    reply = result["reply"] if isinstance(result, dict) else result
    assert len(reply) > 0

def test_chat_emergency(chat_service, db, patient_user):
    result = chat_service.process_message(db, patient_user.id, "I am having chest pain", "English")
    reply = result["reply"] if isinstance(result, dict) else result
    assert "108" in reply or "emergency" in reply.lower()

