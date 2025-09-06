import os

from dotenv import load_dotenv
from groq import Groq
from openai import OpenAI
from backend.utils.utility import build_llm_input, build_messages, call_llm, load_existing_csv, merge_datasets, parse_llm_output, to_csv_response

# Load environment first
load_dotenv()

# Debug
print("Environment variables loaded:")
print(f"OPENAI_API_KEY exists: {bool(os.getenv('OPENAI_API_KEY'))}")
print(f"OPENAI_MODEL: {os.getenv('OPENAI_MODEL', 'not found')}")
print(f"GROQ_API_KEY exists: {bool(os.getenv('GROQ_API_KEY'))}")
print(f"GROQ_MODEL: {os.getenv('GROQ_MODEL', 'not found')}")

try:
    from backend.config import settings
    print("Settings loaded successfully:")
    print(f"  openai_model: {settings.openai_model}")
    print(f"  openai_api_key exists: {bool(settings.openai_api_key)}")
except Exception as e:
    print(f"Error importing settings: {e}")
    class FallbackSettings:
        openai_model = os.getenv("OPENAI_MODEL", "gpt-4")
        openai_api_key = os.getenv("OPENAI_API_KEY")
    settings = FallbackSettings()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY is not set. Please export it or add it to .env")

# ✅ Initialize OpenAI + Groq clients
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


async def _generate_with_model(provider, model, rows, prompt, csv):
    # 1. Load existing CSV
    existing_df, headers = await load_existing_csv(csv)

    # 2. Build LLM input
    llm_input = build_llm_input(rows, headers, prompt, existing_df)

    # 3. Wrap in messages
    messages = build_messages(llm_input)

    # 4. Call LLM
    generated = await call_llm(provider, model, messages, client=client, groq_client=groq_client)

    # 5. Parse LLM output
    new_df = parse_llm_output(generated)

    # 6. Merge datasets
    final_df = merge_datasets(existing_df, new_df)

    # 7. Return CSV
    return to_csv_response(final_df, provider)
