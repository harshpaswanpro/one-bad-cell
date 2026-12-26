# One bad cell

> **When do you test a battery stack for leaks?** Testing each half takes 5.0 hours a stack. Testing every cell takes 11.9.

A flow battery stack presses many thin cells together. If one cell leaks, the whole stack fails. This project simulates a workshop that builds 1,000 stacks in a year and asks when it should test for leaks. You can also find a hidden leak yourself: drag two clamps along the stack, open the air valve and watch the gauge.

**[Open the workshop](https://harshpaswanpro.github.io/one-bad-cell/)**

![A battery workshop. Two yellow clamps mark the cells to test on a stack of forty, under a large pressure gauge.](assets/hunt.jpg)

![The bench building one of 1,000 stacks, with the results of four plans below.](assets/compare.jpg)

## What it found

40 cells in each stack, 4 leaking cells in 100 on the first day, falling to 0.4 in 100 as the team learns. Average of six simulated years:

| Leak test before closing | Hours for one good stack | Finished stacks opened again, out of 100 |
|---|---|---|
| Every cell alone | 11.9 | 2 |
| Groups of 5 | 5.9 | 3 |
| Two halves of 20 | 5.0 | 6 |
| None, only the finished stack | 5.9 | 38 |

- **Two extra tests were enough.** Testing each half took 15% fewer hours than testing only the finished stack, and 32 fewer stacks out of 100 had to be opened again.
- **Testing every cell took more than twice as long**, although it reopened the fewest stacks.
- **Changing the plan during the year did not help.** I expected it to. I let the group size follow the leaks found on earlier days, and it took the same 5.0 hours. Even knowing the true leak rate saved less than 1%.
- **The answer depends on the test.** If one test takes 30 minutes instead of 12, it is quicker to test only the finished stack. If a test misses four times as many leaks, groups of 10 are best. With twice the leaks, groups of 8 are best.

![Hours for one good stack, by cells tested together](assets/sizes.png)

## How it works

- `src/leak/model.py` builds each stack from cells that leak at random. The same cells leak in every plan, so the comparison is fair.
- A group is filled with air and must hold pressure. If it does not, half of it is tested, then half of that, until one cell is left.
- Larger groups hide small leaks more often. A finished stack that leaks must be released, searched, given new seals and closed again.
- The plan that changes with the leak rate uses only the leaks found on earlier days, with recent days counting more.
- `expected()` gives the same average by formula. A test checks it against the simulation.
- `web/model.js` runs the same model in the browser. A test checks that it matches Python.
- `web/hall.js` and `web/stage.js` build the 3D workshop with three.js. Every texture is made in code.

```
pip install -e ".[dev]"
python -m leak         # under a minute; writes reports/, assets/sizes.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

All leak rates and all times are my own guesses (`config.yml`). I had no company data, so the numbers compare plans and do not describe any real workshop.

The model leaves out leaks between groups when they are joined, leaks that appear only with liquid or after months, waiting for a free test bench, and the cost of parts.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
