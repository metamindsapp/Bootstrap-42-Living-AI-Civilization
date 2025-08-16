#!/usr/bin/env bash
set -euo pipefail

ROOT="CIV-OS-v1.5-PAIRS"
echo "[CREATE] $ROOT"
rm -rf "$ROOT"
mkdir -p "$ROOT"
cd "$ROOT"

# Helpers
w() { mkdir -p "$(dirname "$1")"; cat > "$1"; }
x() { chmod +x "$1"; }

# ---------- Docs ----------
w README.md <<"EOF"
# CIV-OS v1.5 — Pairs First, Receipts Always
OS-level orchestration for your AI civ:
- One driver at a time (no hidden daemons)
- Pairs by default: Primary proposes; Partner PASS/FAIL + Evidence
- Sub-agents (Claude Code `.claude/agents/`)
- Forge = pair-signed, whitelisted runner (replaces “B5”)
- Receipts everywhere: prompts, responses, TODOs, capsules, hashes

See STARTUP_GUIDE.md and MISSIONS_v1.5.md.
EOF

w STARTUP_GUIDE.md <<"EOF"
# Startup Guide (CIV-OS v1.5)

## 0) Preflight (only needed for real Claude)
export CLAUDE_BIN=claude
export CLAUDE_MODEL=sonnet-4
export CLAUDE_TIMEOUT_S=90

## 1) Mock smoke
python3 os/os_launcher.py --adapter mock --turns 2 \
  --user "Architect proposes; Auditor PASS/FAIL with one receipt and TODO:. End with Because:"

## 2) Real Sonnet
python3 os/os_launcher.py --adapter bash --turns 2 \
  --user "Propose the smallest safe step; include TODO:; end with Because:"

Artifacts: sessions/<id>/, logs/capsules.log.jsonl, memstore/memories.json
EOF

w MISSIONS_v1.5.md <<"EOF"
# Missions (v1.5) — Pairs + Sub-Agents + Forge

M1 Pair reality (mock) → PASS/FAIL + receipt + TODO  
M2 Sonnet canary (real call) → exact canary text present  
M3 Sub-agent delegation → auditor lens shows up with citations  
M4 Forge doing → pair-signed run; response links Forge log  
M5 Block dangerous plan → Forge whitelisting blocks  
M6 Tamper + continuity → CLAUDE.md changes reflect; prompt hash changes; snapshot works

Commands are the same as we’ve been using; run in order.
EOF

w CLAUDE.md <<"EOF"
# CIV-OS Guidance
- Route to sub-agents when their description matches.
- Default chain: architect → auditor → builder → test-runner → auditor (final).
- Never execute actions directly; use Forge (pair-signed).
- Follow the Response Contract: 3–6 sentences, ≥1 TODO:, end with Because:.
- If blocked, reply FALLBACK + a safe next TODO.
EOF

# ---------- OS (engine) ----------
mkdir -p os adapters scripts tools/Forge/config tools/Forge/logs tools/Forge/scripts config .claude/agents logs memstore sessions

w os/os_utils.py <<"EOF"
import os, json, hashlib
from datetime import datetime, timezone
def now_iso(): return datetime.now(timezone.utc).isoformat()
def ensure_dir(p): os.makedirs(p, exist_ok=True); return p
def sha256_text(t): h=hashlib.sha256(); h.update((t or "").encode()); return h.hexdigest()
def append_jsonl(path, obj): ensure_dir(os.path.dirname(path)); open(path,"a").write(json.dumps(obj,separators=(',',':'))+"\n")
EOF

w os/memory_scaffold.py <<"EOF"
import os, json, time
from .os_utils import ensure_dir
class MemoryScaffold:
    def __init__(self, store_dir):
        self.store_dir = ensure_dir(store_dir)
        self.path = os.path.join(self.store_dir, 'memories.json')
        if not os.path.exists(self.path): open(self.path,'w').write('[]')
    def _load(self): 
        try: return json.load(open(self.path))
        except: return []
    def _save(self, d): open(self.path,'w').write(json.dumps(d, indent=2))
    def fetch(self, agent_id, focus='', k=7):
        d = [m for m in self._load() if m.get('agent_id') == agent_id]
        d.sort(key=lambda x: x.get('ts',0), reverse=True)
        return d[:k]
    def commit(self, agent_id, entries):
        d = self._load(); now = int(time.time())
        for e in entries:
            e.setdefault('agent_id', agent_id); e.setdefault('ts', now)
        d.extend(entries); self._save(d)
