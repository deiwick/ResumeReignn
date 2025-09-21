def get_final_score(hard, soft):
    final = 0.6 * hard + 0.4 * soft
    if final >= 80:
        verdict = "High"
    elif final >= 60:
        verdict = "Medium"
    else:
        verdict = "Low"
    return final, verdict
