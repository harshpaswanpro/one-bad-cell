// The same model as src/leak/model.py. tests/test_leak.py checks that both agree.
const rng = a => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, a | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 }
export const steps = n => n > 1 ? Math.ceil(Math.log2(n)) : 0
export const rate = (c, day) => day >= c.bad_from && day < c.bad_from + c.bad_days ? c.bad_leak : c.leak_end + (c.leak_start - c.leak_end) * .5 ** (day / c.half_life)
export function build(c, seed, k, g, p) {
  const n = c.cells, r = rng(seed * 1000003 + k * 7919 | 0), draw = () => Array.from({ length: n }, r), u = draw(), v = draw(), w = draw(), d = 1 - c.miss * g, early = [], late = []
  for (let i = 0; i < n; i++) { const leak = u[i] < p, seen = leak && g < n && v[i] < d; if (seen) early.push(i); if (leak && !seen || w[i] < c.clamp_leak) late.push(i) }
  let t = n * c.lay + c.clamp + c.final
  if (g < n) { const one = c.test + c.test_cell * g; t += n / g * one + new Set(early.map(i => Math.floor(i / g))).size * (c.open + one) + early.length * (steps(g) * c.test + c.swap) }
  if (late.length) t += 2 * c.clamp + c.reseal + c.final + late.length * (steps(n) * c.big_test + c.swap)
  return { minutes: t, early, late, size: g }
}
// average over some years: hours for one good stack, and finished stacks opened again out of 1,000
export function years(c, seeds, g) { let m = 0, o = 0, n = 0; for (const s of seeds) for (let day = 0; day < c.days; day++) { const p = rate(c, day); for (let j = 0; j < c.stacks_a_day; j++) { const x = build(c, s, day * c.stacks_a_day + j, g, p); m += x.minutes; o += x.late.length > 0; n++ } } return { hours: m / 60 / n, opened: 1000 * o / n } }
// the work on one stack, step by step; the lengths add up to its minutes
export function events(c, x) {
  const n = c.cells, g = x.size, e = []; let t = 0; const add = (what, len, o = {}) => { e.push({ what, at: t, end: t += len, ...o }) }
  const hunt = (i, a, b, len) => { for (let k = steps(b - a), lo = a, hi = b; k > 0; k--) { const mid = lo + Math.ceil((hi - lo) / 2); add('search', len, { a: lo, b: hi, mid, bad: i }); if (hi - lo > 1) { if (i < mid) hi = mid; else lo = mid } } }
  if (g < n) for (let a = 0; a < n; a += g) { const b = a + g, one = c.test + c.test_cell * g, bad = x.early.filter(i => i >= a && i < b); add('lay', g * c.lay, { a, b }); add('test', one, { a, b, bad: bad.length > 0 }); if (bad.length) { add('open', c.open, { a, b }); for (const i of bad) { hunt(i, a, b, c.test); add('swap', c.swap, { a, b, i }) } add('test', one, { a, b, bad: false }) } }
  else add('lay', n * c.lay, { a: 0, b: n })
  add('clamp', c.clamp); add('final', c.final, { bad: x.late.length > 0 })
  if (x.late.length) { add('release', c.clamp); for (const i of x.late) { hunt(i, 0, n, c.big_test); add('swap', c.swap, { a: 0, b: n, i }) } add('reseal', c.reseal); add('clamp', c.clamp); add('final', c.final, { bad: false }) }
  return e
}