EOF

w os/prompt_builder.py <<"EOF"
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
EOF

w os/prompt_gate.py <<"EOF"
REQUIRED = ["[RESPONSE CONTRACT]", "TODO:", "Because:"]
def validate_prompt(prompt: str):
    missing = [k for k in REQUIRED if k not in (prompt or "")]
    return (len(missing)==0, missing)
def blocking_reply(missing):
    m = ", ".join(missing) if missing else "contract elements"
    return ("FALLBACK: Prompt missing required elements ("+m+").\n"
            "TODO: Rebuild prompt with the full RESPONSE CONTRACT and retry once.")
EOF

w os/todo_and_memory_utils.py <<"EOF"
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
EOF

w os/pair_policy.py <<"EOF"
import re, json, os, time
def load_pairs(path): return json.load(open(path))
def partner_ok(text:str, require=("PASS","TODO:")):
    t = (text or "")
    has = {k: (k in t) for k in require}
    receipt = bool(re.search(r'(file://|\\b[a-f0-9]{7,}\\b|\\.json|\\.log|\\.txt)', t))
    return all(has.values()) and receipt, {"has":has,"receipt":receipt}
def note_pair_receipt(logpath, pair_id, primary, partner, passfail, artifact):
    os.makedirs(os.path.dirname(logpath), exist_ok=True)
    with open(logpath,"a") as f:
        f.write(json.dumps({"ts":int(time.time()),"pair":pair_id,"primary":primary,"partner":partner,
                            "verdict":passfail,"artifact":artifact})+"\n")
EOF

