import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
try:
    client = genai.Client(api_key=api_key)
    print("Searching for flash models...")
    for m in client.models.list():
        if "flash" in m.name.lower():
            print(f"FOUND: {m.name}")
except Exception as e:
    print(f"Error: {e}")
