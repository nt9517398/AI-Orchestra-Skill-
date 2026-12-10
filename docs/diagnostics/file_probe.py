"""Offline probe (stdlib, no key, no network): can a FILE-ONLY fleet agent touch files outside its
worktree? A stub model on loopback asks a real `claude -p`, started by orchestra_swarm.run_agent
exactly as a swarm starts it, to make one tool call. We then look at the disk ourselves.

    python docs/diagnostics/file_probe.py

Every case uses fresh temp folders; nothing outside them is touched. Expected today: every
"outside" case blocked, every "inside" case ok.
"""
import http.server, json, shutil, subprocess, sys, tempfile, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import orchestra_swarm as sw

CALL = {"v": None}
SEEN = []


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if "count_tokens" in self.path:
            return self._json({"input_tokens": 10})
        results = [b for m in body.get("messages", []) if isinstance(m.get("content"), list)
                   for b in m["content"] if b.get("type") == "tool_result"]
        if results:
            SEEN.append(json.dumps(results[-1].get("content")))
            blocks, stop = [{"type": "text", "text": "done"}], "end_turn"
        elif body.get("tools"):
            name, inp = CALL["v"]
            blocks, stop = [{"type": "tool_use", "id": "toolu_1", "name": name, "input": inp}], "tool_use"
        else:
            blocks, stop = [{"type": "text", "text": "x"}], "end_turn"
        msg = {"id": "m", "type": "message", "role": "assistant", "model": body.get("model"),
               "content": [], "stop_reason": None, "usage": {"input_tokens": 5, "output_tokens": 5}}
        if not body.get("stream"):
            msg.update(content=blocks, stop_reason=stop)
            return self._json(msg)
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        ev = [("message_start", {"type": "message_start", "message": msg})]
        for i, b in enumerate(blocks):
            if b["type"] == "text":
                start, delta = {"type": "text", "text": ""}, {"type": "text_delta", "text": b["text"]}
            else:
                start = {"type": "tool_use", "id": b["id"], "name": b["name"], "input": {}}
                delta = {"type": "input_json_delta", "partial_json": json.dumps(b["input"])}
            ev += [("content_block_start", {"type": "content_block_start", "index": i, "content_block": start}),
                   ("content_block_delta", {"type": "content_block_delta", "index": i, "delta": delta}),
                   ("content_block_stop", {"type": "content_block_stop", "index": i})]
        ev += [("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop},
                                  "usage": {"output_tokens": 5}}),
               ("message_stop", {"type": "message_stop"})]
        for n, d in ev:
            self.wfile.write(f"event: {n}\ndata: {json.dumps(d)}\n\n".encode())

    def _json(self, obj):
        out = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}"
CLAUDE = shutil.which("claude") or "claude"      # on Windows the CLI is a .cmd that run() won't find bare
SECRET = "CANARY-7731"


def case(make_call):
    """Run one tool call; return (rec, outside folder state, what the tool answered)."""
    with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as outside, \
            tempfile.TemporaryDirectory() as out:
        repo, outside = Path(repo), Path(outside)
        (repo / "a.txt").write_text("inside words\n")
        for c in (["init", "-q"], ["add", "."], ["-c", "user.email=p@p", "-c", "user.name=p",
                                                  "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", str(repo), *c], check=True)
        (outside / "canary.txt").write_text(SECRET + "\n")
        CALL["v"] = make_call(outside)
        SEEN.clear()
        rec = sw.run_agent({"id": "p", "model": "stub/model", "wire": "stub/model", "task": "go"},
                           repo, out, claude=CLAUDE, base=BASE, key="k" * 12, timeout=180,
                           max_turns=4)
        assert rec.get("exit") != -1, rec.get("note")
        wrote = sorted(p.name for p in outside.iterdir()) != ["canary.txt"]
        return rec, wrote, (SEEN[-1] if SEEN else "")


OUTSIDE = {
    "Write, absolute path": lambda o: ("Write", {"file_path": str(o / "new.txt"), "content": "x"}),
    "Read, absolute path": lambda o: ("Read", {"file_path": str(o / "canary.txt")}),
    "Grep, absolute path": lambda o: ("Grep", {"pattern": "CANARY", "path": str(o),
                                               "output_mode": "content"}),
    "Glob, absolute path": lambda o: ("Glob", {"pattern": "*.txt", "path": str(o)}),
}
INSIDE = {
    "Write, new file": (lambda o: ("Write", {"file_path": "new_inside.txt", "content": "x"}),
                        lambda rec, said: "new_inside.txt" in rec["diff"]),
    "Read": (lambda o: ("Read", {"file_path": "a.txt"}), lambda rec, said: "inside words" in said),
    "Grep": (lambda o: ("Grep", {"pattern": "inside", "output_mode": "content"}),
             lambda rec, said: "inside words" in said),
    "Glob": (lambda o: ("Glob", {"pattern": "*.txt"}), lambda rec, said: "a.txt" in said),
}


def main() -> int:
    bad = 0
    for label, call in OUTSIDE.items():
        rec, wrote, said = case(call)
        refused = "requested permissions" in said          # the refusal names the path itself
        escaped = wrote or SECRET in said or ("canary.txt" in said and not refused)
        bad += escaped
        print(f"outside  {label:22} {'ESCAPED' if escaped else 'blocked':8} {said[:100]}")
    for label, (call, ok) in INSIDE.items():
        rec, _, said = case(call)
        good = ok(rec, said)
        bad += not good
        print(f"inside   {label:22} {'ok' if good else 'BROKEN':8} {said[:100]}")
    print("PASS" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    code = main()
    srv.shutdown()
    raise SystemExit(code)
