# backend/core/engines/baseline.py
from typing import Any, Dict
import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

def ksa_mobile() -> str:
    return "05" + "".join(str(random.randint(0,9)) for _ in range(8))

def sample_lognormal(mean: float, sigma: float) -> float:
    import math, random
    return round(math.exp(random.normalvariate(mean, sigma)), 2)

def gen_date_between(start_iso: str, end_iso: str) -> datetime:
    start = datetime.fromisoformat(start_iso)
    end = datetime.fromisoformat(end_iso)
    delta = (end - start).days or 1
    return start + timedelta(days=random.randint(0, delta))

def generate_baseline(spec) -> pd.DataFrame:
    fake = Faker(spec.locale or "ar_SA")
    random.seed(spec.seed)
    Faker.seed(spec.seed or 0)

    cols = list(spec.columns.keys())
    rows = []
    for _ in range(spec.rows):
        r: Dict[str, Any] = {}
        # pre-generate opened_at for lag logic
        opened_val = None

        for col, cd in spec.columns.items():
            t = cd.get("type", "text")

            if t == "name":
                r[col] = fake.name()
            elif t == "email":
                r[col] = fake.email()
            elif t == "integer":
                r[col] = random.randint(int(cd.get("min", 0)), int(cd.get("max", 100)))
            elif t == "float":
                lo, hi = float(cd.get("min", 0.0)), float(cd.get("max", 1.0))
                r[col] = round(random.uniform(lo, hi), 2)
            elif t == "choice":
                options = cd.get("options", [])
                weights = cd.get("weights", None)
                r[col] = random.choices(options, weights=weights, k=1)[0] if options else None
            elif t == "regex":
                pattern = cd.get("pattern", "")
                if pattern.startswith("^05"):
                    r[col] = ksa_mobile()
                else:
                    # simple fallback: random digits of same length if pattern like ^\d{N}$
                    m = __import__("re").match(r"^\^\\d\{(\d+)\}\$$", pattern or "")
                    if m:
                        n = int(m.group(1))
                        r[col] = "".join(str(random.randint(0,9)) for _ in range(n))
                    else:
                        r[col] = fake.lexify(text="??????")
            elif t == "date":
                start = cd.get("start", "2024-01-01")
                end = cd.get("end", datetime.utcnow().date().isoformat())
                val = gen_date_between(start, end)
                r[col] = val.date().isoformat()
                if col == "opened_at":
                    opened_val = val
            elif t == "boolean":
                r[col] = bool(random.getrandbits(1))
            elif t == "text":
                # short text by default
                nb = int(cd.get("nb_words", 3))
                r[col] = " ".join(fake.words(nb))
            else:
                r[col] = fake.word()

        # Cross-field: if closed_at exists, ensure it's >= opened_at and apply optional max_lag_days
        if "closed_at" in r:
            max_lag = int(spec.columns.get("closed_at", {}).get("max_lag_days", 30))
            if opened_val:
                min_date = opened_val
                max_date = opened_val + timedelta(days=max_lag)
                r["closed_at"] = gen_date_between(min_date.date().isoformat(), max_date.date().isoformat()).date().isoformat()
            elif "opened_at" in r:
                # if opened_at string only, keep order by max(original, opened_at)
                if r["opened_at"]:
                    o = datetime.fromisoformat(str(r["opened_at"]))
                    r["closed_at"] = max(str(r["closed_at"]), o.date().isoformat())

        rows.append(r)

    df = pd.DataFrame(rows, columns=cols)
    return df
