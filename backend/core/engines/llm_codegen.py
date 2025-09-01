from __future__ import annotations
from typing import Any, Dict
import json, os, subprocess, sys, tempfile, textwrap, pandas as pd
from openai import OpenAI
from backend.config.settings import settings

SYSTEM = """You write careful Python code that generates synthetic tabular data.

REQUIREMENTS:
- Use ONLY: standard library + pandas + numpy + faker.
- Provide a single function:
    def generate(n: int, seed: int | None = None, locale: str | None = None) -> "pd.DataFrame":
        ...
- Column names and their content should be realistic for the domain implied by the prompt.
- Respect types and obvious relations (e.g., end_date >= start_date if both exist).
- Do NOT read/write files; just return a DataFrame.
"""

CODE_PROMPT = """Write the generator module now for the following free-form request.

Request:
{prompt}

Expectations:
- Generate exactly n rows.
- If textual summaries are implied, produce multi-sentence coherent paragraphs.
- Dates must be ISO (YYYY-MM-DD).
- Phone numbers, if any, should follow international formats (E.164-like) unless specified.
- Return DataFrame with stable column order.

Provide only Python code (no markdown fences).
"""

def _call_openai_for_code(prompt_text: str) -> str:
    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.chat.completions.create(
        model=settings.llm_model_codegen,
        temperature=settings.llm_temperature,
        messages=[
            {"role":"system","content":SYSTEM},
            {"role":"user","content":CODE_PROMPT.format(prompt=prompt_text)}
        ],
    )
    code = resp.choices[0].message.content or ""
    # If fenced, strip backticks
    if "```" in code:
        seg = code.split("```", 1)[1]
        if seg.startswith("python"):
            seg = seg[len("python"):].lstrip()
        if "```" in seg:
            seg = seg.split("```", 1)[0]
        code = seg
    return code

def _run_in_subprocess(pycode: str, rows: int, seed: int | None, locale: str | None) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as td:
        module_path = os.path.join(td, "generator.py")
        with open(module_path, "w", encoding="utf-8") as f:
            f.write(pycode)

        runner = os.path.join(td, "runner.py")
        with open(runner, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent(f"""
                import json, pandas as pd
                import generator
                df = generator.generate(n={rows}, seed={seed if seed is not None else 'None'}, locale={repr(locale)})
                print(df.to_json(orient="records", force_ascii=False))
            """))

        try:
            proc = subprocess.run(
                [sys.executable, runner],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=90,
                check=True,
                env={**os.environ, "PYTHONWARNINGS":"ignore"},
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Codegen program failed: {e.stderr.decode()[:400]}")
        except subprocess.TimeoutExpired:
            raise RuntimeError("Codegen program timed out")

        try:
            records = json.loads(proc.stdout.decode())
            return pd.DataFrame(records)
        except Exception as e:
            raise RuntimeError(f"Codegen returned invalid JSON: {e}")

def generate_via_codegen(prompt: str, rows: int, seed: int | None, locale: str | None) -> pd.DataFrame:
    code = _call_openai_for_code(prompt)
    if not code.strip():
        raise RuntimeError("Empty code returned from model.")
    df = _run_in_subprocess(code, rows=rows, seed=seed, locale=locale or settings.default_locale)
    # Don’t assume columns; validators will handle types/regex/relations
    return df
