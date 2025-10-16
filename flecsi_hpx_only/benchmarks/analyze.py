#!/usr/bin/env python3
"""Aggregate repeated measurements without mixing data origins."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import statistics

def summarize(path):
    groups=defaultdict(list)
    with open(path,newline="") as f:
        for r in csv.DictReader(f):
            key=(r["data_origin"],r["case"],r["configuration"],r["backend"],r["localities"],r["threads"])
            groups[key].append(r)
    output=[]
    for key,rows in sorted(groups.items()):
        good=[r for r in rows if r["status"]=="PASS"]
        times=[float(r["solver_seconds"]) for r in good]
        output.append(dict(zip(("data_origin","case","configuration","backend","localities","threads"),key),
            runs=len(rows),passed=len(good),failed=len(rows)-len(good),
            median_seconds=statistics.median(times) if times else "",
            mean_seconds=statistics.mean(times) if times else "",
            stdev_seconds=statistics.stdev(times) if len(times)>1 else "",
            max_residual=max(float(r["relative_residual"]) for r in good) if good else "",
            max_abs_error=max(float(r["max_abs_error"]) for r in good) if good else ""))
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("runs");p.add_argument("--out",required=True)
    a=p.parse_args();rows=summarize(a.runs)
    if not rows: raise ValueError("No rows to summarize")
    with open(a.out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(f"Wrote {len(rows)} groups to {a.out}")
    return int(any(row["failed"] for row in rows))
if __name__=="__main__":raise SystemExit(main())
