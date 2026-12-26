#!/usr/bin/env python3
"""Independent cross-check for Blood Relic.

A second implementation in Python of the render, URI decoding
included. It runs the Blood binary against the court's Blood
Mock (the recorded fixture), against a denying policy, and
against the live XRPL testnet node with a control this script
fetches itself. The fixture account's NFT set is closed, so the
live rows must match the control exactly.

Usage: python3 relic.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_relic")
PORT = 8917
NODE = "http://s.altnet.rippletest.net:51234/"
HOLDER = "rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT"


def uri_render(uri):
    if not uri:
        return "none"
    try:
        raw = bytes.fromhex(uri)
    except ValueError:
        return f"hex:{uri}"
    if all(32 <= b <= 126 for b in raw):
        return raw.decode("ascii")
    return f"hex:{uri}"


def relic_lines(result):
    out = []
    for t in result["account_nfts"]:
        out.append(
            f"RELIC id={t['NFTokenID']} issuer={t['Issuer']} taxon={t['NFTokenTaxon']} "
            f"serial={t['nft_serial']} flags={t['Flags']} uri={uri_render(t.get('URI'))}")
    marker = "present" if result.get("marker") else "absent"
    out.append(f"RELIC_TOTAL nfts={len(result['account_nfts'])} marker={marker}")
    return out


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def nfts_of(account):
    return rpc({"method": "account_nfts",
                "params": [{"account": account, "ledger_index": "validated"}]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 relic.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-account-nfts.json")))
    want = relic_lines(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-account-nfts.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", HOLDER, lab_url])
        lines = proc.stdout.splitlines()
        rec_idx = recorded["result"].get("ledger_current_index") or recorded["result"].get("ledger_index")
        ok = (proc.returncode == 0 and lines[:-1] == want
              and kv(lines[-1]).get("ledger_index") == str(rec_idx))
        results.append(report("lab fixture relic", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", HOLDER, lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    control = nfts_of(HOLDER)
    proc = run_spell(["fixtures/policy-testnet.txt", HOLDER])
    lines = proc.stdout.splitlines()
    ctl_idx = control.get("ledger_current_index") or control.get("ledger_index")
    ok = (proc.returncode == 0 and lines[:-1] == relic_lines(control)
          and abs(int(kv(lines[-1])["ledger_index"]) - ctl_idx) <= 2)
    results.append(report("live testnet relic", ok, f"stdout={proc.stdout!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
