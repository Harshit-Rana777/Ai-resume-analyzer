"""Module 6 (part): rule-based learning roadmap."""
import pandas as pd

from skill_extractor import load_skill_dictionary

# Learn prerequisites first; unknown categories go last.
CATEGORY_ORDER = ["Programming", "Databases", "Data", "ML", "Computer Vision",
                  "Backend", "Tools", "Cloud and DevOps"]
PRACTICE = {
    "Programming": "write 3 small programs",
    "Databases": "practise 20 queries on a sample database",
    "Data": "analyse one public dataset end to end",
    "ML": "train and evaluate a model on a public dataset",
    "Computer Vision": "build a small image-based demo",
    "Backend": "build and test a small API",
    "Tools": "use it in one real project",
    "Cloud and DevOps": "deploy a small project",
}


def generate_roadmap(missing_skills: list, max_weeks: int = 8) -> list:
    """Return [{'week': 1, 'skills': [...], 'topics': [...], 'practice': '...'}, ...]."""
    if not missing_skills:
        return []
    d = load_skill_dictionary().set_index("skill")
    items = []
    for s in missing_skills:
        cat = d.loc[s, "category"] if s in d.index else "Tools"
        topic = d.loc[s, "learning_topic"] if s in d.index else s
        order = CATEGORY_ORDER.index(cat) if cat in CATEGORY_ORDER else len(CATEGORY_ORDER)
        items.append((order, s, cat, topic))
    items.sort()

    # Up to two related skills per week, capped at max_weeks.
    per_week = 1 if len(items) <= max_weeks else 2
    roadmap = []
    for i in range(0, len(items), per_week):
        chunk = items[i:i + per_week]
        if len(roadmap) >= max_weeks:
            roadmap[-1]["skills"] += [c[1] for c in chunk]
            roadmap[-1]["topics"] += [c[3] for c in chunk]
            continue
        roadmap.append({
            "week": len(roadmap) + 1,
            "skills": [c[1] for c in chunk],
            "topics": [c[3] for c in chunk],
            "practice": "Mini task: " + PRACTICE.get(chunk[0][2], "build a small demo"),
        })
    return roadmap
