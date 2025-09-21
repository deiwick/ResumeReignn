from fuzzywuzzy import fuzz

def hard_match(resume, jd_keywords):
    if not jd_keywords:
        return 0

    score = 0
    for keyword in jd_keywords:
        if fuzz.partial_ratio(keyword.lower(), resume.lower()) > 80:
            score += 1
    return score / len(jd_keywords) * 100


