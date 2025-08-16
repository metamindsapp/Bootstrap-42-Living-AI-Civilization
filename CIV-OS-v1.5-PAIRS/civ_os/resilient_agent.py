import subprocess, os, shlex
from pathlib import Path
import shutil

def _cli_ready():
    try:
        # Find the probe script using proper path resolution
        root = Path(__file__).resolve().parents[1]  # CIV-OS-v1.5-PAIRS
        probe = root.parent / "scripts" / "cc_cli_probe.sh"  # repo-root/scripts/...
        
        # Set up environment with explicit PATH
        env = os.environ.copy()
        env.setdefault("CLAUDE_BIN", "claude")
        # Ensure PATH includes common locations for claude
        env["PATH"] = f"{os.path.expanduser('~/.local/bin')}:/usr/local/bin:{env.get('PATH', '')}"
        
        if probe.exists():
            # Call the shell probe with proper environment
            res = subprocess.run(
                ["bash", str(probe), "ECHO-OK"],
                cwd=str(root.parent),  # repo root
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=15,
            )
            ok = (res.returncode == 0) and ("OK ECHO-OK" in res.stdout)
            
            # Log failures for debugging
            if not ok:
                with open(str(root / "logs" / "adapter" / "probe_fail.log"), "a") as f:
                    f.write(f"Probe failed: rc={res.returncode}, stdout={res.stdout[:100]}, stderr={res.stderr[:100]}\n")
                    f.write(f"Which claude: {shutil.which(env.get('CLAUDE_BIN','claude'), path=env.get('PATH',''))}\n")
            return ok
        else:
            # Log missing probe
            with open(str(root / "logs" / "adapter" / "probe_missing.log"), "a") as f:
                f.write(f"Probe script not found at {probe}\n")
            return False
    except Exception as e:
        # Log exceptions
        try:
            root = Path(__file__).resolve().parents[1]
            with open(str(root / "logs" / "adapter" / "probe_exception.log"), "a") as f:
                f.write(f"Exception in _cli_ready: {repr(e)}\n")
        except:
            pass
        return False

class ResilientAgent:
    def __init__(self, adapter='bash', bash_script='adapters/bash_claude.sh'):
        self.adapter = adapter
        self.bash_script = bash_script
    def _call_bash(self, prompt):
        if not _cli_ready():
            return None, "cli_not_ready", 125  # force degraded path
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
