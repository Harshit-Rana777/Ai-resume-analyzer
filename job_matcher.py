"""Modules 4, 5, 6: role dataset, TF-IDF + cosine matching, and skill-gap analysis.

Score = 0.6 * skill coverage + 0.4 * TF-IDF cosine similarity (both on job-related
skills only, so personal details can never influence the result).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = Path(__file__).parent / "data"
COVERAGE_WEIGHT = 0.6
SIMILARITY_WEIGHT = 0.4


def load_roles(path: str = str(DATA_DIR / "job_roles.csv")) -> pd.DataFrame:
    df = pd.read_csv(path).fillna("")
    df["skills"] = df["required_skills"].apply(
        lambda s: [x.strip().lower() for x in s.split(";") if x.strip()]
    )
    return df


def _doc(skills) -> str:
    return "|".join(sorted(skills))


def score_roles(found_skills: set, roles: pd.DataFrame) -> pd.DataFrame:
    """Score the resume against every role; returns rows sorted best-first."""
    docs = [_doc(s) for s in roles["skills"]]
    resume_doc = _doc(found_skills)

    similarities = np.zeros(len(roles))
    if found_skills:
        # Each skill is one token; IDF makes rarer skills count for more.
        vec = TfidfVectorizer(analyzer=lambda d: [t for t in d.split("|") if t])
        matrix = vec.fit_transform(docs + [resume_doc])
        similarities = cosine_similarity(matrix[-1], matrix[:-1]).ravel()

    rows = []
    for (_, role), sim in zip(roles.iterrows(), similarities):
        required = role["skills"]
        matched = [s for s in required if s in found_skills]
        missing = [s for s in required if s not in found_skills]
        coverage = len(matched) / len(required) if required else 0.0
        score = COVERAGE_WEIGHT * coverage + SIMILARITY_WEIGHT * float(sim)
        rows.append(
            {
                "role": role["role"],
                "score": round(score * 100, 1),
                "coverage": round(coverage * 100, 1),
                "similarity": round(float(sim) * 100, 1),
                "matched": matched,
                "missing": missing,
            }
        )
    return pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)


def skill_gap(found_skills: set, role_row: pd.Series) -> dict:
    return {"found": role_row["matched"], "missing": role_row["missing"]}
