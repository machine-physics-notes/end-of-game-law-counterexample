"""Checks behind the dated corrections of 27 December 2026 in README.md.

AI-generated (model: Claude Fable 5.2, by Anthropic), not peer reviewed.  See README.md.

It uses the functions of end_of_game.py unchanged (play, values_on_grid, build) and prints four things:

  part A  on the finished profile of the theorem, for the numbers M_k of end_of_game.py: between which neighbouring rounds
          the spread falls by more than a factor 2 (and, for comparison, by more than 1.5), how many such places there
          are, and the product of the falls; next to it the ratio D_R / delta_(R-1) and the bound of the theorem
  part B  the second case of the proof (the interval J_k below the last TWO rounds), which end_of_game.py never meets:
          the first hundred admissible numbers M_1 for two and for three players, with the ratio on each
  part C  how many intervals J_k the computed profile has for each n, and its slope at the very end
  part D  the smooth profiles of part 3 of end_of_game.py for every number of rounds from 3 to 61: where the ratio falls
          from one number of items to the next

"A fall by more than a factor 2 between rounds r and r+1" means delta_r > 2 delta_(r+1).  For two players this is the
failure of the condition of the paper's Proposition 12.  It is a stand-in for the stability condition of the notes cited
in README.md, which was not compared again.

Run:  python spread_falls.py         Python 3.11 or later; part D needs the package mpmath.  Well under a minute.
It writes no file.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from end_of_game import build, play, values_on_grid          # noqa: E402


def spreads(v, n):
    return [v[n * r] - v[n * r + n - 1] for r in range(len(v) // n)]


def falls(v, n, factor):
    """[(rounds from the end, fall)] for the neighbouring rounds r, r+1 with delta_r > factor * delta_(r+1).
    The fall into the last round is 1 round from the end."""
    d = spreads(v, n)
    R = len(d)
    return [(R - 1 - r, d[r] / d[r + 1]) for r in range(R - 1) if d[r] > factor * d[r + 1]]


def product(pairs):
    p = F(1)
    for _, x in pairs:
        p *= x
    return p


def part_a():
    print('PART A  the finished profile of the theorem at the numbers M_k of end_of_game.py, exact fractions')
    print('        falls of the spread between neighbouring rounds, the fall into the last round being 1 round from the end')
    for n in (2, 3):
        s, breaks, plan = build(n, steps=5, largest_M=14000)
        for k, M, rounds_below in plan:
            if k == 0:
                continue
            v = values_on_grid(M, breaks, s)
            D = play(v, n)
            ratio = D[-1] / (v[M - n] - v[M - 1])
            two, low = falls(v, n, 2), falls(v, n, F(3, 2))
            assert two[-1][0] == 1 and two[-1][1] == s[k] / s[k + 1] == 2 ** (2 * k + 1), 'the fall into the last round is 2^(2k+1)'
            p2, p15 = product(two), product(low)
            upper = F(n, n - 1) * p2
            assert 2 ** (2 * k) - 2 <= ratio <= upper
            print(f'  n = {n}   k = {k}   M = {M:6d}   theorem: ratio >= {2 ** (2 * k) - 2:4d}   ratio = {float(ratio):10.3f}   '
                  f'falls by more than 2: {len(two)} with product {float(p2):.6g}, times n/(n-1): {float(upper):.6g}   '
                  f'falls by more than 1.5: {len(low)} with product {float(p15):.6g}')
            where = ', '.join(f'{pos} from the end: {float(x):.4g}' for pos, x in reversed(two))
            print(f'          where the falls by more than 2 are:  {where}')
    print()


def build_with(n, Ms):
    """build() of end_of_game.py with the numbers M_0 < M_1 < ... given instead of chosen."""
    s = [F(1, 2 ** (k * k)) for k in range(len(Ms) + 2)]
    breaks, plan = [], []
    for k, M in enumerate(Ms):
        assert M % n == 0 and (k == 0 or M > (2 * n + 1) * Ms[k - 1]), 'a multiple of n above (2n+1) times the one before'
        h = F(1, M)
        v = values_on_grid(M, breaks, s)
        D = play(v, n)
        R = M // n
        d = (n - 1) * s[k] * h
        assert v[M - 2 * n] - v[M - n - 1] == d and v[M - n] - v[M - 1] == d, 'the last two rounds have spread d'
        assert D[R - 2] + D[R - 1] >= d, 'fact (B)'
        rounds_below = 1 if 2 * D[R - 1] >= d else 2
        c = rounds_below * n
        breaks.append(((c + F(1, 3)) * h, (c + F(2, 3)) * h))
        plan.append((k, M, rounds_below))
    return s, breaks, plan


def part_b():
    print('PART B  the second case of the proof: M_0 = 4 n^2 as in end_of_game.py, M_1 = each of the first hundred multiples of n')
    print('        above (2n+1) M_0; the profile with J_0 and J_1 in place, played at M = M_1, exact fractions')
    for n in (2, 3):
        M0 = 4 * n * n
        first = (2 * n + 1) * M0 + 1
        first += -first % n
        second, smallest, shown = 0, {1: None, 2: None}, None
        for M1 in range(first, first + 100 * n, n):
            s, breaks, plan = build_with(n, [M0, M1])
            case = plan[1][2]
            v = values_on_grid(M1, breaks, s)
            assert all(a > b > 0 for a, b in zip(v, v[1:])) and all(v[i] - 2 * v[i + 1] + v[i + 2] >= 0 for i in range(M1 - 2))
            D = play(v, n)
            d = spreads(v, n)
            dprime = (n - 1) * s[2] * F(1, M1)
            assert d[-1] == dprime and (case == 1 or d[-2] == dprime), 'the spread after flattening is d\''
            ratio = D[-1] / d[-1]
            assert ratio >= s[1] / (2 * s[2]) - case >= 2, 'the bound of the proof for this case, and of the theorem'
            second += case == 2
            if smallest[case] is None or ratio < smallest[case][1]:
                smallest[case] = (M1, ratio)
            if case == 2 and shown is None:
                shown = (M1, ratio)
        print(f'  n = {n}   M_1 = {first}, {first + n}, ..., {first + 99 * n}:   second case for {second} of 100;   '
              f'first of them M_1 = {shown[0]} with ratio {float(shown[1]):.3f} = {shown[1].numerator}/{shown[1].denominator};   '
              f'smallest ratio in the first case {float(smallest[1][1]):.3f} (M_1 = {smallest[1][0]}), '
              f'in the second case {float(smallest[2][1]):.3f} (M_1 = {smallest[2][0]});   the theorem asks for at least 2')
    print()


def part_c():
    print('PART C  the computed profile is the function of the theorem cut off after finitely many intervals')
    for n in (2, 3, 4, 5):
        s, breaks, plan = build(n, steps=5, largest_M=14000)
        end = s[len(breaks)]
        assert end.numerator == 1
        print(f'  n = {n}   intervals J_k: {len(breaks)}   largest M: {plan[-1][1]}   slope at the very end: 2^-{end.denominator.bit_length() - 1}'
              f'   (so f\'(1) < 0 for the computed function)')
    print()


def part_d():
    try:
        import mpmath as mp
    except ImportError:
        print('PART D  skipped: the package mpmath is not installed')
        return
    mp.mp.dps = 400
    print('PART D  f(x) = 1 + exp(-a / (1 - x)), 400-digit arithmetic, every number of rounds R from 3 to 61, M = n R')
    for a in (2, 1):
        for n in (2, 3, 5):
            rows = []
            for R in range(3, 62):
                M = n * R
                v = [1 + mp.exp(-mp.mpf(a) * M / (M - i)) for i in range(M)]
                D = play(v, n)
                rows.append((M, D[-1] / (v[M - n] - v[M - 1])))
            down = [(m1, r1, m2, r2) for (m1, r1), (m2, r2) in zip(rows, rows[1:]) if r2 < r1]
            text = f'  a = {a}   n = {n}   ratio at M = {rows[0][0]}: {mp.nstr(rows[0][1], 4)}, at M = {rows[-1][0]}: {mp.nstr(rows[-1][1], 4)}   '
            text += f'it falls from one M to the next in {len(down)} of {len(rows) - 1} steps'
            if down:
                m1, r1, m2, r2 = down[0]
                text += f';   first: {mp.nstr(r1, 4)} at M = {m1} to {mp.nstr(r2, 4)} at M = {m2}'
                m1, r1, m2, r2 = min(down, key=lambda t: t[3] / t[1])
                text += f';   steepest: {mp.nstr(r1, 4)} at M = {m1} to {mp.nstr(r2, 4)} at M = {m2}'
            print(text)
    print()


if __name__ == '__main__':
    print('python', sys.version.split()[0])
    part_a()
    part_b()
    part_c()
    part_d()
    print('done')
