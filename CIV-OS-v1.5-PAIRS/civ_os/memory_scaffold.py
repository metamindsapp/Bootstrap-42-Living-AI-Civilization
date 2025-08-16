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
