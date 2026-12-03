"""Module 3: controlled-vocabulary skill extraction."""
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from text_cleaner import clean_text

DATA_DIR = Path(__file__).parent / "data"


@lru_cache(maxsize=1)
def load_skill_dictionary(path: str = str(DATA_DIR / "skill_dictionary.csv")) -> pd.DataFrame:
    df = pd.read_csv(path).fillna("")
    df["skill"] = df["skill"].str.strip().str.lower()
    return df


def _pattern(term: str) -> re.Pattern:
    # Custom boundaries so "c++" / "c#" / ".net" match and "java" does not match "javascript".
    return re.compile(r"(?<![a-z0-9+#])" + re.escape(term) + r"(?![a-z0-9+#])")


@lru_cache(maxsize=1)
def _compiled() -> list:
    rows = []
    for r in load_skill_dictionary().itertuples():
        terms = {r.skill} | {a.strip().lower() for a in str(r.aliases).split("|") if a.strip()}
        rows.append((r.skill, r.category, [_pattern(clean_text(t)) for t in terms]))
    return rows


def extract_skills(raw_text: str) -> dict:
    """Return {category: [skills found]} using keyword matching on cleaned text."""
    text = clean_text(raw_text)
    found: dict = {}
    for skill, category, patterns in _compiled():
        if any(p.search(text) for p in patterns):
            found.setdefault(category, []).append(skill)
    return {cat: sorted(skills) for cat, skills in sorted(found.items())}


def flatten(skills_by_category: dict) -> set:
    return {s for skills in skills_by_category.values() for s in skills}
