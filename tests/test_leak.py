import json
import subprocess
from pathlib import Path

import pytest
import yaml

from leak.model import build, expected, rate, score, steps, year

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def test_halving_always_finds_one_cell():
    for n in C["sizes"]:
        assert 2 ** steps(n) >= n


def test_the_same_cells_leak_whatever_the_plan():
    calm = {**C, "miss": 0, "clamp_leak": 0}
    for k in range(200):
        assert build(calm, 1, k, 20, 0.04)["early"] == build(calm, 1, k, 40, 0.04)["late"]


def test_formula_matches_the_simulation():
    for g in (1, 5, 20, 40):
        got = sum(build(C, 3, k, g, 0.02)["minutes"] for k in range(6000)) / 6000
        assert got == pytest.approx(expected(C, g, 0.02), rel=0.02)


def test_testing_two_halves_beats_every_cell_and_beats_only_the_end():
    h = {g: score(year(C, 1, "fixed", g))["hours"] for g in (1, 20, 40)}
    assert h[20] < 0.92 * h[40] < h[1]


def test_changing_the_group_size_adds_little_and_never_uses_the_true_rate():
    a, b = (score(year(C, 1, p, 20))["hours"] for p in ("fixed", "follow"))
    assert abs(a / b - 1) < 0.03
    same = [d["guess"] for d in year({**C, "bad_leak": 0.2}, 1, "follow")][: C["bad_from"] + 1]
    assert same == [d["guess"] for d in year(C, 1, "follow")][: C["bad_from"] + 1]


def test_web_page_gives_the_same_stacks():
    js = "import{build,events,rate,years}from'./web/model.js';const c=JSON.parse(process.argv[1]),o=[];for(const g of c.sizes)for(let k=0;k<1000;k+=7){const x=build(c,2,k,g,rate(c,Math.floor(k/4)));o.push([x.minutes,x.early,x.late,events(c,x).at(-1).end])}console.log(JSON.stringify([o,years(c,[1],20)]))"
    got, avg = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(C)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    want = [build(C, 2, k, g, rate(C, k // 4)) for g in C["sizes"] for k in range(0, 1000, 7)]
    for (m, early, late, end), x in zip(got, want):
        assert m == pytest.approx(x["minutes"]) == pytest.approx(end) and early == x["early"] and late == x["late"]
    assert avg == pytest.approx(score(year(C, 1, "fixed", 20)))
