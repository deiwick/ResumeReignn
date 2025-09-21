# 🌱 Load environment variables
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
print (DATABASE_URL)

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        print("✅ Connected to PostgreSQL successfully.")
except Exception as e:
    print("❌ Connection failed:", e)


# 🔧 Core imports
from hard_match_logic import hard_match
from soft_match_logic import semantic_match, llm_reasoning
from flask import Flask, request, jsonify
from db import SessionLocal
from models import ResumeScore
import logging

# 🚀 Flask app setup
app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# 🧪 Health check route
@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({"status": "alive", "message": "Resume matcher is running"}), 200

# 🧠 Resume matching route
@app.route('/match', methods=['POST'])
def match_resume():
    session = SessionLocal()
    data = request.get_json()

    resume = data.get('resume', '').strip()
    jd = data.get('job_description', '').strip()
    jd_keywords = data.get('jd_keywords', [])

    if not resume or not jd:
        return jsonify({'error': 'Missing resume or job description'}), 400

    try:
        # 🧮 Compute scores
        hard_score = hard_match(resume, jd_keywords) if jd_keywords else None
        soft_score = semantic_match(resume, jd)
        reasoning = llm_reasoning(resume, jd)

        # 🧠 Decide final score and match type
        if hard_score is not None:
            final_score = (soft_score + hard_score) / 2
            match_type = "hybrid"
        else:
            final_score = soft_score
            match_type = "semantic"

        # 💾 Save to database
        entry = ResumeScore(
            resume_text=resume,
            job_description=jd,
            jd_keywords=",".join(jd_keywords),
            score=int(final_score * 100),
            match_type=match_type
        )
        session.add(entry)
        session.commit()
        session.refresh(entry)

        # 📋 Log decision
        logging.info(f"Match type: {match_type}, Score: {final_score:.2f}, Reasoning: {reasoning}")

        # 📤 Return response
        return jsonify({
            "score": round(final_score * 100, 2),
            "match_type": match_type,
            "similarity_score": round(soft_score * 100, 2),
            "llm_reasoning": reasoning,
            "entry_id": entry.id,
            "status": "success"
        })

    except Exception as e:
        logging.error(f"Error during matching: {str(e)}")
        session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    finally:
        session.close()

# 🏁 Run the app
if __name__ == '__main__':
    app.run(debug=os.getenv("FLASK_DEBUG", "True") == "True")
