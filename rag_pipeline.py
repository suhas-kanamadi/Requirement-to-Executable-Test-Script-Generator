"""
rag_pipeline.py
---------------
Core pipeline logic.
Handles:
  - Embedding the user requirement
  - Retrieving relevant patterns from ChromaDB
  - Building the prompt
  - Calling Gemini API
  - Parsing the structured output
"""

import re
import chromadb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer


# ─────────────────────────────────────────────────────────────
#  Singleton loaders  (loaded once, reused across calls)
# ─────────────────────────────────────────────────────────────

_embed_model = None
_chroma_collection = None


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        _embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embed_model


def _get_collection(db_path: str = "./chroma_db"):
    global _chroma_collection
    if _chroma_collection is None:
        client = chromadb.PersistentClient(path=db_path)
        _chroma_collection = client.get_collection("test_patterns")
    return _chroma_collection


# ─────────────────────────────────────────────────────────────
#  Step 1 — Retrieve relevant test patterns
# ─────────────────────────────────────────────────────────────

def retrieve_patterns(requirement: str, top_k: int = 4) -> list[str]:
    """
    Embed the requirement and find the top_k most similar
    test patterns from the knowledge base.
    """
    model = _get_embed_model()
    collection = _get_collection()

    query_embedding = model.encode([requirement]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    # results["documents"] is a list of lists
    patterns = results["documents"][0] if results["documents"] else []
    return patterns


# ─────────────────────────────────────────────────────────────
#  Step 2 — Build the prompt
# ─────────────────────────────────────────────────────────────

def build_rag_prompt(requirement: str, patterns: list[str]) -> str:
    context_block = "\n".join(
        [f"  - {p}" for p in patterns]
    ) if patterns else "  - (No patterns retrieved)"

    prompt = f"""You are a senior QA engineer. Your task is to generate exactly 3 structured software test cases from the requirement below.

REQUIREMENT:
"{requirement}"

RETRIEVED TEST PATTERNS (use as style and structure reference only — do not copy):
{context_block}

INSTRUCTIONS:
1. Generate EXACTLY 3 test cases:
   - Test Case 1: POSITIVE (valid/happy path)
   - Test Case 2: NEGATIVE (invalid input or error scenario)
   - Test Case 3: EDGE CASE (boundary value or unusual condition)

2. Use EXACTLY this format for each test case (no deviations):

TC-001 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
  3. [step three]
Expected Result: [what should happen]
Type: POSITIVE

TC-002 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
Expected Result: [what should happen]
Type: NEGATIVE

TC-003 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
Expected Result: [what should happen]
Type: EDGE CASE

3. Make test cases specific to the requirement — do not use generic placeholder text.
4. Do not add any explanation before or after the test cases.
"""
    return prompt


def build_direct_prompt(requirement: str) -> str:
    """Prompt WITHOUT RAG context — used for baseline comparison."""
    prompt = f"""You are a senior QA engineer. Your task is to generate exactly 3 structured software test cases from the requirement below.

REQUIREMENT:
"{requirement}"

INSTRUCTIONS:
1. Generate EXACTLY 3 test cases:
   - Test Case 1: POSITIVE (valid/happy path)
   - Test Case 2: NEGATIVE (invalid input or error scenario)
   - Test Case 3: EDGE CASE (boundary value or unusual condition)

2. Use EXACTLY this format for each test case:

TC-001 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
  3. [step three]
Expected Result: [what should happen]
Type: POSITIVE

TC-002 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
Expected Result: [what should happen]
Type: NEGATIVE

TC-003 | [Title]
Preconditions: [what must be set up before the test]
Steps:
  1. [step one]
  2. [step two]
Expected Result: [what should happen]
Type: EDGE CASE

3. Make test cases specific to the requirement.
4. Do not add any explanation before or after the test cases.
"""
    return prompt


# ─────────────────────────────────────────────────────────────
#  Step 3 — Call Gemini
# ─────────────────────────────────────────────────────────────

def call_gemini(prompt: str, api_key: str) -> str:
    """Call Google Gemini 1.5 Flash and return raw text."""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.3,   # lower = more structured/deterministic
            max_output_tokens=1500,
        )
    )
    return response.text


