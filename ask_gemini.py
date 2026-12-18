
from google import genai
from dotenv import dotenv_values

api_key = dotenv_values(".env").get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API key missing")

client = genai.Client(api_key=api_key)

question = input("Enter your question: ")

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=question
)

print("\nGemini Response:")
print(response.text)
