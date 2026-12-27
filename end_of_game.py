"""The behind-first rule: a value profile for which the final gap is not bounded by the spread of the last round.

AI-generated (models: Claude Opus 5.6 and Claude Fable 5.2, by Anthropic), not peer reviewed.  See README.md.

The game (from arXiv:2612.33660v1).  n players share M = n R items with values v_0 >= v_1 >= ... > 0, where v_k = f(k/M).
The items are taken in this order, n of them in every round.  In each round the players pick in increasing order of what
they hold so far (ties: the lower index first), so the player who is behind gets the best item of the round.
    D_r      = largest minus smallest total after r rounds
    delta_r  = v_(n r) - v_(n r + n - 1), the spread of the values of round r      (r = 0 .. R-1)
The conjectured law says D_R <= C * delta_(R-1) with one constant C for all large M.

What this program does, in exact fractions wherever it says "exact":
  part 1  builds the profile of the theorem in README.md for n = 2, 3, 4, 5 and plays the game on it; at each step it
          checks the statements the proof uses, and at the end it prints D_R / delta_(R-1) next to the proven lower bound
  part 2  checks the two one-round facts (the paper's Lemma 11 and fact (B) of README.md) on random rounds of integers
  part 3  plays the game on two smooth profiles with 400-digit arithmetic (computed, not proved)

Run:  python end_of_game.py          Python 3.11 or later; part 3 needs the package mpmath.  About a minute.
      (Correction of 27 December 2026: "About a minute" is too long.  A run takes about a quarter of a minute, as README.md says.
      "at each step it checks the statements the proof uses", above, is too broad: what is checked, and where, is said
      in README.md under "Numbers".  Only this comment was changed.)
"""
import random
import sys
from fractions import Fraction as F


