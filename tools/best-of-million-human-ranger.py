#!/usr/bin/env python3
"""Best-of-a-million ability scores for Athas Human's character (James,
12 Dec 2026): a human ranger with the Explorer kit. The rule for "best" is
fixed here, before rolling.

ROLL: 1,000,000 sets of 4d4+4 in order, Str Dex Con Int Wis Cha (DS-RULES p.2).

HUMAN +2 (rules.md s.9): James adds +2 to one ability of his choice after the
roll, never above 20. The script does not choose it; it only asks whether
some placement of it would make the set fit.

A set FITS if some single +2 placement makes it meet ranger Str 13, Dex 13,
Con 14, Wis 14 (PHB p.35) and Explorer Int 12 (PHBR11).

Fitting sets RANK by:
  1. +10% XP possible (rules.md s.1): some single +2 placement that fits
     also puts all the ranger's primes, Str Dex Wis, at 16+;
  2. the total of all six scores as rolled;
  3. the lowest score;
  4. Strength.
Ties go to the earliest set.

Usage: python tools/best-of-million-human-ranger.py [seed] [N]
"""
import random, sys

seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000
R = random.Random(seed)
NAMES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]
MIN = {"Str": 13, "Dex": 13, "Con": 14, "Int": 12, "Wis": 14}
PRIMES = ["Str", "Dex", "Wis"]


def placements(ab):
    """Every set the +2 could make: one per ability, capped at 20."""
    for i in range(6):
        b = list(ab)
        b[i] = min(20, b[i] + 2)
        yield dict(zip(NAMES, b))


def fits(s):
    return all(s[k] >= v for k, v in MIN.items())


def bonus(s):
    return all(s[k] >= 16 for k in PRIMES)


best, best_key, best_i, n_fit = None, None, None, 0
for i in range(N):
    ab = [sum(R.randint(1, 4) for _ in range(4)) + 4 for _ in range(6)]
    ok = [s for s in placements(ab) if fits(s)]
    if not ok:
        continue
    n_fit += 1
    key = (any(bonus(s) for s in ok), sum(ab), min(ab), ab[0])
    if best_key is None or key > best_key:   # strict >: ties keep the earliest
        best, best_key, best_i = ab, key, i

print(f"seed {seed}, {N:,} sets, {n_fit:,} fit a human ranger (Explorer)")
print("Winner, as rolled:", "  ".join(f"{k} {v}" for k, v in zip(NAMES, best)),
      f"| total {sum(best)} | set #{best_i + 1:,}")
print("+10% XP possible:", "yes" if best_key[0] else "no")
