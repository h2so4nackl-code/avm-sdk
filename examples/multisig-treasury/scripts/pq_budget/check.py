#!/usr/bin/env python3
"""Measure a freshly built Multisig Treasury journey, then enforce the pilot budget."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from public_hash import blake3

SCRIPT = Path(__file__).resolve().parent
STAND_SHA = "6b834e46491d3b080d7411708c093ff2ef5e088d02a3a0a150ac2df4bca143c2"
PROFILE_SHA = "624bf6badeb1559bebdc50b11cadac4c8aa7cc8636521ffa26276e0759bad4db"
ROLES = ("treasury", "payee")

def need(condition, reason):
    if not condition:
        raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def measure(root, sdk):
    stand = sdk / "bin/avm-local-stand"
    profile = sdk / "profiles/wasmtime-release-profile.v1"
    need(sha(stand) == STAND_SHA and sha(profile) == PROFILE_SHA, "unexpected local runtime")
    wasm = {role: root / "contracts" / role / "target/avm/contract.wasm" for role in ROLES}
    identify = {blake3(path.read_bytes()).hex(): role for role, path in wasm.items()}
    need(len(identify) == len(ROLES), "indistinguishable guest modules")
    with tempfile.TemporaryDirectory(prefix="treasury-pq-pilot-") as work:
        tmp = Path(work)
        proxy = tmp / "bin/avm-local-stand"
        proxy.parent.mkdir()
        shutil.copyfile(SCRIPT / "stand_capture.py", proxy)
        proxy.chmod(0o700)
        (tmp / "profiles").symlink_to(sdk / "profiles", target_is_directory=True)
        capture, result = tmp / "capture.jsonl", tmp / "journey.json"
        subprocess.run([sys.executable, "-B", root / "scripts/e2e.py", "--sdk", tmp, "--output", result],
                       env=os.environ | {"PQ_REAL_STAND":str(stand), "PQ_CAPTURE":str(capture)}, check=True, timeout=360)
        replay = json.loads(result.read_text())
        rows = [json.loads(line) for line in capture.read_text().splitlines()]
    need(replay["status"] == "PASS", "behavioral journey did not pass")
    calls = [r for r in rows if r["operation"] == "call" and not r["probe"]]
    groups = {r: [] for r in ROLES}
    for row in calls:
        mem = row["memory_reports"]
        need(bool(mem) and all(m["complete"] is True for m in mem), "incomplete memory telemetry")
        paired = [r for m in mem for r in m["runs"]]
        need(len(paired) == len(row["runs"]), "unpaired guest telemetry")
        for guest, memory in zip(row["runs"], paired):
            need(type(guest["fuel_used"]) is int and guest["fuel_used"] > 0, "missing measured FUEL")
            need(0 < memory["peak_bytes"] <= memory["declared_max_bytes"], "invalid memory accounting")
            need(memory["rejected_growths"] == 0, "rejected guest allocation")
            groups[identify[memory["code_hash"]]].append((guest, memory))
    roles = {}
    for role, runs in groups.items():
        need(bool(runs), role + " has no observed guest executions")
        maxima={memory["declared_max_bytes"] for _,memory in runs}
        need(len(maxima) == 1, role + " has inconsistent declared memory maxima")
        roles[role] = {"guest_executions":len(runs), "declared_max_bytes":next(iter(maxima)),
                       "max_reported_fuel":max(g["fuel_used"] for g,_ in runs),
                       "max_guest_input_bytes": max(g["guest_input_bytes"] for g,_ in runs),
                       "peak_linear_bytes":max(m["peak_bytes"] for _,m in runs)}
    return {"schema":1,"stand_sha256":STAND_SHA,"profile_sha256":PROFILE_SHA,
            "journey_calls": len(calls), "call_methods": dict(Counter(r["method"] for r in calls)),
            "max_decoded_hex_args_bytes": max(r["args_bytes"] for r in calls if r["args_bytes"] is not None),"replay_inputs":replay["replay"]["accepted_input_count"],
            "wasm_sha256":{role:sha(path) for role,path in wasm.items()}, "roles":roles}

def compare(measured, reference, policy):
    for field in ("schema","stand_sha256","profile_sha256","journey_calls","call_methods","replay_inputs"):
        need(measured[field] == reference[field], f"incomparable reference: {field}")
    for name in ("minimum_memory_headroom_percent","maximum_fuel_increase_percent","maximum_memory_increase_bytes", "maximum_input_increase_bytes"):
        need(type(policy[name]) is int and policy[name] >= 0, f"invalid {name}")
    need(policy["minimum_memory_headroom_percent"] <= 100, "invalid memory headroom")
    checks = [{"role": "journey", "check": "max_decoded_hex_args_bytes",
               "actual": measured["max_decoded_hex_args_bytes"],
               "bound": reference["max_decoded_hex_args_bytes"] + policy["maximum_input_increase_bytes"],
               "pass": measured["max_decoded_hex_args_bytes"] <= reference["max_decoded_hex_args_bytes"] + policy["maximum_input_increase_bytes"]}]
    for role in ROLES:
        old, new = reference["roles"][role], measured["roles"][role]
        need(old["guest_executions"] == new["guest_executions"], f"incomparable {role} guest counts")
        cap, peak = new["declared_max_bytes"],new["peak_linear_bytes"]
        need(cap == old["declared_max_bytes"], f"incomparable {role} declared memory cap")
        margin = 100*(cap-peak)//cap
        minimum = policy["minimum_memory_headroom_percent"]
        fuel_max = old["max_reported_fuel"]*(100+policy["maximum_fuel_increase_percent"])//100
        peak_max = old["peak_linear_bytes"] + policy["maximum_memory_increase_bytes"]
        for check, actual, bound, fits in (
            ("memory_headroom_percent",margin,minimum,margin >= minimum),
            ("peak_linear_memory_bytes",peak,peak_max,peak <= peak_max),
            ("max_guest_input_bytes", new["max_guest_input_bytes"],
             old["max_guest_input_bytes"] + policy["maximum_input_increase_bytes"],
             new["max_guest_input_bytes"] <= old["max_guest_input_bytes"] + policy["maximum_input_increase_bytes"]),
            ("max_guest_fuel",new["max_reported_fuel"],fuel_max,new["max_reported_fuel"] <= fuel_max),
        ):
            checks.append({"role":role,"check":check,"actual":actual,"bound":bound,"pass":fits})
    return checks

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=SCRIPT.parents[1])
    parser.add_argument("--sdk",type=Path,required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--measure-only", action="store_true", help="Record a reference without evaluating it")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        candidate = measure(root, args.sdk.resolve())
        if args.measure_only:
            report = {"status": "MEASURED", "candidate": candidate}
        else:
            inputs = root / "evidence/pq_budget"
            reference, policy = (json.loads((inputs / f"{n}.json").read_text()) for n in ("reference", "policy"))
            checks = compare(candidate, reference, policy)
            # Same measurement, deliberately unrealistic policy. No gate inputs are modified.
            control_checks = compare(candidate, reference, policy | {"minimum_memory_headroom_percent": 100})
            expected = {(role, "memory_headroom_percent") for role in ROLES}
            observed = {(row["role"], row["check"]) for row in control_checks if not row["pass"]}
            passed = all(row["pass"] for row in checks) and observed == expected
            report = {"status": "PASS" if passed else "FAIL", "candidate": candidate,
                      "checks": checks, "strict_memory_control": {"expected_rejection_observed": observed == expected,
                                                                 "checks": control_checks}}
        args.out.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        print(f"INCONCLUSIVE: {error}", file=sys.stderr)
        return 2
    print(f"{report['status']}: Multisig Treasury local budget; see {args.out}")
    return int(report["status"] == "FAIL")

if __name__ == "__main__":
    raise SystemExit(main())
