import os
import sys

# Simulate the exact code from chat_service.py
file_path = r'c:\Users\jagad\OneDrive\Desktop\project\backend\app\services\chat_service.py'
dir1 = os.path.dirname(os.path.dirname(os.path.dirname(file_path)))
env_path = os.path.join(dir1, '.env')

print(f'Attempting to load from: {env_path}')
print(f'File exists: {os.path.exists(env_path)}')

api_key = ''
placeholder = 'your-google-gemini-api-key-here'

if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('GEMINI_API_KEY=') or line.startswith('GOOGLE_API_KEY='):
                val = line.split('=', 1)[1].strip().strip('"').strip("'")
                if val and val != placeholder and len(val) > 10:
                    api_key = val
                    break

print(f'Extracted API Key: {api_key}')
