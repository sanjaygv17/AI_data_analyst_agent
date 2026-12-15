import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# Gemini configuration
MODEL_NAME = "gemini-3.5-flash-lite"

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)


def ask_llm(system, messages, max_tokens=1000):
    """
    Send messages to Gemini and return its response.

    Args:
        system (str): System instructions for the LLM.
        messages (list): Conversation messages.
        max_tokens (int): Maximum output tokens.

    Returns:
        str: Gemini's generated response.
    """

    # Convert messages into Gemini conversation format
    contents = []

    for message in messages:
        role = message["role"]

        # Gemini uses 'model' instead of 'assistant'
        if role == "assistant":
            role = "model"

        if role not in ("user", "model"):
            raise ValueError(f"Unsupported message role: {role}")

        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=message["content"])]
            )
        )

    # Generate response
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text