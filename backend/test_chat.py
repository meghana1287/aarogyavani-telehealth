import sys
sys.path.append('.')
from app.services.chat_service import ChatService
from app.core.database import SessionLocal

tests = [
    ("What should I do for a mild seasonal fever?", "eng"),
    ("I have rashes on my hands and they are itching.", "eng"),
    ("I have fever and cough.", "eng"),
    ("What are warning signs that require urgent medical attention?", "eng"),
    ("Who won the cricket world cup?", "eng"),
    ("నాకు కొంచెం జ్వరం మరియు దగ్గు ఉంది. నేను ఏమి చేయాలి?", "te-IN"), # Telugu health question
    ("मुझे तेज बुखार और सिरदर्द है।", "hi-IN") # Hindi health question
]

db = SessionLocal()
service = ChatService()

for msg, lang in tests:
    print(f"\n--- Testing: '{msg}' ({lang}) ---")
    try:
        reply = service.process_message(db, 1, msg, lang)
        print("Reply:\n" + reply)
    except Exception as e:
        print(f"Error: {e}")
