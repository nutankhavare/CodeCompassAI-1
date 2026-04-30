import os
from groq import Groq

# Load API key from environment variable

_client = None


def get_client() -> Groq:
    """Lazily initialize the Groq client."""
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set.")
        _client = Groq(api_key=api_key)
    return _client


def generate_ai_response(prompt: str) -> str:
    """
    Send a prompt to Groq LLaMA3 and return the raw text response.
    Returns an empty string if the call fails.
    """
    try:
        client = get_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,      # Low temp = more factual, consistent output
            max_tokens=1024,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Groq Error] {e}")
        return ""
