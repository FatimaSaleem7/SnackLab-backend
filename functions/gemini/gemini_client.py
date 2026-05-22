# ============================================================
# FILE: gemini/gemini_client.py
# PURPOSE: Establishes connection to Gemini 1.5 Flash API
#          and provides structured response utilities.
#
# This acts as the AI Reasoning Engine for the ReAct agent loop.
# The multi-agent backend calls this for natural language reasoning
# that augments the ML classifiers (Naive Bayes, KNN, etc.)
# ============================================================

import os
import json
import google.generativeai as genai
from typing import Optional


# -------------------------------------------------------
# Configure Gemini from environment variable
# Set GEMINI_API_KEY in your Firebase Cloud Functions config:
#   firebase functions:config:set gemini.key="YOUR_KEY"
# -------------------------------------------------------

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Default model — Flash is fast and cost-efficient for children's content
GEMINI_MODEL = "gemini-1.5-flash"


def get_model(temperature: float = 0.7) -> genai.GenerativeModel:
    """
    Returns a configured Gemini GenerativeModel instance.

    temperature:
      0.3 → factual, consistent answers (nutrition facts)
      0.7 → creative, child-friendly explanations
      0.9 → fun mission descriptions and storytelling
    """
    generation_config = genai.types.GenerationConfig(
        temperature=temperature,
        max_output_tokens=512,
        top_p=0.9,
    )

    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT",       "threshold": "BLOCK_LOW_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH",      "threshold": "BLOCK_LOW_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT","threshold": "BLOCK_LOW_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT","threshold": "BLOCK_LOW_AND_ABOVE"},
    ]

    return genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        generation_config=generation_config,
        safety_settings=safety_settings,
    )


def call_gemini(prompt: str, temperature: float = 0.7) -> str:
    """
    Sends a prompt to Gemini and returns the text response.
    Falls back gracefully if API key is missing (dev mode).
    """
    if not GEMINI_API_KEY:
        return "[Gemini not configured — set GEMINI_API_KEY environment variable]"

    try:
        model = get_model(temperature=temperature)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"[GeminiClient] Error calling Gemini: {e}")
        return f"[Gemini error: {str(e)}]"


def call_gemini_json(prompt: str, temperature: float = 0.3) -> Optional[dict]:
    """
    Calls Gemini and expects a JSON response.
    Parses and returns the dict, or None on failure.

    Use for structured data generation (e.g. mission stories).
    """
    json_prompt = prompt + "\n\nRespond ONLY with valid JSON. No markdown, no extra text."

    raw = call_gemini(json_prompt, temperature=temperature)

    # Strip markdown code fences if present
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1])

    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"[GeminiClient] JSON parse error: {e}\nRaw: {raw[:200]}")
        return None


def build_chat_session(system_instruction: str) -> genai.ChatSession:
    """
    Creates a multi-turn chat session with a system instruction.
    Used for the ReAct agent loop in main.py.
    """
    model = genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        system_instruction=system_instruction,
        generation_config=genai.types.GenerationConfig(
            temperature=0.5,
            max_output_tokens=1024,
        ),
    )
    return model.start_chat(history=[])


# -------------------------------------------------------
# Quick test
# -------------------------------------------------------
if __name__ == "__main__":
    print("Testing Gemini client...")
    response = call_gemini(
        "Say hello to a 10-year-old child in 1 sentence. Be fun and friendly.",
        temperature=0.9
    )
    print(f"Response: {response}")