def play(values, n):
    """Play all rounds.  Returns [D_0, D_1, ..., D_R]."""
    totals = [values[0] * 0] * n
    ranges = [values[0] * 0]
    for r in range(len(values) // n):
        order = sorted(range(n), key=lambda p: (totals[p], p))          # behind picks first; ties by index
        for place, p in enumerate(order):
            totals[p] = totals[p] + values[n * r + place]
        ranges.append(max(totals) - min(totals))
    return ranges


# ---------------------------------------------------------------- part 1: the profile of the theorem, exact
#
# f(x) = 1 + E(1 - x).  The slope E'(y) is continuous and never decreases as y grows.  It equals s[0] = 1 for large y, and
# going down in y it falls from s[k] to s[k+1] linearly on a short interval J_k = (lo, hi), where s[k] = 2^(-k*k).

def E(y, breaks, s):
    """Integral of the slope from 0 to y.  breaks = [J_0, J_1, ...] as pairs (lo, hi), J_0 the highest.
    Above J_0 the slope is s[0]; inside J_k it falls linearly from s[k] at hi to s[k+1] at lo; between J_k and J_(k+1)
    it is s[k+1]; below the last interval it stays at s[len(breaks)]."""
    total, top = F(0), y
    for k, (lo, hi) in enumerate(breaks):
        if top > hi:
            total += s[k] * (top - hi)
            top = hi
        if top > lo:
            slope_at_top = s[k + 1] + (s[k] - s[k + 1]) * (top - lo) / (hi - lo)
            total += (top - lo) * (s[k + 1] + slope_at_top) / 2
            top = lo
    return total + s[len(breaks)] * top


def values_on_grid(M, breaks, s):
    return [1 + E(F(M - i, M), breaks, s) for i in range(M)]             # v_i = f(i / M)


def build(n, steps, largest_M):
    """Choose M_0 < M_1 < ... and the intervals J_k as in the proof.  Returns (s, breaks, [(k, M_k, rounds below J_k)])."""
    s = [F(1, 2 ** (k * k)) for k in range(steps + 2)]
    breaks, plan, M = [], [], 4 * n * n
    for k in range(steps):
        if breaks:
            M = (2 * n + 1) * M + 1              # then every later interval lies below 1/M_(k-1): the earlier grids
        M += -M % n                              # see later changes only as one common constant
        if M > largest_M:
            break
        h = F(1, M)
        v = values_on_grid(M, breaks, s)         # for the moment the slope s[k] continues down to y = 0
        D = play(v, n)
        R = M // n
        d = (n - 1) * s[k] * h
        assert v[M - 2 * n] - v[M - n - 1] == d and v[M - n] - v[M - 1] == d, 'the last two rounds have spread d'
        assert D[R - 2] + D[R - 1] >= d, 'fact (B)'
        rounds_below = 1 if 2 * D[R - 1] >= d else 2                     # which of the two cases of the proof
        c = rounds_below * n
        breaks.append(((c + F(1, 3)) * h, (c + F(2, 3)) * h))            # J_k inside (c h, (c + 1) h)
        plan.append((k, M, rounds_below))
    return s, breaks, plan


def part1():
    print('PART 1  the profile of the theorem, exact fractions')
    print('        the ratio D_R / delta_(R-1) on the finished profile, and the bound the proof gives for it')
    for n in (2, 3, 4, 5):
        s, breaks, plan = build(n, steps=5, largest_M=14000)
        for k, M, rounds_below in plan:
            v = values_on_grid(M, breaks, s)                             # the FINISHED profile (all intervals in place)
            assert all(a > b > 0 for a, b in zip(v, v[1:])), 'positive and strictly decreasing'
            assert all(v[i] - 2 * v[i + 1] + v[i + 2] >= 0 for i in range(M - 2)), 'convex on the grid'
            D = play(v, n)
            ratio = D[-1] / (v[M - n] - v[M - 1])
            bound = s[k] / (2 * s[k + 1]) - rounds_below                 # at least 2^(2k) - 2
            assert ratio >= bound >= 2 ** (2 * k) - 2
            exact = f'   = {ratio.numerator}/{ratio.denominator} exactly' if ratio.denominator < 10 ** 6 else ''
            print(f'  n = {n}   k = {k}   M = {M:6d}   slope drops below the last {rounds_below} round(s)   '
                  f'ratio = {float(ratio):12.3f}   proven: >= {float(bound):6.1f}   (theorem: >= {2 ** (2 * k) - 2}){exact}')
    print()


# ---------------------------------------------------------------- part 2: the one-round facts, exact integers
def part2(rounds=300000, seed=20261224):
    rng = random.Random(seed)
    worst_a = worst_b = None
    for _ in range(rounds):
        n = rng.randint(2, 8)
        scale = rng.choice([1, 3, 10, 100, 10 ** 6])
        g = sorted(rng.randint(0, scale) for _ in range(n))                         # totals before the round
        w = sorted((rng.randint(0, rng.choice([1, 5, 50, 10 ** 6])) for _ in range(n)), reverse=True)   # values of the round
        D, delta = g[-1] - g[0], w[0] - w[-1]
        order = sorted(range(n), key=lambda p: (g[p], p))
        new = list(g)
        for place, p in enumerate(order):
            new[p] += w[place]
        D2 = max(new) - min(new)
        a, b = max(D, delta) - D2, D2 - abs(D - delta)                   # both must be >= 0
        worst_a = a if worst_a is None else min(worst_a, a)
        worst_b = b if worst_b is None else min(worst_b, b)
    assert worst_a >= 0 and worst_b >= 0
    print(f'PART 2  {rounds} random rounds of integers, n = 2 .. 8, exact')
    print(f'        smallest value of max(D, delta) - D\' : {worst_a}   (Lemma 11 of the paper: never negative)')
    print(f'        smallest value of D\' - |D - delta|   : {worst_b}   (fact (B): never negative)')
    print()


# ---------------------------------------------------------------- part 3: two smooth profiles, computed only
def part3():
    try:
        import mpmath as mp
    except ImportError:
        print('PART 3  skipped: the package mpmath is not installed')
        return
    mp.mp.dps = 400
    print('PART 3  smooth profiles f(x) = 1 + exp(-a / (1 - x)), 400-digit arithmetic: computed, NOT proved')
    print('        a = 2: convex on all of [0, 1];   a = 1: convex only for x > 1/2.   Both have f\'(1) = 0.')
    for a in (2, 1):
        for n in (2, 3, 5):
            row = []
            for R in (5, 10, 20, 40, 80, 81, 160, 161):
                M = n * R
                v = [1 + mp.exp(-mp.mpf(a) * M / (M - i)) for i in range(M)]
                D = play(v, n)
                row.append(f'M={M}: {mp.nstr(D[-1] / (v[M - n] - v[M - 1]), 4)}')
            print(f'  a = {a}   n = {n}   D_R / delta_(R-1)   ' + '   '.join(row))
    print()


if __name__ == '__main__':
    print('python', sys.version.split()[0])
    part1()
    part2()
    part3()
    print('done')
