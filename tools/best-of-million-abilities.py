#!/usr/bin/env python3
"""Ability scores only, second roll (James, 11 Dec 2026): best of 1,000,000
sets of 4d4+4 in order (DS-RULES p.2) for a half-elf (+1 Dex, -1 Con)
ranger (Explorer) / thief / psionicist (Tribal). Rule fixed before rolling:

A set fits only if, adjusted, it meets ranger Str 13 Dex 13 Con 14 Wis 14,
psionicist Con 11 Int 12 Wis 15, thief Dex 9, Explorer Int 12.
Fitting sets rank by: classes earning +10% XP (all primes 16+), then the
total of Str+Dex+Con+Int+Wis (Charisma left out, as James asked), then
Strength, then Charisma; ties to the earliest set.

--total (third roll, James, 11 Dec 2026): rank instead by +10% classes, then
the total of all six (Charisma counts), then the lowest score, then Strength;
and report more winners: the same ranking among sets with Str 19+ and Str 20.

Usage: python3 tools/best-of-million-abilities.py [--total] [seed] [N]
"""
import random, sys

TOTAL = "--total" in sys.argv
sys.argv = [a for a in sys.argv if a != "--total"]

seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000
R = random.Random(seed)
NAMES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]
MIN = {"Str": 13, "Dex": 13, "Con": 14, "Int": 12, "Wis": 15}

rows, n_fit = [], 0
for i in range(N):
    ab = [sum(R.randint(1, 4) for _ in range(4)) + 4 for _ in range(6)]
    s = dict(zip(NAMES, ab)); s["Dex"] += 1; s["Con"] -= 1
    if not all(s[k] >= v for k, v in MIN.items()):
        continue
    n_fit += 1
    bonus = (all(s[k] >= 16 for k in ("Str", "Dex", "Wis"))
             + all(s[k] >= 16 for k in ("Con", "Wis")) + (s["Dex"] >= 16))
    if TOTAL:
        key = (bonus, sum(s.values()), min(s.values()), s["Str"], -i)
    else:
        key = (bonus, sum(s.values()) - s["Cha"], s["Str"], s["Cha"], -i)
    rows.append((key, i, ab, s))

rows.sort(reverse=True)
print(f"seed {seed}, {N:,} sets; {n_fit:,} fit the build")
def show(title, rs):
    print(title)
    print("rank  set        rolled               half-elf: Str Dex Con Int Wis Cha  " + ("total" if TOTAL else "no-Cha") + "  +10%")
    for r, (key, i, ab, s) in enumerate(rs[:8], 1):
        print(f"{r:>4}  #{i:<9,} {str(ab):<20} " + " ".join(f"{s[k]:>3}" for k in NAMES)
              + f"   {key[1]:>5}  {key[0]}")
show("Best:", rows)
if TOTAL:
    show("Best with Str 19+:", [r for r in rows if r[3]["Str"] >= 19])
    show("Best with Str 20:", [r for r in rows if r[3]["Str"] >= 20])
