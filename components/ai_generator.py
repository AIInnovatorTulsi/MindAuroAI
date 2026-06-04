import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

MODE_CONTEXT = {
    "student":       "Use very simple language. Explain like teaching a 12-year-old. Avoid jargon.",
    "college":       "Use moderate technical language suitable for college students. Include some technical terms.",
    "professional":  "Use advanced technical depth. Include industry terminology, frameworks, and best practices.",
    "exam":          "Focus on key points, bullet-style, revision-ready. Include definitions, important facts, and memorizable lists.",
}

BRANCH_PROMPTS = {
    "definition":    "Provide a clear, concise definition (2-3 sentences).",
    "advantages":    "List at least 6 key advantages as bullet points.",
    "disadvantages": "List at least 6 key disadvantages/limitations as bullet points.",
    "importance":    "Explain the importance and significance in 3-4 detailed paragraphs.",
    "examples":      "Provide 6 real-world examples with brief explanations for each.",
    "applications":  "List 6 industry applications/use cases with brief descriptions.",
    "future_scope":  "Describe future trends, opportunities, and emerging directions in 3-4 paragraphs.",
    "explanation":   "Write a comprehensive explanation of 1000–1500 words covering all key aspects.",
    "related":       "List 8 related concepts/topics with one-line descriptions each.",
}

# Groq models tried in order — verified active June 2026
_FALLBACK_MODELS = [
    "llama-3.3-70b-versatile",          # best quality
    "meta-llama/llama-4-scout-17b-16e-instruct",  # fast & capable
    "qwen/qwen3-32b",                   # strong alternative
    "llama-3.1-8b-instant",             # fastest fallback
]


def _get_api_key() -> str:
    # 1. Try .env / environment variable (local dev)
    key = os.getenv("GROQ_API_KEY", "").strip()

    # 2. Try Streamlit secrets (cloud deployment)
    if not key or key == "your_groq_api_key_here":
        try:
            import streamlit as st
            key = st.secrets.get("GROQ_API_KEY", "").strip()
        except Exception:
            pass

    if not key or key == "your_groq_api_key_here":
        raise ValueError(
            "GROQ_API_KEY not set.\n"
            "Local: add to .env file  →  GROQ_API_KEY=gsk_...\n"
            "Cloud: add to Streamlit secrets  →  GROQ_API_KEY = 'gsk_...'"
        )
    return key


def _call_groq(prompt: str, temperature: float = 0.7, max_tokens: int = 8192) -> str:
    api_key = _get_api_key()
    client = Groq(api_key=api_key)
    last_error = None

    for model in _FALLBACK_MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are MindAuro, an expert educational assistant. "
                                   "Always respond with valid JSON only. No markdown, no code fences, no extra text.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            raw = response.choices[0].message.content.strip()
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw)
            return raw

        except Exception as e:
            err = str(e)
            # Skip to next model for ANY of these recoverable conditions
            _skip = (
                "429"                    in err or   # rate limit
                "rate_limit"             in err or
                "Rate limit"             in err or
                "503"                    in err or   # service unavailable
                "overloaded"             in err or
                "model_not_found"        in err or   # model doesn't exist on this key
                "model_decommissioned"   in err or   # model retired
                "decommissioned"         in err or
                "invalid_request_error"  in err or   # bad model name
                "400"                    in err or
                "404"                    in err or
                "not supported"          in err.lower() or
                "no longer supported"    in err.lower()
            )
            if _skip:
                last_error = e
                continue
            raise  # Only auth errors (401) bubble up immediately

    raise RuntimeError(
        f"Could not generate content — all models are currently unavailable.\n"
        f"Please try again in a moment.\nLast error: {last_error}"
    )


