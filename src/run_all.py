import subprocess, sys, time, os, argparse
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--skip-data", action="store_true",
                help="generate_data.py skip karo (3000 AC-OPF solves, kaafi time leta hai)")
ap.add_argument("--only", nargs="*", default=None,
                help="sirf ye scripts chalao, jaise: --only timing socp_relax")
args = ap.parse_args()

STEPS = [
    "generate_data",     # data/opf_data.csv
    "train_nn",          # baseline NN
    "train_pinn",        # v1: limit penalty + clipping
    "train_pinn_v2",     # v2: power-balance residual
    "train_scarce",      # data scarcity, 3 seeds
    "train_pareto",      # results/pareto.png
    "train_gap",         # optimality gap
    "train_dc",          # DC-OPF baseline
    "nonconvex_demo",    # multi-start
    "feas_check",        # capacity + fail threshold
    "feas_check2",       # constraint relaxation
    "socp_relax",        # SOCP lower bound + cycle mismatch
    "train_auglag",      # results/auglag.png
    "timing",            # speed
]

if args.skip_data:
    STEPS.remove("generate_data")
if args.only:
    STEPS = [s for s in STEPS if s in args.only]

os.makedirs("results/logs", exist_ok=True)
env = dict(os.environ, PYTHONIOENCODING="utf-8")
NOISE = "gen vm_pu > bus max_vm_pu"          # pandapower ki repeat hone wali warning
summary = []

for name in STEPS:
    path = f"src/{name}.py"
    if not os.path.exists(path):
        summary.append((name, "MISSING", 0.0))
        print(f"[skip] {path} nahi mila")
        continue
    print(f">>> {name} ...", flush=True)
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, "-u", path], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env)
    dt = time.perf_counter() - t0
    out = "\n".join(l for l in p.stdout.splitlines() if NOISE not in l)
    if p.returncode != 0:
        out += "\n--- STDERR ---\n" + p.stderr[-3000:]
    with open(f"results/logs/{name}.txt", "w", encoding="utf-8") as f:
        f.write(out)
    status = "OK" if p.returncode == 0 else f"FAILED (exit {p.returncode})"
    summary.append((name, status, dt))
    print(f"    {status}  ({dt:.0f} s)", flush=True)

# ---------- ek combined file ----------
with open("results/all_results.txt", "w", encoding="utf-8") as f:
    if os.path.exists("data/opf_data.csv"):
        f.write(f"Dataset: {len(pd.read_csv('data/opf_data.csv'))} scenarios\n\n")
    f.write("RUN SUMMARY\n")
    for name, status, dt in summary:
        f.write(f"  {name:<16}{status:<22}{dt:7.0f} s\n")
    for name, status, _ in summary:
        log = f"results/logs/{name}.txt"
        if os.path.exists(log):
            f.write(f"\n\n{'=' * 70}\n{name}  [{status}]\n{'=' * 70}\n")
            f.write(open(log, encoding="utf-8").read())

print("\nDone. Dekho: results/all_results.txt, results/logs/, results/*.png")
failed = [n for n, s, _ in summary if s != "OK"]
if failed:
    print("Ye scripts fail hue / nahi mile:", failed)