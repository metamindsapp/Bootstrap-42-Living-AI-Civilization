#!/usr/bin/env python3
import argparse, os, sys
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
from civ_os.memory_scaffold import MemoryScaffold
from civ_os.os_core import CivOS
from civ_os.pair_policy import partner_ok, note_pair_receipt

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