# ─────────────────────────────────────────────────────────────
#  Step 4 — Parse LLM output into structured dicts
# ─────────────────────────────────────────────────────────────

def parse_test_cases(raw_text: str) -> list[dict]:
    """
    Parse the LLM's text output into a list of test case dicts.
    Returns a list of dicts with keys:
      id, title, preconditions, steps, expected_result, type
    """
    test_cases = []

    # Split on TC-00N pattern
    blocks = re.split(r"(TC-\d{3})", raw_text)

    # blocks = ['', 'TC-001', ' | Title\nPreco...', 'TC-002', ' | Title\n...', ...]
    i = 1
    while i < len(blocks) - 1:
        tc_id = blocks[i].strip()
        body  = blocks[i + 1] if i + 1 < len(blocks) else ""

        # Extract title (everything before the first newline after |)
        title_match = re.match(r"\s*\|\s*(.+)", body)
        title = title_match.group(1).strip() if title_match else "Untitled"

        # Extract Preconditions
        pre_match = re.search(
            r"Preconditions?:\s*(.+?)(?=Steps:|$)", body,
            re.DOTALL | re.IGNORECASE
        )
        preconditions = pre_match.group(1).strip() if pre_match else "None"

        # Extract Steps
        steps_match = re.search(
            r"Steps?:\s*(.+?)(?=Expected Result:|$)", body,
            re.DOTALL | re.IGNORECASE
        )
        steps_raw = steps_match.group(1).strip() if steps_match else ""
        # Clean up steps into a neat list
        steps = [
            re.sub(r"^\d+\.\s*", "", s).strip()
            for s in steps_raw.split("\n")
            if s.strip() and not s.strip().startswith("#")
        ]

        # Extract Expected Result
        expected_match = re.search(
            r"Expected Result:\s*(.+?)(?=Type:|TC-\d{3}|$)", body,
            re.DOTALL | re.IGNORECASE
        )
        expected = expected_match.group(1).strip() if expected_match else "Not specified"

        # Extract Type
        type_match = re.search(
            r"Type:\s*(POSITIVE|NEGATIVE|EDGE CASE)", body,
            re.IGNORECASE
        )
        tc_type = type_match.group(1).upper() if type_match else "UNKNOWN"

        test_cases.append({
            "id": tc_id,
            "title": title,
            "preconditions": preconditions,
            "steps": steps,
            "expected_result": expected,
            "type": tc_type,
        })

        i += 2

    return test_cases


# ─────────────────────────────────────────────────────────────
#  Main pipeline functions (called by app.py)
# ─────────────────────────────────────────────────────────────

def run_rag_pipeline(requirement: str, api_key: str, top_k: int = 4):
    """Full RAG pipeline: retrieve → prompt → LLM → parse."""
    patterns = retrieve_patterns(requirement, top_k=top_k)
    prompt   = build_rag_prompt(requirement, patterns)
    raw      = call_gemini(prompt, api_key)
    parsed   = parse_test_cases(raw)
    return {
        "test_cases": parsed,
        "retrieved_patterns": patterns,
        "raw_output": raw,
        "prompt": prompt,
    }


def run_direct_pipeline(requirement: str, api_key: str):
    """Direct LLM pipeline (no RAG): prompt → LLM → parse. Used as baseline."""
    prompt = build_direct_prompt(requirement)
    raw    = call_gemini(prompt, api_key)
    parsed = parse_test_cases(raw)
    return {
        "test_cases": parsed,
        "retrieved_patterns": [],
        "raw_output": raw,
        "prompt": prompt,
    }
