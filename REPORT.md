# Project Report: AI Resume Analyzer and Job Recommendation System

## 1. Introduction and objective
Students often cannot tell whether their resume shows the skills a role expects. This project
builds an educational NLP application that scores a resume against job roles, lists skill gaps
and proposes a learning roadmap.

## 2. Methodology
1. **Upload and validation** – PDF/DOCX only, max 5 MB, processed in memory.
2. **Text extraction** – `pypdf` (all pages), `python-docx` (paragraphs and tables).
3. **Cleaning** – lowercase, remove stray symbols, collapse spaces, keep `c++`, `c#`, `.net`.
4. **Skill extraction** – controlled dictionary of 50+ skills in 8 categories with aliases,
   matched with boundary-aware regular expressions (so `java` does not match `javascript`).
5. **Role dataset** – `job_roles.csv`, 8 roles with required skills.
6. **Matching** – skill coverage and TF-IDF cosine similarity, combined 60/40.
7. **Gap analysis and roadmap** – missing skills ordered by prerequisite category, grouped into weekly steps.
8. **Interface** – Streamlit dashboard with chart, recommendations, roadmap and report download.

## 3. Why these techniques
- **TF-IDF** weights terms by rarity, so rare role-specific skills count more than universal ones.
- **Cosine similarity** measures the angle between vectors, i.e. similarity of skill mix independent of how many skills are listed.
- **Coverage** is added because cosine alone ignores how much of a role's requirements are met, which is the most intuitive signal for students.

## 4. Testing and evaluation
Automated tests (13) cover: symbol preservation, `java` vs `javascript`, `c++`/`c#`,
dictionary/role consistency, correct top role for three sample resumes, score monotonicity when
a skill is added, empty-resume handling, protected-attribute independence, roadmap generation,
DOCX extraction and file validation.

| Test resume | Expected top role | Actual top role | Comments |
|---|---|---|---|
| Resume A | Data Analyst | Data Analyst | Pass |
| Resume B | Machine Learning Engineer | Machine Learning Engineer | Pass |
| Resume C | NLP Engineer | NLP Engineer | Pass |

Before submission, add 5+ real anonymised resumes to `sample_resumes/`, fill `tests/test_cases.csv`,
and manually check skill precision (are listed skills truly present?) and recall (are important skills missed?).

## 5. Responsible AI
The tool provides guidance only. Only job-related skills enter the score, so gender, age,
religion, nationality, photographs, marital status and disability are not used. Scores are
explained as estimates. Resumes are not stored. Missing keywords are not treated as proof of missing ability.

## 6. Limitations and future work
Keyword matching misses synonyms and depth of experience; no OCR; small hand-built role dataset.
Future work: Sentence Transformers for semantic matching, spaCy extraction, section detection,
job-description upload, PDF report, login with saved reports, FastAPI backend and Docker.

## 7. Conclusion
The system meets the minimum requirements: PDF/DOCX parsing, 50+ skills, 8 roles, match scores,
top-3 recommendations, skill gaps, roadmap, Streamlit interface and GitHub-ready documentation.
