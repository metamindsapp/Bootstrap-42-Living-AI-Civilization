REQUIRED = ["[RESPONSE CONTRACT]", "TODO:", "Because:"]
def validate_prompt(prompt: str):
    missing = [k for k in REQUIRED if k not in (prompt or "")]
    return (len(missing)==0, missing)
def blocking_reply(missing):
    m = ", ".join(missing) if missing else "contract elements"
    return ("FALLBACK: Prompt missing required elements ("+m+").\n"
            "TODO: Rebuild prompt with the full RESPONSE CONTRACT and retry once.")
