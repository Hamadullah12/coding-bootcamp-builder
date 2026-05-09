import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()

if os.getenv("OPENAI_API_KEY"):
    print("Setup complete. Key loaded.")
else:
    print("ERROR: OPENAI_API_KEY missing.")
