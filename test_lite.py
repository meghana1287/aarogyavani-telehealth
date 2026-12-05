import os
from google import genai
from google.genai import types
import time

api_key = os.environ.get('GEMINI_API_KEY', '')
client = genai.Client(api_key=api_key)

try:
    print('Calling gemini-3.5-flash-lite...')
    start = time.time()
    resp = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents='Say hello',
        config=types.GenerateContentConfig(temperature=0.4, max_output_tokens=10)
    )
    print(f'Response ({time.time()-start:.2f}s): {resp.text}')
except Exception as e:
    print(f'Error: {e}')
