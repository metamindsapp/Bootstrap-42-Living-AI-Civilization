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
