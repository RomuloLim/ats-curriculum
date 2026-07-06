from app.services.ats.rules import CheckResult

SEVERITY_CREDIT = {"pass": 1.0, "warning": 0.5, "fail": 0.0}


def score_checks(results: list[CheckResult]) -> dict:
    total_weight = sum(r.weight for r in results)
    earned = sum(r.weight * SEVERITY_CREDIT[r.severity] for r in results)
    score = round(100 * earned / total_weight) if total_weight else 0

    if score >= 85:
        verdict = "excellent"
    elif score >= 65:
        verdict = "good"
    elif score >= 40:
        verdict = "needs_work"
    else:
        verdict = "poor"

    return {
        "score": score,
        "verdict": verdict,
        "checks": [
            {
                "id": r.id,
                "name": r.name,
                "severity": r.severity,
                "message": r.message,
            }
            for r in results
        ],
    }
