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
