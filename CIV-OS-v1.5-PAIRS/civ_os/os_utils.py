import os, json, hashlib
from datetime import datetime, timezone
def now_iso(): return datetime.now(timezone.utc).isoformat()
def ensure_dir(p): os.makedirs(p, exist_ok=True); return p
def sha256_text(t): h=hashlib.sha256(); h.update((t or "").encode()); return h.hexdigest()
def append_jsonl(path, obj): ensure_dir(os.path.dirname(path)); open(path,"a").write(json.dumps(obj,separators=(',',':'))+"\n")
