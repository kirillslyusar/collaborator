"""Scoring of explicitly normalized, evidence-reviewed local inputs."""
from scoring import CONFIG, functional, weighted, goal_score

def calculate(side, mode):
    weights = CONFIG["weights"][mode]
    fits = {}
    for name in weights:
        if name == "functional":
            value = functional(side.get("scenarios", []))
            fits[name] = (value, float(value is not None))
            continue
        fields = CONFIG[name]
        keys = {"intent": ("format","goals","interests","geography","audience"),
                "semantic": ("theme","aesthetic"),
                "context": ("organization","geography","audience")}[name]
        values = dict(side.get(name, {}))
        if name == "intent" and side.get("goals") and side.get("eligible_formats"):
            values["goals"] = sum(max(goal_score(g,f) for f in side["eligible_formats"])
                                  for g in set(side["goals"])) / len(set(side["goals"]))
        fits[name] = weighted([fields[k] for k in keys], [values.get(k) for k in keys])
    applicable = sum(weights[k] for k,(s,c) in fits.items() if c is not None)
    known = sum(weights[k]*c for k,(s,c) in fits.items() if s is not None)
    total = sum(weights[k]*c*s for k,(s,c) in fits.items() if s is not None)
    return {"score": total/known if known else None,
            "coverage": known/applicable if applicable else None,
            "fits": {k:{"score":s,"coverage":c} for k,(s,c) in fits.items()}}
