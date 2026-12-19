#!/usr/bin/env python3
"""Proxy the pinned local stand, emitting only numeric telemetry (no state/key/body bytes)."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def main(args):
    with tempfile.TemporaryDirectory(prefix="pq-budget-trace-") as work:
        trace = Path(work) / "trace"
        memory = Path(work) / "memory"
        env = os.environ | {"AVM_COMBINED_EXECUTION_PATH": str(trace), "AVM_MEMORY_REPORT": str(memory)}
        result = subprocess.run([os.environ["PQ_REAL_STAND"], *args], env=env, capture_output=True, timeout=100)
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        if args and args[0] in {"deploy", "call"} and "--quote-address" not in args:
            event = summarize(args, result.returncode, result.stdout, trace, memory)
            with open(os.environ["PQ_CAPTURE"], "a", encoding="utf-8") as out:
                out.write(json.dumps(event, sort_keys=True) + "\n")
        return result.returncode

def option(args, name):
    return args[args.index(name) + 1] if name in args else None

def summarize(args, code, stdout, trace, memory):
    reply = json.loads(stdout)
    arg = json.loads(option(args, "--args-json") or "null")
    is_hex = isinstance(arg, str) and arg.startswith("0x")
    runs = []
    for line in trace.read_text().splitlines() if trace.exists() else []:
        row = dict(entry.split("=", 1) for entry in line.split("\t"))
        out = bytes.fromhex(row.get("output", ""))
        runs.append({"entrypoint": row.get("entrypoint"),
                     "guest_input_bytes": len(bytes.fromhex(row.get("input", ""))),
                     "guest_output_bytes": len(out),
                     "fuel_used": int(row["fuel_used"]) if row.get("fuel_used", "").isdigit() else None,
                     "contract_status": int.from_bytes(out[4:8], "little") if len(out) >= 8 and out[:4] == b"ACMO" else None,
                     "vm_status": row.get("status_code")})
    mem = [json.loads(x) for x in memory.read_text().splitlines()] if memory.exists() else []
    # Respect the parent journey's original trace outputs if it requested them independently.
    for key, path in (("AVM_MEMORY_REPORT", memory), ("AVM_COMBINED_EXECUTION_PATH", trace)):
        if key in os.environ and path.exists():
            with open(os.environ[key], "ab") as original:
                original.write(path.read_bytes())
    return {"operation": args[0], "method": option(args, "--method"), "probe": (option(args, "--state") or "").endswith(".probe"),
            "args_bytes": len(bytes.fromhex(arg[2:])) if is_hex else None,
            "exit": code, "stand_status": reply.get("status"), "stand_status_code": reply.get("status_code"),
            "runs": runs, "memory_reports": [{"complete": r["complete"], "runs": [{k:v for k,v in m.items() if k in
                {"code_hash","peak_bytes","rejected_growths","declared_max_bytes","pages_at_end","end_bytes","initial_bytes"}} for m in r["runs"]]} for r in mem]}

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
