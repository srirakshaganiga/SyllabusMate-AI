import os
from dotenv import load_dotenv
from google import genai


load_dotenv()

os.environ["GOOGLE_GENAI_HTTP_CLIENT"] = "httpx"

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found! Check your .env file.")

else:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents="Explain Artificial Intelligence in simple words."
        )

        print("\nGemini Response:\n")
        print(response.text)

        client.close()

    except Exception as e:
        print("Gemini Error:", e)