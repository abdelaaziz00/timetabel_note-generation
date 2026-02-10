import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

try:
    client = genai.Client(api_key=api_key)
    print("Client created.")
    print(f"Client dir: {dir(client)}")
    
    if hasattr(client, 'models'):
        print(f"Client.models dir: {dir(client.models)}")
        try:
             # Try list method
             for m in client.models.list():
                 print(f"Model: {m.name}")
        except Exception as e:
            print(f"client.models.list failed: {e}")
            
except Exception as e:
    print(f"Overall Error: {e}")
