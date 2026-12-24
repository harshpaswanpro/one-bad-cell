"""Where to look for a leaking cell when flow battery stacks are built by the thousand. All data is simulated."""
from math import ceil, log2

M = 0xFFFFFFFF
PLANS = ("end", "each", "fixed", "follow")


def rng(a):
    a &= M

    def r():
        nonlocal a
        a = (a + 0x6D2B79F5) & M
        t = ((a ^ (a >> 15)) * (a | 1)) & M
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & M)) & M
        return ((t ^ (t >> 14)) & M) / 4294967296
    return r


def rate(c, day):
    """The true share of new cells that leak on a day. The plans never see it."""
    if c["bad_from"] <= day < c["bad_from"] + c["bad_days"]:
        return c["bad_leak"]
    return c["leak_end"] + (c["leak_start"] - c["leak_end"]) * 0.5 ** (day / c["half_life"])


def steps(n):
    """Tests needed to find one leaking cell among n by halving."""
    return ceil(log2(n)) if n > 1 else 0


def expected(c, g, p):
    """Average minutes for one good stack with groups of g, if a share p of the cells leaks."""
    n, d = c["cells"], 1 - c["miss"] * g
    t, r = n * c["lay"] + c["clamp"] + c["final"], p
    if g < n:
        t += n / g * (c["test"] + c["test_cell"] * g + (1 - (1 - p * d) ** g) * (c["open"] + c["test"] + c["test_cell"] * g))
        t += n * p * d * (steps(g) * c["test"] + c["swap"])
        r = p * (1 - d)
    r += c["clamp_leak"]
    return t + (1 - (1 - r) ** n) * (2 * c["clamp"] + c["reseal"] + c["final"]) + n * r * (steps(n) * c["big_test"] + c["swap"])


def best_size(c, p):
    return min(c["sizes"], key=lambda g: expected(c, g, p))


def build(c, seed, k, g, p):
    """Build stack k. The same cells leak whatever the plan. Returns minutes and what was found where."""
    n, r = c["cells"], rng(seed * 1000003 + k * 7919)
    u, v, w = [r() for _ in range(n)], [r() for _ in range(n)], [r() for _ in range(n)]
    leaks, d = [i for i in range(n) if u[i] < p], 1 - c["miss"] * g
    early = [i for i in leaks if v[i] < d] if g < n else []
    t = n * c["lay"] + c["clamp"] + c["final"]
    if g < n:
        one = c["test"] + c["test_cell"] * g
        t += n / g * one + len({i // g for i in early}) * (c["open"] + one) + len(early) * (steps(g) * c["test"] + c["swap"])
    late = [i for i in range(n) if (i in leaks and i not in early) or w[i] < c["clamp_leak"]]
    if late:
        t += 2 * c["clamp"] + c["reseal"] + c["final"] + len(late) * (steps(n) * c["big_test"] + c["swap"])
    return {"minutes": t, "early": early, "late": late, "size": g}


def year(c, seed, plan, size=None):
    """One year. 'follow' picks each day's group size from the leaks found on earlier days."""
    seen, cells, out = c["leak_start"] * c["prior_cells"], c["prior_cells"], []
    for day in range(c["days"]):
        p, guess = rate(c, day), seen / cells
        g = {"end": c["cells"], "each": 1, "fixed": size, "follow": best_size(c, guess), "known": best_size(c, p)}[plan]
        got = [build(c, seed, day * c["stacks_a_day"] + j, g, p) for j in range(c["stacks_a_day"])]
        found = sum(len(x["early"]) + len(x["late"]) for x in got)
        seen, cells = seen * c["memory"] + found, cells * c["memory"] + c["cells"] * c["stacks_a_day"]
        out.append({"day": day, "p": p, "guess": guess, "size": g, "stacks": got})
    return out


def score(days):
    s = [x for d in days for x in d["stacks"]]
    return {"hours": sum(x["minutes"] for x in s) / 60 / len(s), "opened": 1000 * sum(bool(x["late"]) for x in s) / len(s)}


def best_fixed(c, seeds):
    """The single group size that would have been best for the whole year, known only afterwards."""
    def mean(g):
        return sum(score(year(c, s, "fixed", g))["hours"] for s in seeds)
    return min(c["sizes"], key=mean)
