import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("API Key not found")
else:
    client = genai.Client(api_key=api_key)
    try:
        print("--- Available Models ---")
        for m in client.models.list():
            # The structure might vary, just print the object or name
            print(m.name)
    except Exception as e:
        print(f"Error: {e}")
