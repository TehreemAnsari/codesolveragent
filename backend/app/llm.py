import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

DEFAULT_SYSTEM = (
    "You are a careful Python assistant. Return ONLY valid Python code for a single file. "
    "The code must define at least one top-level function that solves the problem. "
    "Use only Python standard library. Avoid side effects and dangerous operations. "
    "Do not include explanations or markdown formatting, just pure Python code."
)

PROMPT_TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "..", "prompt_template.txt")

def _load_system_prompt() -> str:
    if os.path.exists(PROMPT_TEMPLATE_PATH):
        with open(PROMPT_TEMPLATE_PATH, "r", encoding="utf-8") as f:
            return f.read()
    return DEFAULT_SYSTEM

def build_messages(problem_text: str, examples: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]:
    system = _load_system_prompt()
    user = f"Problem:\n{problem_text}\n\nConstraints:\n- Only Python stdlib.\n- Write a function named 'solve' that takes the required parameters.\n- The function should return the result directly (not print it).\n"
    if examples:
        user += "\nExamples/Test cases (pairs of inputs, expected):\n"
        for ex in examples[:5]:
            user += f"- inputs={ex['inputs']}, expected={ex['expected']}\n"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user}
    ]

def call_llm(problem_text: str, examples: Optional[List[Dict[str, Any]]] = None) -> str:
    messages = build_messages(problem_text, examples)
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.0,
        max_tokens=1200,
    )
    content = response.choices[0].message.content
    return _extract_code(content)

def _extract_code(text: str) -> str:
    t = text.strip()
    if "```" in t:
        parts = t.split("```")
        for i, p in enumerate(parts):
            if i % 2 == 1:
                lines = p.strip().split("\n")
                if lines[0].strip().lower().startswith("python"):
                    return "\n".join(lines[1:]).strip()
                return p.strip()
    return t
