import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
try:
    client = genai.Client(api_key=api_key)
    print("Listing ALL models:")
    for m in client.models.list():
        print(f"{m.name}")
except Exception as e:
    print(f"Error: {e}")
