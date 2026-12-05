import sys
sys.path.insert(0, 'backend')
from fastapi.testclient import TestClient
from app.main import app
from app.api.deps import get_current_user
from app.models.user import User

client = TestClient(app)
mock_user = User(id=1, email='test@example.com', hashed_password='fake', full_name='Test User', role='patient')
app.dependency_overrides[get_current_user] = lambda: mock_user

queries = ['cold', 'severe cold and sneezing', 'chest pain and breathlessness', 'rashes on hands', 'ear pain', 'sinus headache']
for q in queries:
    res = client.post('/api/symptoms/analyze', json={'text': q, 'language': 'eng'})
    data = res.json()
    print(f"=== Query: {q} ===")
    print("Status:", res.status_code)
    print("Detected symptoms:", data.get("detected_symptoms"))
    print("Urgency:", data.get("overall_urgency"))
    print("Sources:", data.get("sources"))
    for c in data.get("possible_conditions", []):
        print(f"  - {c['condition']} ({c['recommended_specialist']}): {c['reason']}")
    print()
