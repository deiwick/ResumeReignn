from flask import Flask, request, jsonify
from fuzzywuzzy import fuzz
from sentence_transformers import SentenceTransformer, util

app = Flask(__name__)
model = SentenceTransformer('all-MiniLM-L6-v2')  # Load once

# Hard match: keyword-based
def hard_match(resume, jd_keywords):
    score = 0
    for keyword in jd_keywords:
        if fuzz.partial_ratio(keyword.lower(), resume.lower()) > 80:
            score += 1
    return score / len(jd_keywords) * 100

# Soft match: semantic similarity
def semantic_match(resume, jd):
    emb_resume = model.encode(resume, convert_to_tensor=True)
    emb_jd = model.encode(jd, convert_to_tensor=True)
    similarity = util.pytorch_cos_sim(emb_resume, emb_jd)
    return float(similarity[0][0]) * 100

# Verdict logic
def get_final_score(hard, soft):
    final = 0.6 * hard + 0.4 * soft
    if final >= 80:
        verdict = "High"
    elif final >= 60:
        verdict = "Medium"
    else:
        verdict = "Low"
    return round(final, 2), verdict

# Missing elements
def find_missing(resume, jd_keywords):
    missing = [kw for kw in jd_keywords if kw.lower() not in resume.lower()]
    suggestions = "Consider adding: " + ", ".join(missing) if missing else "Resume covers all key areas."
    return missing, suggestions

@app.route('/match', methods=['POST'])
def match_resume():
    data = request.get_json()
    resume = data['resume']
    jd = data['job_description']
    jd_keywords = data.get('jd_keywords', [])  # Optional list of must-have skills

    hard_score = hard_match(resume, jd_keywords) if jd_keywords else 0
    soft_score = semantic_match(resume, jd)
    final_score, verdict = get_final_score(hard_score, soft_score)
    missing, suggestions = find_missing(resume, jd_keywords) if jd_keywords else ([], "No keywords provided.")

    return jsonify({
        "match_score": final_score,
        "verdict": verdict,
        "missing_elements": missing,
        "suggestions": suggestions
    })

if __name__ == '__main__':
    app.run(debug=True)