def _build_prompt(topic: str, mode: str) -> str:
    mode_ctx = MODE_CONTEXT.get(mode, MODE_CONTEXT["student"])
    return f"""You are MindAuro, an expert learning assistant.
Mode: {mode.upper()} — {mode_ctx}

Topic: {topic}

Generate comprehensive educational content. Return ONLY valid JSON with this exact structure:
{{
  "topic": "{topic}",
  "definition": "...",
  "advantages": ["point1", "point2", "point3", "point4", "point5", "point6"],
  "disadvantages": ["point1", "point2", "point3", "point4", "point5", "point6"],
  "importance": "...",
  "examples": [
    {{"title": "Example 1", "description": "..."}},
    {{"title": "Example 2", "description": "..."}},
    {{"title": "Example 3", "description": "..."}},
    {{"title": "Example 4", "description": "..."}},
    {{"title": "Example 5", "description": "..."}},
    {{"title": "Example 6", "description": "..."}}
  ],
  "applications": [
    {{"field": "Field 1", "description": "..."}},
    {{"field": "Field 2", "description": "..."}},
    {{"field": "Field 3", "description": "..."}},
    {{"field": "Field 4", "description": "..."}},
    {{"field": "Field 5", "description": "..."}},
    {{"field": "Field 6", "description": "..."}}
  ],
  "future_scope": "...",
  "explanation": "...",
  "related": [
    {{"concept": "Concept 1", "relation": "..."}},
    {{"concept": "Concept 2", "relation": "..."}},
    {{"concept": "Concept 3", "relation": "..."}},
    {{"concept": "Concept 4", "relation": "..."}},
    {{"concept": "Concept 5", "relation": "..."}},
    {{"concept": "Concept 6", "relation": "..."}},
    {{"concept": "Concept 7", "relation": "..."}},
    {{"concept": "Concept 8", "relation": "..."}}
  ]
}}

Content Guidelines:
- definition: {BRANCH_PROMPTS['definition']}
- advantages: {BRANCH_PROMPTS['advantages']}
- disadvantages: {BRANCH_PROMPTS['disadvantages']}
- importance: {BRANCH_PROMPTS['importance']}
- examples: {BRANCH_PROMPTS['examples']}
- applications: {BRANCH_PROMPTS['applications']}
- future_scope: {BRANCH_PROMPTS['future_scope']}
- explanation: {BRANCH_PROMPTS['explanation']}
- related: {BRANCH_PROMPTS['related']}

Return ONLY the JSON object. No markdown, no code fences, no extra text."""


def _build_explanation_prompt(topic: str, mode: str) -> str:
    mode_ctx = MODE_CONTEXT.get(mode, MODE_CONTEXT["student"])
    return f"""You are MindAuro, an expert educational writer.
Mode: {mode.upper()} — {mode_ctx}

Write a detailed, well-structured explanation of: {topic}

Requirements:
- Minimum 1000 words, ideally 1200-1500 words
- Use clear paragraphs with smooth transitions
- Cover: what it is, how it works, why it matters, key components, real-world impact
- Language must match the mode: {mode_ctx}
- Do NOT use bullet points — write in flowing prose paragraphs
- Do NOT include a title or heading — start directly with the content

Write the explanation now:"""


def _build_quiz_prompt(topic: str, mode: str) -> str:
    mode_ctx = MODE_CONTEXT.get(mode, MODE_CONTEXT["student"])
    return f"""You are MindAuro quiz generator.
Topic: {topic}
Mode: {mode.upper()} — {mode_ctx}

Generate the following in valid JSON format ONLY:

{{
  "mcqs": [
    {{
      "question": "...",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "answer": "A",
      "explanation": "..."
    }}
  ],
  "flashcards": [
    {{"front": "Question/Term", "back": "Answer/Definition"}}
  ],
  "interview_questions": [
    {{"question": "...", "answer": "..."}}
  ],
  "summary": "A concise 200-word summary of {topic}.",
  "cheat_sheet": [
    {{"point": "Key point 1", "detail": "..."}}
  ]
}}

Generate:
- 10 MCQs with explanations
- 8 flashcards
- 6 interview questions with detailed answers
- 1 summary paragraph
- 10 cheat sheet bullet points

Return ONLY valid JSON. No markdown, no code fences."""


def generate_content(topic: str, mode: str = "student") -> dict:
    # Call 1: structured JSON (definition, advantages, examples, etc.)
    prompt = _build_prompt(topic, mode)
    raw = _call_groq(prompt, temperature=0.7, max_tokens=6000)
    data = json.loads(raw)

    # Call 2: dedicated long-form explanation (1000-1500 words)
    exp_prompt = _build_explanation_prompt(topic, mode)
    explanation = _call_groq(exp_prompt, temperature=0.7, max_tokens=4096)
    data["explanation"] = explanation.strip()

    return data


def generate_quiz_content(topic: str, content: dict, mode: str = "student") -> dict:
    prompt = _build_quiz_prompt(topic, mode)
    raw = _call_groq(prompt, temperature=0.7, max_tokens=4096)
    return json.loads(raw)
