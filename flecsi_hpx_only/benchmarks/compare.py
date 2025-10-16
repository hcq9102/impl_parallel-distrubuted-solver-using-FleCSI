#!/usr/bin/env python3
"""Check a candidate run against a known-good summary on matched configuration."""
import argparse
import csv
import math

def rows(path):
    with open(path,newline="") as f:
        data=list(csv.DictReader(f))
    result={(r["data_origin"],r["case"],r["configuration"],r["backend"],r["localities"],r["threads"]):r for r in data}
    if not result or len(result)!=len(data):raise ValueError("Empty or duplicate summary")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("baseline");p.add_argument("candidate")
    p.add_argument("--max-slowdown-pct",type=float,default=10)
    a=p.parse_args();base,cur=rows(a.baseline),rows(a.candidate)
    if base.keys()!=cur.keys():raise ValueError("Configuration/provenance mismatch")
    if not math.isfinite(a.max_slowdown_pct) or a.max_slowdown_pct<0:raise ValueError("Invalid threshold")
    failed=False
    for key in base:
        b,c=base[key],cur[key]
        if int(b["failed"]) or int(c["failed"]) or not b["median_seconds"] or not c["median_seconds"]:
            print(key,"FAIL: unsuccessful cases");failed=True;continue
        before,after=float(b["median_seconds"]),float(c["median_seconds"])
        if not all(math.isfinite(x) and x>0 for x in (before,after)):raise ValueError("Invalid median")
        slowdown=100*(after/before-1)
        ok=slowdown<=a.max_slowdown_pct
        print(key,f"{slowdown:+.2f}%", "PASS" if ok else "REVIEW")
        failed |= not ok
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
