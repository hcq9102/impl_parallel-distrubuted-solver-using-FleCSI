#!/usr/bin/env python3
"""Plot grouped median timing results; preserve data provenance on every chart."""
import argparse,csv
from collections import defaultdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("summary");p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    with open(a.summary,newline="") as f:
        for r in csv.DictReader(f):
            if r["median_seconds"]:groups[r["data_origin"]].append(r)
    for origin,rows in groups.items():
        if not origin.replace("_","").isalnum(): raise ValueError("Invalid data origin")
        labels=[r["case"]+"\n"+r["configuration"] for r in rows]
        times=[float(r["median_seconds"]) for r in rows]
        fig,ax=plt.subplots(figsize=(max(8,len(rows)*1.2),4.8))
        bars=ax.bar(labels,times,color="#3558AF",width=.6)
        ax.bar_label(bars,fmt="%.4g",padding=4)
        ax.set_ylim(0,max(times)*1.25);ax.set_ylabel("Median solve time (s)")
        ax.set_title("Poisson solver timings");ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
        note="SYNTHETIC FIXTURE — NOT MEASURED" if "SYNTHETIC" in origin else origin.replace("_"," ")
        fig.text(.5,.03,note,ha="center",color="#8f252b",fontweight="bold")
        fig.tight_layout(rect=(0,.09,1,1));fig.savefig(a.out/(origin.lower()+".png"),dpi=180);plt.close(fig)
if __name__=="__main__":main()
