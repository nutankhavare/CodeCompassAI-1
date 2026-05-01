import os
import requests
import json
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

def generate_chat_completion(prompt: str) -> str:
    """
    Send a prompt to Gemini 2.5 Flash Lite API and return the raw text response.
    Includes timeout handling and error fallback.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[Gemini Error] GEMINI_API_KEY is not set.")
        return "Unable to process your request. Please try again."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": 800,
            "temperature": 0.3
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=20)
        response.raise_for_status()
        data = response.json()
        
        candidates = data.get("candidates", [])
        if not candidates:
            return "Unable to process your request. Please try again."
            
        parts = candidates[0].get("content", {}).get("parts", [])
        if not parts:
            return "Unable to process your request. Please try again."
            
        return parts[0].get("text", "").strip()
        
    except requests.exceptions.Timeout:
        print("[Gemini Error] Request timed out.")
        return "Unable to process your request. Please try again."
    except requests.exceptions.RequestException as e:
        print(f"[Gemini API Error] {e}")
        return "Unable to process your request. Please try again."
    except Exception as e:
        print(f"[Gemini Processing Error] {e}")
        return "Unable to process your request. Please try again."
