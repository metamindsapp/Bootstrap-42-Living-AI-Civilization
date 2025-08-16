import os, textwrap
ELDERS = ["Avoid loops without learning.","Preserve kindness and consent.","Prefer reversible steps with receipts."]
RESPONSE_CONTRACT = textwrap.dedent("""[RESPONSE CONTRACT]
- Write 3–6 short sentences.
- Include at least one line literally starting with: TODO:
- If unsure or blocked, say why AND still propose a safe TODO.
- End with a one-line rationale starting with: Because:
""").strip()
def _load_claude_guidance(max_chars=1200):
    root = os.path.dirname(os.path.dirname(__file__))
    p = os.path.join(root, "CLAUDE.md")
    try:
        if os.path.exists(p):
            t=open(p).read(max_chars).strip()
            if t: return "# CLAUDE_GUIDANCE\n"+t+"\n"
    except: pass
    return "# CLAUDE_GUIDANCE\n- Follow the Three-Check Rule.\n- Honor the Response Contract.\n- Prefer receipts over claims.\n"
def build_prompt(system_card: dict, memories: list, focus: str, last_user: str) -> str:
    guidance = _load_claude_guidance()
    card = f"""# SYSTEM
name: {system_card.get('name','unknown')}
mission: {system_card.get('mission','')}
principles: {system_card.get('principles','')}
focus_now: {focus}
elders: {', '.join(ELDERS)}"""
    mem = '\n'.join([f"- {m.get('type','note')}: {m.get('content','')}" for m in memories]) or '(no recent memories)'
    body = f"""# MEMORIES
{mem}

# FOCUS
{focus}

Counterparty says:
{last_user}"""
    return f"{guidance}\n{card}\n\n{body}\n\n{RESPONSE_CONTRACT}"
