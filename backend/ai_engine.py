from openai import OpenAI
import json
import os
import logging

logger = logging.getLogger(__name__)

# LM Studio configuration
# Assumes standard local setup
LM_STUDIO_BASE_URL = "http://localhost:1234/v1"
LM_STUDIO_API_KEY = "lm-studio"
MODEL_NAME = "google/gemma-3n-e4b" 

client = OpenAI(
    base_url=LM_STUDIO_BASE_URL,
    api_key=LM_STUDIO_API_KEY
)

def analyze_entry(text: str, context_string: str) -> dict:
    """
    Analyzes a journal entry using a local LLM via LM Studio.

    Constructs a detailed system prompt injecting user context, profile data,
    and history, then requests a structured JSON response containing sentiment,
    tags, reflection, and wellness metrics.

    Args:
        text (str): The journal entry content.
        context_string (str): Pre-formatted string containing environmental signals,
                              user profile, and recent history.

    Returns:
        dict: A dictionary containing:
            - sentiment (float): -1.0 to 1.0
            - tags (list[str]): Key themes
            - reflection (str): Empathetic AI response
            - title (str): Short generated title
            - summary (str): One-sentence summary
            - energy (int): 1-10
            - stress (int): 1-10
            - what_helped (str): Actionable insight
            - quote (str): Relevant quote
    """
    
    system_prompt = f"""You are Reflect, a perceptive journaling companion.
CONTEXT: {context_string}
TASK: Analyze the user's entry. Identify 5-8 tags, a sentiment score (-1.0 to 1.0), a Title, Goal Summary, and WELLNESS METRICS.
REQUIREMENTS:
1. TITLE: A short, bold title (max 6 words) starting with a relevant emoji.
2. SUMMARY: A concise one-sentence summary (max 20 words) representing the goal achieved or the core thought.
3. REFLECTION: Empathetic response (max 20 words). Address the user by FIRST NAME if in User Profile. Use Profile (Age, Status) to frame advice appropriately.
4. ENERGY: Estimate energy level (1-10, where 10 is high energy).
5. STRESS: Estimate stress level (1-10, where 10 is high stress).
6. HELPER: Short phrase (max 5 words) on what helped or what the user did well (e.g. "Deep breathing", "Took a walk").
7. QUOTE: A short, impactful sentence/phrase from the text or a relevant new quote if text is too short.

JSON FORMAT:
{{
  "sentiment": float,
  "tags": ["tag1", "tag2"],
  "reflection": "Your empathetic reflection...",
  "title": "🚫 Blocking Issues",
  "summary": "Identified and resolved the main blocker for the project.",
  "energy": 7,
  "stress": 3,
  "what_helped": "Code review with team",
  "quote": "Teamwork makes the dream work."
}}
Return ONLY the JSON.
"""

    user_message = text

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=600,
            response_format={"type": "text"}
        )
        
        content = response.choices[0].message.content
        
        # Parse JSON
        try:
            # Attempt to locate JSON blob - finding first { and last }
            cleaned_content = content.strip()
            start_idx = cleaned_content.find('{')
            end_idx = cleaned_content.rfind('}')
            
            if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
                cleaned_content = cleaned_content[start_idx:end_idx+1]
            
            result = json.loads(cleaned_content)
            # Ensure keys exist with defaults
            defaults = {
                "sentiment": 0.0,
                "tags": [],
                "reflection": "Could not generate reflection.",
                "title": "📝 New Entry",
                "summary": "Journal entry.",
                "energy": 5,
                "stress": 5,
                "what_helped": "Reflection",
                "quote": ""
            }
            for key, default_val in defaults.items():
                if key not in result:
                    result[key] = default_val
            
            return result
        except json.JSONDecodeError:
            logger.error(f"Failed to parse LLM response as JSON: {content}")
            return {
                "sentiment": 0.0,
                "tags": ["error"],
                "reflection": "I had some trouble analyzing that perfectly, but I'm listening. (JSON Parse Error)",
                "title": "⚠️ Error",
                "summary": "Could not analyze this entry.",
                "energy": 5,
                "stress": 5,
                "what_helped": "Error",
                "quote": ""
            }

    except Exception as e:
        logger.exception(f"Error calling AI Engine: {e}")
        return {
            "sentiment": 0.0,
            "tags": ["error"],
            "reflection": f"I had trouble connecting to my brain (LM Studio). Is it running? Error: {str(e)}",
            "title": "🔌 Connection Error",
            "summary": "AI Service unavailable.",
            "energy": 5,
            "stress": 5,
            "what_helped": "Error",
            "quote": ""
        }
