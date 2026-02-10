import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("API Key not found!")
else:
    client = genai.Client(api_key=api_key)
    try:
        # Try to get the model directly to see if it exists
        model = client.models.get(model="models/gemini-1.5-flash")
        print(f"SUCCESS: Found {model.name}")
        print(f"Supported methods: {model.supported_generation_methods}")
    except Exception as e:
        print(f"FAILED to find models/gemini-1.5-flash: {e}")

    try:
        # Try without 'models/' prefix
        model = client.models.get(model="gemini-1.5-flash")
        print(f"SUCCESS: Found {model.name}")
    except Exception as e:
        print(f"FAILED to find gemini-1.5-flash: {e}")
