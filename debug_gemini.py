import sys
sys.path.insert(0, 'backend')
from app.services.gemini_reasoner import GeminiReasoner
import logging
logging.basicConfig(level=logging.DEBUG)

reasoner = GeminiReasoner()
print('Starting analysis for knee ache...')
result = reasoner.analyze('knee ache')
print('Analysis result:', result)
