import streamlit as st
import requests
import io
import fitz  # PyMuPDF for PDF parsing

st.set_page_config(page_title="Resume Analyzer", layout="centered")
st.title("📄 Resume Analyzer")

# 📄 Upload resume
resume_file = st.file_uploader("Upload your resume (.pdf or .txt)", type=["pdf", "txt"])
resume_text = ""

if resume_file:
    if resume_file.type == "application/pdf":
        doc = fitz.open(stream=resume_file.read(), filetype="pdf")
        resume_text = "\n".join([page.get_text() for page in doc])
    else:
        resume_text = resume_file.read().decode("utf-8")

# 📝 Job description input
jd = st.text_area("Paste the job description", height=150)

# 🔍 JD keywords
jd_keywords_input = st.text_input("Enter JD keywords (comma-separated)")
jd_keywords = [kw.strip() for kw in jd_keywords_input.split(",") if kw.strip()]

# ▶️ Analyze button
if st.button("Analyze Resume"):
    if not resume_text or not jd:
        st.warning("Please provide both resume and job description.")
    else:
        with st.spinner("Analyzing..."):
            payload = {
                "resume": resume_text,
                "job_description": jd,
                "jd_keywords": jd_keywords
            }
            try:
                response = requests.post("https://resume-checker.onrender.com/match", json=payload)

                result = response.json()

                if response.status_code == 200:
                    st.success("✅ Analysis Complete")

                    # 📊 Score visualization
                    st.metric("Final Score", f"{result['score']}%")
                    st.progress(int(result['score']))

                    # 🧠 Match details
                    st.write("**Match Type:**", result["match_type"])
                    st.write("**Similarity Score:**", f"{result['similarity_score']}%")
                    st.write("**LLM Reasoning:**")
                    st.markdown(f"> {result['llm_reasoning']}")

                    # 🧩 Matched vs Missing keywords (mocked for now)
                    matched_keywords = [kw for kw in jd_keywords if kw.lower() in resume_text.lower()]
                    missing_keywords = [kw for kw in jd_keywords if kw.lower() not in resume_text.lower()]

                    st.success(f"✅ Matched Keywords: {', '.join(matched_keywords) if matched_keywords else 'None'}")
                    st.error(f"❌ Missing Keywords: {', '.join(missing_keywords) if missing_keywords else 'None'}")

                    # 📥 Download feedback
                    feedback = f"""
Resume Analysis Report
----------------------
Final Score: {result['score']}%
Match Type: {result['match_type']}
Similarity Score: {result['similarity_score']}%

Matched Keywords: {', '.join(matched_keywords)}
Missing Keywords: {', '.join(missing_keywords)}

LLM Reasoning:
{result['llm_reasoning']}
"""
                    st.download_button("📥 Download Feedback Report", feedback, file_name="resume_feedback.txt")

                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
            except Exception as e:
                st.error(f"❌ Request failed: {str(e)}")
