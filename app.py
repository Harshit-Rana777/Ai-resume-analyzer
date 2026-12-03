"""Module 7: Streamlit dashboard.  Run with:  streamlit run app.py"""
from datetime import date

import plotly.express as px
import streamlit as st

from job_matcher import load_roles, score_roles
try:
    from report_generator import build_pdf_report
except ImportError:
    build_pdf_report = None
from resume_parser import ResumeError, extract_text
from roadmap_generator import generate_roadmap
from skill_extractor import extract_skills, flatten

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
st.title("📄 AI Resume Analyzer & Job Recommendation")
st.caption("Educational tool: it gives guidance on skill match, not hiring decisions.")

roles = load_roles()

with st.sidebar:
    st.header("1. Upload")
    uploaded = st.file_uploader("Resume (PDF or DOCX, max 5 MB)", type=["pdf", "docx"])
    st.header("2. Target role")
    target = st.selectbox("Choose a role", roles["role"].tolist())
    st.info(
        "Your resume is processed in memory only and is not saved. "
        "Personal details (name, gender, age, photo, etc.) are never scored."
    )

if not uploaded:
    st.write("👈 Upload your resume in the sidebar to begin.")
    st.stop()

st.write(f"**Uploaded file:** {uploaded.name}")

try:
    raw_text = extract_text(uploaded.name, uploaded.getvalue())
except ResumeError as e:
    st.error(str(e))
    st.stop()

skills_by_cat = extract_skills(raw_text)
found = flatten(skills_by_cat)
results = score_roles(found, roles)
selected = results[results["role"] == target].iloc[0]

# ---- Overview metrics ----
c1, c2, c3 = st.columns(3)
c1.metric(f"Match score: {target}", f"{selected['score']:.0f}%")
c2.metric("Skills detected", len(found))
c3.metric("Skills required for role", len(selected["matched"]) + len(selected["missing"]))

# ---- Extracted skills ----
st.subheader("Skills found in your resume")
if skills_by_cat:
    cols = st.columns(min(3, len(skills_by_cat)))
    for i, (cat, skills) in enumerate(skills_by_cat.items()):
        with cols[i % len(cols)]:
            st.markdown(f"**{cat}**")
            st.write(", ".join(skills))
else:
    st.warning("No known skills were detected. Check that the text was extracted correctly.")

# ---- Chart + recommendations ----
left, right = st.columns([3, 2])
with left:
    st.subheader("Match score by role")
    fig = px.bar(results.sort_values("score"), x="score", y="role", orientation="h",
                 range_x=[0, 100], labels={"score": "Match score (%)", "role": ""})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Top 3 recommended roles")
    for i, r in results.head(3).iterrows():
        st.markdown(f"**{i + 1}. {r['role']}** — {r['score']:.0f}%")

# ---- Skill gap + roadmap ----
st.subheader(f"Skill gap for {target}")
g1, g2 = st.columns(2)
with g1:
    st.markdown("✅ **Already in your resume**")
    st.write(", ".join(selected["matched"]) or "None yet")
with g2:
    st.markdown("⚠️ **Missing or not mentioned**")
    st.write(", ".join(selected["missing"]) or "Nothing missing 🎉")
st.caption("A missing keyword does not always mean missing ability. You may have the skill "
           "but not have written it down.")

roadmap = generate_roadmap(selected["missing"])
st.subheader("Suggested learning roadmap")
if roadmap:
    for step in roadmap:
        st.markdown(f"**Week {step['week']}:** {' + '.join(step['topics'])}  \n"
                    f"_{step['practice']}_")
else:
    st.success("You cover every listed skill for this role. Consider deeper projects.")

# ---- Downloadable report ----
lines = [f"# Resume Analysis Report ({date.today()})", "",
         f"Target role: {target}", f"Match score: {selected['score']:.0f}%", "",
         "## Skills found"]
lines += [f"- {c}: {', '.join(s)}" for c, s in skills_by_cat.items()]
lines += ["", "## Missing skills"] + [f"- {s}" for s in selected["missing"]]
lines += ["", "## Recommended roles"]
lines += [f"{i + 1}. {r['role']} - {r['score']:.0f}%" for i, r in results.head(3).iterrows()]
lines += ["", "## Roadmap"]
lines += [f"- Week {s['week']}: {' + '.join(s['topics'])} ({s['practice']})" for s in roadmap]
lines += ["", "_Match scores are estimates for guidance, not recruiter decisions._"]
d1, d2 = st.columns(2)
with d1:
    st.download_button("⬇️ Download report (PDF)",
                       build_pdf_report(target, selected, skills_by_cat, results, roadmap),
                       file_name="resume_analysis.pdf", mime="application/pdf")
with d2:
    st.download_button("⬇️ Download report (Markdown)", "\n".join(lines),
                       file_name="resume_analysis.md", mime="text/markdown")
