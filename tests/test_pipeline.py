"""Run with:  python -m pytest tests   (or)   python tests/test_pipeline.py"""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from docx import Document

from job_matcher import load_roles, score_roles
from resume_parser import ResumeError, extract_text, validate_file
from roadmap_generator import generate_roadmap
from skill_extractor import extract_skills, flatten, load_skill_dictionary
from report_generator import build_pdf_report
from text_cleaner import clean_text

RESUMES = {
    "Data Analyst": "Data analyst. Skills: Python, SQL, Microsoft Excel, Pandas, Power BI, "
                    "statistical analysis, dashboards. Built sales reports for a retail project.",
    "Machine Learning Engineer": "ML engineer. Python, Machine Learning, scikit-learn, pandas, "
                    "FastAPI, Docker, MLflow. Model deployment on AWS.",
    "NLP Engineer": "Python, NLP, spaCy, NLTK, Hugging Face transformers, PyTorch. "
                    "Built a BERT text classifier.",
}


def test_cleaner_keeps_technical_symbols():
    out = clean_text("Skills: C++, C#, .NET & Node.js!!  CI/CD")
    for token in ("c++", "c#", ".net", "node.js", "ci/cd"):
        assert token in out


def test_java_does_not_match_javascript():
    assert "java" not in flatten(extract_skills("I know JavaScript well"))
    assert "java" in flatten(extract_skills("I know Java well"))


def test_cpp_and_csharp_detected():
    found = flatten(extract_skills("Experienced in C++ and C# development"))
    assert {"c++", "c#"} <= found


def test_skill_dictionary_size_and_role_skills_exist():
    d = load_skill_dictionary()
    assert len(d) >= 30
    known = set(d["skill"])
    for _, role in load_roles().iterrows():
        assert set(role["skills"]) <= known, role["role"]


@pytest.mark.parametrize("expected,text", RESUMES.items())
def test_top_role(expected, text):
    results = score_roles(flatten(extract_skills(text)), load_roles())
    assert results.iloc[0]["role"] == expected


def test_score_increases_when_skill_added():
    roles = load_roles()
    base = {"python", "pandas"}
    s1 = score_roles(base, roles).set_index("role").loc["Data Analyst", "score"]
    s2 = score_roles(base | {"sql"}, roles).set_index("role").loc["Data Analyst", "score"]
    assert s2 > s1


def test_empty_resume_scores_zero():
    assert score_roles(set(), load_roles())["score"].max() == 0


def test_protected_info_is_ignored():
    a = flatten(extract_skills(RESUMES["Data Analyst"]))
    b = flatten(extract_skills(RESUMES["Data Analyst"] + " Female, 45 years old, married, Hindu."))
    assert a == b


def test_roadmap():
    plan = generate_roadmap(["docker", "fastapi", "mlflow"])
    assert plan and plan[0]["week"] == 1
    assert generate_roadmap([]) == []


def test_docx_extraction():
    doc = Document()
    doc.add_paragraph(RESUMES["Data Analyst"])
    buf = io.BytesIO()
    doc.save(buf)
    assert "Power BI" in extract_text("cv.docx", buf.getvalue())


def test_validation():
    with pytest.raises(ResumeError):
        validate_file("cv.txt", 100)
    with pytest.raises(ResumeError):
        validate_file("cv.pdf", 50 * 1024 * 1024)
    with pytest.raises(ResumeError):
        validate_file("cv.pdf", 0)


def test_pdf_report_is_valid_pdf():
    roles = load_roles()
    skills = extract_skills(RESUMES["Machine Learning Engineer"])
    results = score_roles(flatten(skills), roles)
    sel = results[results["role"] == "Machine Learning Engineer"].iloc[0]
    pdf = build_pdf_report("Machine Learning Engineer", sel, skills, results, generate_roadmap(sel["missing"]))
    assert pdf.startswith(b"%PDF") and len(pdf) > 1500


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
