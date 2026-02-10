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
        print("Fetching available models...")
        # Note: The Method might vary slightly depending on library version, 
        # but client.models.list_models() is standard for the new SDK.
        for m in client.models.list(config={"page_size": 100}):
            print(f"Model ID: {m.name}")
            # print(dir(m)) # Uncomment to debug attributes if needed
    except Exception as e:
        print(f"Error listing models: {e}")
