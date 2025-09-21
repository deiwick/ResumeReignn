def find_missing(resume, jd_keywords):
    missing = [kw for kw in jd_keywords if kw.lower() not in resume.lower()]
    suggestions = "Consider adding: " + ", ".join(missing)
    return missing, suggestions
