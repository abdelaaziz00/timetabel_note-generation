import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("API Key not found!")
else:
    try:
        client = genai.Client(api_key=api_key)
        models = list(client.models.list(config={"page_size": 100}))
        for m in models:
            if "flash" in m.name:
                print(m.name)
    except Exception as e:
        print(f"Error listing models: {e}")
