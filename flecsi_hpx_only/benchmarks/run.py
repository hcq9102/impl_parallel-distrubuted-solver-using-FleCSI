#!/usr/bin/env python3
"""Run configured solver commands, retain raw logs, and record verified metrics."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["data_origin","configuration","backend","case","localities","threads","repetition",
          "exit_code","status","wall_seconds","solver_seconds","iterations","relative_residual",
          "max_abs_error","log_file"]
MARKER = "BENCHMARK_RESULT "


def expand(value, **params):
    return os.path.expandvars(str(value).format(**params))


def parse_result(output, pattern=None):
    if pattern:
        found = list(re.finditer(pattern, output, re.MULTILINE))
        if len(found) != 1:
            raise ValueError(f"Expected exactly one metric match; got {len(found)}")
        data = found[0].groupdict()
    else:
        lines = [line[len(MARKER):] for line in output.splitlines() if line.startswith(MARKER)]
        if len(lines) != 1:
            raise ValueError(f"Expected exactly one BENCHMARK_RESULT line; got {len(lines)}")
        data = json.loads(lines[0])
    metrics = {}
    for key in ("solver_seconds","relative_residual","max_abs_error"):
        v = float(data[key])
        if not math.isfinite(v) or v < 0:
            raise ValueError(f"Invalid {key}")
        metrics[key] = v
    metrics["iterations"] = int(data["iterations"])
    if metrics["iterations"] < 1 or metrics["solver_seconds"] <= 0:
        raise ValueError("Invalid iteration count or timer")
    return metrics


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config", type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    cfg=json.loads(args.config.read_text())
    origin=cfg["data_origin"]
    if origin not in ("MEASURED_SERIAL_REFERENCE","MEASURED_FLECSI"):
        raise ValueError("Use an explicitly measured provenance in run configurations")
    if origin == "MEASURED_FLECSI":
        if any(c.get("backend") != "flecsi_hpx" for c in cfg["configurations"]):
            raise ValueError("Only the FleCSI HPX backend is supported")
        meta=cfg.get("metadata", {})
        if any(not re.fullmatch(r"[0-9a-fA-F]{40}",meta.get(k,"")) for k in
               ("flecsi_commit","hpx_commit","poisson_commit")):
            raise ValueError("Pin all three actual Git commit hashes before launching FleCSI")
        if any(not c.get("args") and not c.get("params_verified") for c in cfg["cases"]):
            raise ValueError("Set actual solver argument list or params_verified for each case")
    # Do not mix runs with prior measurements.
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/"logs").mkdir()
    (out/"config.json").write_text(json.dumps(cfg,indent=2)+"\n")
    manifest={"platform":platform.platform(),"python":platform.python_version(),
              "cpu_count":os.cpu_count(),"data_origin":origin,"metadata":cfg.get("metadata",{}),
              "run_started_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    failure=False
    with (out/"runs.csv").open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=FIELDS)
        writer.writeheader()
        for case in cfg["cases"]:
            name=case["name"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+",name):
                raise ValueError("Unsafe case name")
            for conf in cfg["configurations"]:
                label=conf["name"]
                if not re.fullmatch(r"[A-Za-z0-9_-]+",label):
                    raise ValueError("Unsafe configuration name")
                params={"root":str(ROOT),"localities":conf["localities"],"threads":conf["threads"],**case["params"]}
                cmd=[expand(x,**params) for x in conf["command"]+case.get("args",[])]
                if any("$" in x for x in cmd):
                    raise ValueError(f"Unresolved environment variable in {cmd}")
                executable=cmd[0]
                if not shutil.which(executable):
                    raise FileNotFoundError(executable)
                for rep in range(1,cfg["repetitions"]+1):
                    stem=f"{name}_{label}_{rep:03d}"
                    log=out/"logs"/(stem+".log")
                    start=time.monotonic()
                    result={}
                    try:
                        proc=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=cfg["timeout_seconds"])
                        code=proc.returncode
                        stdout=proc.stdout
                        log.write_text("COMMAND: "+json.dumps(cmd)+"\nSTDOUT:\n"+stdout+"\nSTDERR:\n"+proc.stderr)
                        status="EXIT_FAILURE" if code else "PASS"
                        if not code:
                            try:
                                result=parse_result(stdout,conf.get("result_regex"))
                                if origin=="MEASURED_FLECSI" and '"reference_mode"' in stdout:
                                    raise ValueError("Independent reference output cannot be labeled FleCSI")
                                if result["relative_residual"]>case["max_relative_residual"] or result["max_abs_error"]>case["max_abs_error"]:
                                    status="NUMERICAL_FAILURE"
                            except (KeyError,ValueError,TypeError) as e:
                                status="METRIC_ERROR"
                                with log.open("a") as handle: handle.write("\nPARSE ERROR: "+str(e)+"\n")
                    except subprocess.TimeoutExpired as e:
                        code=124
                        status="TIMEOUT"
                        def txt(v): return v.decode(errors="replace") if isinstance(v,bytes) else v or ""
                        log.write_text("COMMAND: "+json.dumps(cmd)+"\nTIMEOUT\n"+txt(e.stdout)+"\n"+txt(e.stderr))
                    row={"data_origin":origin,"configuration":label,"backend":conf["backend"],
                         "case":name,"localities":conf["localities"],"threads":conf["threads"],"repetition":rep,
                         "exit_code":code,"status":status,"wall_seconds":time.monotonic()-start,
                         "log_file":str(log.relative_to(out)),**result}
                    writer.writerow(row)
                    file.flush()
                    print(f"{stem}: {status}",flush=True)
                    failure |= status!="PASS"
    return int(failure)


if __name__=="__main__":
    raise SystemExit(main())
