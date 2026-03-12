import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Model selection (can be overridden via env var)
# If the model name is invalid for your API version, set GEMINI_MODEL to a supported name.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.0")

try:
    model = genai.GenerativeModel(GEMINI_MODEL)
except Exception as e:
    model = None
    print(f"Failed to initialize Gemini model '{GEMINI_MODEL}': {e}")

from typing import Optional

def generate_insights(schema: dict, user_query: str, chat_history: Optional[list] = None) -> dict:
    if not api_key:
        # This is commonly caused by not setting GEMINI_API_KEY in your .env or environment.
        return {
            "sql_query": None,
            "chart_type": "none",
            "explanation": "GEMINI_API_KEY is not set. Please add it to your environment (e.g., in a .env file) and restart the server."
        }

    if not model:
        return {
            "sql_query": None,
            "chart_type": "none",
            "explanation": (
                f"Could not initialize Gemini model '{GEMINI_MODEL}'. "
                "Set GEMINI_MODEL to a supported model name for your API version (e.g., gemini-1.0)."
            )
        }

    prompt = f"""
    You are an expert Data Analyst AI for a CXO dashboard.
    
    The user has a database table named 'uploaded_data' with the following schema (columns and data types):
    {json.dumps(schema, indent=2)}
    
    The user's query is: "{user_query}"
    
    Analyze the schema and the query. You MUST output a valid JSON object matching this structure EXACTLY:
    {{
      "sql_query": "A valid SQLite query to fetch the requested data from the 'uploaded_data' table. Ensure column names are quoted if they contain spaces or special characters. If the question cannot be answered by the schema, set this to null. DO NOT hallucinate columns.",
      "chart_type": "The best Recharts chart type to visualize this data (choose from: 'bar', 'line', 'pie', 'scatter', 'area', or 'table' if just a number).",
      "explanation": "A concise, professional 1-2 sentence business insight summarizing what the data shows, tailored for an executive."
    }}
    
    If the user's query is conversational and refers to a previous context, infer the best chart type and SQL query taking the query into account.
    If the question is completely unrelated to the data or uses nonexistent columns, output a null sql_query and a polite explanation.
    
    Return ONLY the raw JSON object. Do not wrap it in markdown block quotes (```json).
    """
    
    try:
        response = model.generate_content(prompt)
        # Attempt to parse as JSON. Might need to strip markdown if the model includes it despite instruction
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        return json.loads(text.strip())
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        return {
            "sql_query": None,
            "chart_type": "none",
            "explanation": f"I encountered an error processing your query: {str(e)}"
        }
