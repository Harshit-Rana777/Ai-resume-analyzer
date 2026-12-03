https://ai-resume-analyzer-42hqsugmdsqrptwznejqfy.streamlit.app/
<img width="1470" height="956" alt="Screenshot 2026-12-03 at 5 09 47 PM" src="https://github.com/user-attachments/assets/74c797e5-6daa-41b5-aa99-618159d97bfc" />

# AI Resume Analyzer and Job Recommendation System

An NLP-based Streamlit app that helps students see how well their resume matches job roles.
It extracts text from PDF/DOCX resumes, detects technical skills, scores the match against
8 job roles, lists missing skills, and generates a week-by-week learning roadmap.

> **Guidance only.** Match scores are estimates, not recruiter decisions. A missing keyword
> does not always mean missing ability.

## Features
- Upload PDF or DOCX (type and 5 MB size validation); resumes are processed **in memory and never stored**
- Text cleaning that preserves `C++`, `C#`, `.NET`, `CI/CD`, `scikit-learn`
- Skill extraction from a controlled dictionary (50+ skills, 8 categories, aliases)
- Match score for 8 roles using TF-IDF + cosine similarity + skill coverage
- Top-3 role recommendations, skill-gap report, rule-based roadmap
- Plotly chart and downloadable PDF and Markdown reports

## Architecture / workflow

```mermaid
flowchart TD
    A[Upload PDF or DOCX] --> B[Validate type and size]
    B --> C[Extract text<br/>pypdf / python-docx]
    C --> D[Clean and normalise text]
    D --> E[Skill extraction<br/>skill_dictionary.csv]
    E --> F[Load job roles<br/>job_roles.csv]
    F --> G[Score each role<br/>coverage + TF-IDF cosine]
    G --> H[Rank and recommend top 3]
    G --> I[Skill-gap analysis<br/>for target role]
    I --> J[Rule-based learning roadmap]
    H --> K[Streamlit dashboard + report]
    J --> K
```

## Setup
```bash
git clone <your-repo-url> && cd ai_resume_analyzer
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Run tests: `pip install pytest && python -m pytest tests`

## Usage
1. Upload your resume in the sidebar.
2. Choose a target role.
3. Review detected skills, the role-score chart, the top 3 roles, missing skills and roadmap.
4. Download the report.

## How the score works
For each role:

```
coverage   = matched required skills / total required skills
similarity = cosine( TF-IDF(resume skills), TF-IDF(role skills) )
score      = 0.6 * coverage + 0.4 * similarity
```
Skills are single tokens; TF-IDF gives rarer skills (e.g. `mlflow`) more weight than common
ones (e.g. `python`). Only detected **skills** are scored, so names, gender, age, photos,
religion, nationality, marital status or disability can never affect the result
(verified by `test_protected_info_is_ignored`).

## Project structure
```
app.py               Streamlit dashboard
resume_parser.py     Upload validation + PDF/DOCX text extraction
text_cleaner.py      Cleaning and normalisation
skill_extractor.py   Dictionary-based skill detection
job_matcher.py       TF-IDF / cosine scoring and skill gaps
roadmap_generator.py Rule-based learning plan
data/                job_roles.csv, skill_dictionary.csv
tests/               test_pipeline.py, test_cases.csv (evaluation sheet)
sample_resumes/      Put anonymised test resumes here
```

## Extending it
- **Add a role:** append a row to `data/job_roles.csv` (skills separated by `;`, names must exist in the skill dictionary; a test checks this).
- **Add a skill:** append a row to `data/skill_dictionary.csv` (aliases separated by `|`).
- **Advanced:** swap TF-IDF for Sentence Transformers, add spaCy phrase extraction, add a FastAPI backend or LLM feedback.

## Deployment (Streamlit Community Cloud)
1. Push to GitHub (do not commit `.env` or real resumes).
2. Go to share.streamlit.io, choose the repo, set main file to `app.py`, deploy.

## Limitations
- Keyword matching misses skills phrased in unlisted ways and cannot judge skill depth.
- Scanned/image-only PDFs are not supported (no OCR).
- Role requirements are manually defined and small; scores are relative, not absolute.

## Responsible AI
Guidance not hiring decisions; no protected attributes scored; scores explained; resumes
processed in memory only; no claim that missing keywords mean missing ability.
