"""Compare the plans and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .model import best_fixed, score, year

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())
SEEDS = range(1, 7)


def mean(c, plan, size=None):
    r = [score(year(c, s, plan, size)) for s in SEEDS]
    return {k: sum(x[k] for x in r) / len(r) for k in r[0]}


def table(c):
    return {"fixed": {g: mean(c, "fixed", g) for g in c["sizes"]}, "best": best_fixed(c, SEEDS), "follow": mean(c, "follow"), "known": mean(c, "known")}


def main():
    base = table(C)
    other = {"test_takes_5_min": {"test": 5}, "test_takes_30_min": {"test": 30}, "four_times_more_missed": {"miss": 0.02}, "twice_the_leaks": {"leak_start": 0.08, "leak_end": 0.01, "bad_leak": 0.06}, "few_leaks": {"leak_start": 0.015, "leak_end": 0.001}}
    other = {k: table({**C, **v}) for k, v in other.items()}
    (ROOT / "reports/results.json").write_text(json.dumps({"base": base, "other_assumptions": other}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": C}))
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    x = range(len(C["sizes"]))
    for r, col, name in ((other["test_takes_30_min"], "#c9731b", "One test takes 30 minutes"), (base, "#17624a", "One test takes 12 minutes"), (other["test_takes_5_min"], "#2f6fb0", "One test takes 5 minutes")):
        ax.plot(x, [r["fixed"][g]["hours"] for g in C["sizes"]], color=col, lw=2.4, marker="o", ms=4, label=name)
    ax.set(ylim=(0, None), xlabel="Cells tested together (40 = only the finished stack)", ylabel="Hours for one good stack")
    ax.set_xticks(list(x), C["sizes"])
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/sizes.png")
    for k, r in {"base": base, **other}.items():
        print(k, "best", r["best"], {g: (round(v["hours"], 2), round(v["opened"])) for g, v in r["fixed"].items()}, "follow", round(r["follow"]["hours"], 2), "known", round(r["known"]["hours"], 2))


if __name__ == "__main__":
    main()