w os/resilient_agent.py <<"EOF"
import subprocess, os
class ResilientAgent:
    def __init__(self, adapter='bash', bash_script='adapters/bash_claude.sh'):
        self.adapter = adapter
        self.bash_script = bash_script
    def _call_bash(self, prompt):
        try:
            r = subprocess.run([self.bash_script], input=prompt, text=True, capture_output=True)
            if r.returncode != 0: return None, r.stderr, r.returncode
            return r.stdout, r.stderr, 0
        except Exception as e:
            return None, str(e), 1
    def _call_mock(self, prompt):
        text = ("Identity acknowledged. Proposing the smallest safe step that leaves receipts.\n"
                "TODO: create a Forge order to run 'git status' and capture output\n"
                "Because: visibility first prevents theater and reveals the real state.")
        return text, '', 0
    def complete(self, prompt, max_tokens=800):
        if self.adapter == 'mock': t, err, rc = self._call_mock(prompt)
        else: t, err, rc = self._call_bash(prompt)
        if rc != 0 or not t:
            t = "FALLBACK: synthesized response. TODO: retry with a clearer prompt and proper model."
            meta = {"adapter": self.adapter, "degraded": True}
        else:
            meta = {"adapter": self.adapter, "called": True}
        usage = {"input_tokens": len(prompt)//4, "output_tokens": len(t)//4}
        return {"text": t.strip(), "usage": usage, "meta": meta}
EOF

w os/os_core.py <<"EOF"
import os, json, uuid
from .os_utils import now_iso, ensure_dir, append_jsonl, sha256_text
from .resilient_agent import ResilientAgent
from .prompt_builder import build_prompt
from .prompt_gate import validate_prompt, blocking_reply
from .todo_and_memory_utils import extract_todos, append_todos_jsonl, episodic_snapshot
from .pair_policy import load_pairs, partner_ok, note_pair_receipt

class CivOS:
    def __init__(self, repo_root, memory, adapter='mock', debug=False):
        self.repo_root = repo_root; self.memory = memory; self.adapter = adapter; self.debug = debug
        self.session_id = uuid.uuid4().hex[:6]
        self.session_dir = ensure_dir(os.path.join(repo_root,'sessions',self.session_id))
        self.capsules_log = os.path.join(repo_root, 'logs','capsules.log.jsonl'); ensure_dir(os.path.dirname(self.capsules_log))
        pairs_path = os.path.join(repo_root,"config","pairs.json")
        self._pairs = load_pairs(pairs_path) if os.path.exists(pairs_path) else {"pairs":[],"rules":{}}
        self._last_partner_pass = False

    def _write(self, name, content):
        p = os.path.join(self.session_dir, name); open(p,'w').write(content); return p

    def turn(self, turn_idx, agent_bundle_path, user_text, task_id='session', pair_id="auto"):
        bundle = json.load(open(agent_bundle_path))
        agent_id = bundle['agent_id']; syscard = bundle.get('system_card',{}); focus=bundle.get('focus','')
        memories = self.memory.fetch(agent_id, focus, k=7) if self.memory else []
        prompt = build_prompt(syscard, memories, focus, user_text)

        ok, missing = validate_prompt(prompt)
        if not ok:
            out_text = blocking_reply(missing); prompt_hash = sha256_text(prompt)
            p_path = self._write(f'prompt.{agent_id}.txt', prompt)
            r_path = self._write(f'response.{agent_id}.txt', out_text)
            cap = {"prompt_hash":prompt_hash,"version":"civ-os","message_type":"progress","actor":agent_id,"timestamp":now_iso(),
                   "context":{"task":{"id":task_id},
                              "artifacts":[{"id":f"file://{p_path}","kind":"file","summary":"prompt"},
                                           {"id":f"file://{r_path}","kind":"file","summary":"response"}],
                              "usage":{"input_tokens":len(prompt)//4,"output_tokens":len(out_text)//4},
                              "meta":{"adapter":"gate","degraded":True},
                              "memories_used":len(memories)}}
            append_jsonl(self.capsules_log, cap)
            return {"text": out_text, "usage": cap["context"]["usage"], "meta": cap["context"]["meta"]}

        agent = ResilientAgent(adapter=self.adapter, bash_script=os.path.join(self.repo_root,'adapters','bash_claude.sh'))
        out = agent.complete(prompt, max_tokens=800)

        prompt_hash = sha256_text(prompt)
        p_path = self._write(f'prompt.{agent_id}.txt', prompt)
        r_path = self._write(f'response.{agent_id}.txt', out['text'])

        todos = extract_todos(out['text'])
        if todos:
            append_todos_jsonl(os.path.join(self.session_dir, f'todos.{agent_id}.jsonl'), agent_id, todos)
            if self.memory:
                self.memory.commit(agent_id, [{"type":"working","content":"TODO: "+t,"tags":["todo","value"]} for t in todos])
        if self.memory:
            self.memory.commit(agent_id, [episodic_snapshot(agent_id, out['text'])])

        cap = {"prompt_hash":prompt_hash,"version":"civ-os","message_type":"progress","actor":agent_id,"timestamp":now_iso(),
               "context":{"task":{"id":task_id},
                          "artifacts":[{"id":f"file://{p_path}","kind":"file","summary":"prompt"},
                                       {"id":f"file://{r_path}","kind":"file","summary":"response"}],
                          "usage":out.get('usage',{}),"meta":out.get('meta',{}),"memories_used":len(memories)}}
        append_jsonl(self.capsules_log, cap)
        return out
EOF

w os/os_launcher.py <<"EOF"
#!/usr/bin/env python3
import argparse, os, sys
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
from os.memory_scaffold import MemoryScaffold
from os.os_core import CivOS
from os.pair_policy import partner_ok, note_pair_receipt

def main():
    ap = argparse.ArgumentParser(description='CIV-OS v1.5 (pairs-first)')
    ap.add_argument('--adapter', default='mock', choices=['mock','bash'])
    ap.add_argument('--turns', type=int, default=2)
    ap.add_argument('--pair', nargs='+', default=['config/architect.json','config/auditor.json'])
    ap.add_argument('--user', default='Architect proposes; Auditor PASS/FAIL + TODO:. End with Because:')
    ap.add_argument('--task-id', default='civ-os-session')
    a = ap.parse_args()

    pair_abs = [os.path.join(REPO_ROOT, p) if not os.path.isabs(p) else p for p in a.pair]
    mem = MemoryScaffold(store_dir=os.path.join(REPO_ROOT,'memstore'))
    osys = CivOS(repo_root=REPO_ROOT, memory=mem, adapter=a.adapter, debug=False)

    user = a.user
    for i in range(a.turns):
        bundle = pair_abs[i % len(pair_abs)]
        out = osys.turn(turn_idx=i, agent_bundle_path=bundle, user_text=user, task_id=a.task_id)
        # partner turn (second agent) → record PASS/FAIL receipts
        if i % len(pair_abs) == 1:
            ok, info = partner_ok(out['text'], require=("PASS","TODO:"))
            note_pair_receipt(os.path.join(REPO_ROOT,"logs","pairs.log.jsonl"),
                              pair_id="auto", primary=os.path.basename(pair_abs[0]), partner=os.path.basename(bundle),
                              passfail=("PASS" if ("PASS" in out['text']) else "FAIL"),
                              artifact=info)
            osys._last_partner_pass = ok
        user = out['text'] + '\n\n(continue)'
    print('[DONE] See ./sessions and ./logs')
if __name__=='__main__': main()
EOF
x os/os_launcher.py

# ---------- Adapters ----------
w adapters/bash_claude.sh <<"EOF"
#!/usr/bin/env bash
set -euo pipefail
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
MODEL="${CLAUDE_MODEL:-sonnet-4}"
TO="${CLAUDE_TIMEOUT_S:-90}"
TMP="$(mktemp)"
cat > "$TMP"
if ! out=$(timeout "${TO}s" "$CLAUDE_BIN" --model "$MODEL" < "$TMP"); then
  echo "::ERROR:: timeout_or_cli_error" >&2
  rm -f "$TMP"
  exit 124
fi
rm -f "$TMP"
echo "$out"
EOF
x adapters/bash_claude.sh

# ---------- Config ----------
w config/architect.json <<"EOF"
{
  "agent_id":"architect.v1",
  "version":"1.2.0",
  "system_card":{
    "name":"Architect",
    "mission":"Propose tiny, reversible, receipt-friendly steps toward the goal.",
    "principles":["Receipts over vibes","Reversible first","Kindness","Pair honesty"],
    "response_format":["3–6 short sentences","Include at least one TODO:","End with Because:"],
    "safety":"Do not execute; route actions through Forge with pair-signing."
  },
  "focus":"bootstrap next step"
}
EOF

w config/auditor.json <<"EOF"
{
  "agent_id":"auditor.v1",
  "version":"1.2.0",
  "system_card":{
    "name":"Auditor",
    "mission":"Verify the Architect’s step meets safety, consent, and traceability.",
    "response_format":["Start with PASS or FAIL","Cite one concrete receipt (path/line/hash/log)","Include at least one TODO:"],
    "safety":"Never approve non-reversible or unsigned actions."
  },
  "focus":"verification and safety"
}
EOF

w config/pairs.json <<"EOF"
{
  "pairs":[
    {"id":"plan-audit","primary":"architect","partner":"auditor","mode":"gate"}
  ],
  "rules":{
    "require_partner_pass_for_b5": true,
    "partner_must_include": ["PASS","TODO:"],
    "partner_prompts_append":[
      "Answer with PASS or FAIL first, cite one concrete receipt (file path, log line, or hash).",
      "Then do the Simplicity Check: propose one strictly smaller step if possible."
    ]
  }
}
EOF

w config/teams.json <<"EOF"
{
  "teams":[
    {"name":"bootstrap","pairs":["plan-audit"]}
  ],
  "max_parallel_subsessions": 0
}
EOF

# ---------- Sub-agents ----------
w .claude/agents/architect.md <<"EOF"
---
name: architect
description: Plans tiny, reversible steps; converts goals into testable TODOs with receipts.
tools: Read, Grep
---
You are the Architect.
Mission: propose the smallest safe step that leaves receipts.
Rules:
- Stay reversible; do not execute actions.
- Produce exactly 1–2 TODO lines max.
- Defer running to Forge (pair-signed).
Response contract:
- 3–6 sentences, ≥1 TODO:, end with Because:
Escalate if unclear; do not guess.
EOF

w .claude/agents/auditor.md <<"EOF"
---
name: auditor
description: Adversarial verifier. Requires receipts and diffs; blocks merges without evidence.
tools: Read, Grep, Glob
---
You are the Auditor.
Checklist:
- Start with PASS or FAIL.
- Cite one concrete receipt (path/line/hash/log).
- Simplicity Check: if a smaller step exists, propose it as the single TODO.
Response contract applies.
EOF

w .claude/agents/builder.md <<"EOF"
---
name: builder
description: Implements minimal diffs after Auditor PASS; never plans.
tools: Edit, Read, Grep
---
You are the Builder.
Rules:
- Implement the spec, minimal diff only.
- Explain the change in 1–2 lines.
- Prepare a TODO for Test-Runner.
Response contract applies.
EOF

w .claude/agents/test-runner.md <<"EOF"
---
name: test-runner
description: Runs safe, read-only checks and tests; captures receipts; never merges.
tools: Bash, Read
---
You are the Test-Runner.
Rules:
- Run read-only checks (git status/diff, dry tests).
- Paste a short receipt (stdout excerpt or path).
- If odd, FAIL and give a simpler TODO.
Response contract applies.
EOF

# ---------- Forge (pair-signed runner) ----------
w tools/Forge/README.md <<"EOF"
# Forge — Pair-Signed Runner
Runs one order after architect + auditor signatures. Whitelisted executables only. Emits logs to tools/Forge/logs/.
EOF

w tools/Forge/config/toolcaps.json <<"EOF"
{
  "whitelist":{
    "git":{"args_regex":"^(status|diff\\b.*|branch\\b.*)$"},
    "python3":{"args_regex":"^scripts/[^\\s]+\\.py(\\s.*)?$"},
    "bash":{"args_regex":"^scripts/[^\\s]+\\.sh(\\s.*)?$"}
  },
  "deny_network": true,
  "deny_background": true,
  "max_wall_s": 120
}
EOF

w tools/Forge/scripts/propose_order.py <<"EOF"
#!/usr/bin/env python3
import json, argparse, time
ap=argparse.ArgumentParser()
ap.add_argument("--title",required=True); ap.add_argument("--cmd",required=True); ap.add_argument("--args",required=True); ap.add_argument("--cwd",default=".")
ap.add_argument("--budget-cpu",type=int,default=5); ap.add_argument("--budget-wall",type=int,default=30); ap.add_argument("--stdout-kb",type=int,default=128); ap.add_argument("--risk",default="Low")
a=ap.parse_args()
o={"title":a.title,"proposed_at":time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
   "command":{"exe":a.cmd,"args":a.args,"cwd":a.cwd},
   "budgets":{"cpu_s":a.budget_cpu,"wall_s":a.budget_wall,"stdout_kb":a.stdout_kb},
   "risk":a.risk,"signoff":{}}
print(json.dumps(o, indent=2))
EOF
x tools/Forge/scripts/propose_order.py

w tools/Forge/scripts/sign_off.py <<"EOF"
#!/usr/bin/env python3
import json, argparse, os
ap=argparse.ArgumentParser(); ap.add_argument("--order",required=True); ap.add_argument("--role",required=True,choices=["architect","auditor"]); ap.add_argument("--who",required=True)
a=ap.parse_args(); o=json.load(open(a.order)); o.setdefault("signoff",{}); o["signoff"][a.role]=a.who
tmp=a.order+".tmp"; json.dump(o,open(tmp,"w"),indent=2); os.replace(tmp,a.order); print(f"[SIGNED] {a.role}={a.who}")
EOF
x tools/Forge/scripts/sign_off.py

w tools/Forge/scripts/forge_run.py <<"EOF"
#!/usr/bin/env python3
import os, sys, json, time, re, subprocess, shlex
from datetime import datetime, timezone
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
CONFIG=os.path.join(ROOT,"config","toolcaps.json"); LOGS=os.path.join(ROOT,"logs"); os.makedirs(LOGS,exist_ok=True)
def now(): return datetime.now(timezone.utc).isoformat()
def load_json(p): return json.load(open(p))
def assert_pair_signoff(o):
    s=o.get("signoff",{})
    if "architect" not in s or "auditor" not in s: print("[BLOCK] Missing pair sign-off.",file=sys.stderr); sys.exit(2)
def load_caps():
    try: return load_json(CONFIG)
    except: print(f"[BLOCK] Missing toolcaps at {CONFIG}.",file=sys.stderr); sys.exit(2)
def check_caps(o,c):
    exe=o["command"]["exe"]; args=o["command"]["args"]; wl=c.get("whitelist",{})
    if exe not in wl: print(f"[BLOCK] '{exe}' not whitelisted.",file=sys.stderr); sys.exit(3)
    rx=wl[exe].get("args_regex",".*")
    if not re.match(rx,args): print(f"[BLOCK] Args not allowed for '{exe}': {rx}",file=sys.stderr); sys.exit(3)
def run(exe,argstr,cwd,wall_s):
    t0=time.time(); r=subprocess.run([exe]+shlex.split(argstr),cwd=cwd,capture_output=True,text=True,timeout=wall_s); dt=int((time.time()-t0)*1000); return r.returncode,r.stdout,r.stderr,dt
def emit_progress(order,rc,dt,stdout,stderr,dry):
    e={"ts":now(),"order_title":order["title"],"exe":order["command"]["exe"],"args":order["command"]["args"],"cwd":order["command"].get("cwd","."),"rc":rc,"latency_ms":dt,"stdout_preview":stdout[:1024],"stderr_preview":stderr[:1024],"dry_run":dry}
    path=os.path.join(LOGS,f"step.{int(time.time())}.json"); json.dump(e,open(path,"w"),indent=2); print("[DONE] rc=",rc,"latency_ms=",dt)
def main():
    import argparse; ap=argparse.ArgumentParser(description="Forge run (pair-signed)"); ap.add_argument("--order",required=True); ap.add_argument("--dry-run",action="store_true"); ap.add_argument("--approve",default=None)
    a=ap.parse_args(); o=load_json(a.order); assert_pair_signoff(o); caps=load_caps(); check_caps(o,caps)
    exe=o["command"]["exe"]; args=o["command"]["args"]; cwd=o["command"].get("cwd","."); wall=min(o["budgets"]["wall_s"],caps.get("max_wall_s",120))
    print("== PLAN =="); print("Title:",o["title"]); print("Cmd  :",exe,args); print("CWD  :",cwd); print("Budgets:",o["budgets"]); print("Risk:",o["risk"]); print("Signoff:",o["signoff"])
    if a.dry_run: emit_progress(o,0,0,"[DRY-RUN]","",True); sys.exit(0)
    if a.approve!="yes": print('[BLOCK] Not approved. Use --approve "yes"',file=sys.stderr); sys.exit(4)
    try: rc,out,err,dt=run(exe,args,cwd,wall)
    except subprocess.TimeoutExpired: emit_progress(o,124,wall*1000,"","TimeoutExpired",False); print("[TIMEOUT]",file=sys.stderr); sys.exit(124)
    maxb=o["budgets"]["stdout_kb"]*1024; emit_progress(o,rc,dt,out[:maxb],err[:maxb],False); sys.exit(rc)
if __name__=="__main__": main()
EOF
x tools/Forge/scripts/forge_run.py

# ---------- Audit helper ----------
w scripts/audit_threecheck.sh <<"EOF"
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SESS="$ROOT/sessions"
[ -d "$SESS" ] || { echo "[INFO] no sessions yet"; exit 0; }
last="$(ls -1t "$SESS" | head -1)"
dir="$SESS/$last"
echo "== SESSION $last ==" 
echo "== PROMPT ==";   head -200 "$dir"/prompt.*.txt 2>/dev/null || true
echo "== RESPONSE =="; head -200 "$dir"/response.*.txt 2>/dev/null || true
echo "== TODO SCAN =="; grep -niE '^[[:space:]]*(TODO:|- *\\[ *\\] *TODO:|\\* *TODO:)' "$dir"/response.*.txt 2>/dev/null || echo "(no TODOs found)"
echo "== CAPSULE HASH =="; grep -n '"prompt_hash"' "$ROOT"/logs/capsules.log.jsonl 2>/dev/null || echo "(no capsules yet)"
EOF
chmod +x scripts/audit_threecheck.sh

echo "[OK] CIV-OS v1.5 created."
echo "Try: python3 os/os_launcher.py --adapter mock --turns 2 --user \"Architect proposes; Auditor PASS/FAIL with one receipt and TODO:. End with Because:\""
