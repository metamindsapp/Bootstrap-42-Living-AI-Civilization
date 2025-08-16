import re, json, time, os
_PATTERNS = [
    re.compile(r'^\s*TODO:\s*(.+)$', re.I|re.M),
    re.compile(r'^\s*-\s*\[\s*\]\s*TODO:\s*(.+)$', re.I|re.M),
    re.compile(r'^\s*\*\s*TODO:\s*(.+)$', re.I|re.M),
]
def extract_todos(text: str):
    items = []
    for p in _PATTERNS: items += p.findall(text or "")
    if not items:
        items = ["Expand per RESPONSE CONTRACT and propose the next safe, reversible step."]
    return [i.strip() for i in items if i.strip()]
def append_todos_jsonl(path, agent_id, todos):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    now = int(time.time())
    with open(path, "a") as f:
        for t in todos:
            f.write(json.dumps({"agent_id": agent_id, "todo": t, "ts": now}) + "\n")
def episodic_snapshot(agent_id, response_text):
    snap = (response_text or "").strip().replace("\n"," ")
    if len(snap) > 140: snap = snap[:140]
    return {"agent_id": agent_id, "type": "episodic", "content": snap,
            "tags": ["turn","auto-episodic"], "ts": int(time.time())}
