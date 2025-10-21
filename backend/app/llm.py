import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

# ---------------------------------------------------------------------
# Load API key and model from .env
# ---------------------------------------------------------------------
load_dotenv()

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# ---------------------------------------------------------------------
# Default system prompt (base safety)
# ---------------------------------------------------------------------
DEFAULT_SYSTEM = (
    "You are a careful Python assistant. Return ONLY valid Python code for a single file.\n"
    "The code must define a top-level function named `solve` that directly matches the test case inputs.\n"
    "Examples:\n"
    "- For [[[1,2],3]] use: def solve(a, b): ...\n"
    "- For [[['hello'],'olleh']] use: def solve(s): ...\n"
    "Do NOT define def solve(inputs) or take a list as one argument unless the input itself is a list.\n"
    "Return results directly, not via print().\n"
    "Use only Python standard library. Avoid side effects or dangerous operations.\n"
    "Do not include explanations, markdown, or text—return pure Python code."
)

PROMPT_TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "..", "prompt_template.txt")

# ---------------------------------------------------------------------
# Helper to load optional prompt template
# ---------------------------------------------------------------------
def _load_system_prompt() -> str:
    if os.path.exists(PROMPT_TEMPLATE_PATH):
        with open(PROMPT_TEMPLATE_PATH, "r", encoding="utf-8") as f:
            return f.read()
    return DEFAULT_SYSTEM

# ---------------------------------------------------------------------
# Build chat messages for OpenAI
# ---------------------------------------------------------------------
def build_messages(problem_text: str, examples: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]:
    system = _load_system_prompt()
    user = f"""Problem:
{problem_text}

Guidelines:
- Write a function named `solve` whose parameters match the test-case arguments exactly.
- For test case input like ["hello"], treat the argument as a single string, not a list of strings.
- Do NOT index into parameters unless the problem explicitly requires it.
- Return the reversed string using slicing, e.g. s[::-1].
- Return the result directly (no prints).

"""
    if examples:
        user += "Test Cases (examples):\n"
        for ex in examples[:5]:
            user += f"- inputs={ex['inputs']}, expected={ex['expected']}\n"

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user}
    ]

# ---------------------------------------------------------------------
# Core call to OpenAI
# ---------------------------------------------------------------------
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

# ---------------------------------------------------------------------
# Extract code from response
# ---------------------------------------------------------------------
def _extract_code(text: str) -> str:
    t = text.strip()
    if "```" in t:
        parts = t.split("```")
        for i, p in enumerate(parts):
            if i % 2 == 1:
                lines = p.strip().split("\n")
                if lines and lines[0].strip().lower().startswith("python"):
                    return "\n".join(lines[1:]).strip()
                return p.strip()
    return t
