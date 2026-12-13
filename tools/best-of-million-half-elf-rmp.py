#!/usr/bin/env python3
"""Best-of-a-million ability scores for Ranger Mage Psion's character (James,
13 Dec 2026): Savia, a half-elf ranger/preserver/psionicist. The rule for
"best" is fixed here, before rolling.

ROLL: 1,000,000 sets of 4d4+4 in order, Str Dex Con Int Wis Cha (DS-RULES p.2).

HALF-ELF (DS-RULES pp.3-4): the rolled scores must meet the racial minimums
(Str 5, Dex 8, Con 5, Int 5, Wis 5, Cha 5; 4d4+4 always does), then +1 Dex,
-1 Con.

A set FITS if the adjusted scores meet all three classes:
  ranger Str 13, Dex 13, Con 14, Wis 14 (PHB p.35);
  preserver Int 9 (DS-RULES p.27);
  psionicist Con 11, Int 12, Wis 15 (DS-RULES p.37; PHBR5).

Fitting sets RANK by, on the adjusted scores:
  1. how many of the three classes earn +10% XP (table rules s.1: all its
     prime requisites 16+): ranger Str Dex Wis; preserver Int; psionicist
     Con Wis;
  2. the total of all six;
  3. the lowest score;
  4. Constitution (hit points split across three classes).
Ties go to the earliest set.

Usage: python tools/best-of-million-half-elf-rmp.py [seed] [N] [min_str]

min_str (optional) also lists the top 15 fitting sets with at least that
Strength, ranked by the same rule. James chose from that list with 19
(13 Dec 2026): same seed, same million sets, no new roll.
"""
import random, sys

seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000
MIN_STR = int(sys.argv[3]) if len(sys.argv) > 3 else None
R = random.Random(seed)
NAMES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]
RACE_MIN = {"Str": 5, "Dex": 8, "Con": 5, "Int": 5, "Wis": 5, "Cha": 5}
ADJ = {"Dex": +1, "Con": -1}
MIN = {"Str": 13, "Dex": 13, "Con": 14, "Int": 12, "Wis": 15}
PRIMES = {"ranger": ["Str", "Dex", "Wis"], "preserver": ["Int"], "psionicist": ["Con", "Wis"]}

best, best_key, best_i, n_fit = None, None, None, 0
strong = []   # fitting sets with Str >= MIN_STR, when asked for
for i in range(N):
    ab = [sum(R.randint(1, 4) for _ in range(4)) + 4 for _ in range(6)]
    rolled = dict(zip(NAMES, ab))
    if any(rolled[k] < v for k, v in RACE_MIN.items()):
        continue
    s = {k: rolled[k] + ADJ.get(k, 0) for k in NAMES}
    if any(s[k] < v for k, v in MIN.items()):
        continue
    n_fit += 1
    bonus = sum(all(s[p] >= 16 for p in ps) for ps in PRIMES.values())
    key = (bonus, sum(s.values()), min(s.values()), s["Con"])
    if MIN_STR is not None and s["Str"] >= MIN_STR:
        strong.append((key, i, ab, s))
    if best_key is None or key > best_key:   # strict >: ties keep the earliest
        best, best_key, best_i = (ab, s), key, i

ab, s = best
print(f"seed {seed}, {N:,} sets, {n_fit:,} fit a half-elf ranger/preserver/psionicist")
print("Winner, as rolled:   ", "  ".join(f"{k} {v}" for k, v in zip(NAMES, ab)), f"| set #{best_i + 1:,}")
print("Half-elf (+1 Dex, -1 Con):", "  ".join(f"{k} {s[k]}" for k in NAMES), f"| total {sum(s.values())}")
print("Classes with +10% XP:", ", ".join(c for c, ps in PRIMES.items() if all(s[p] >= 16 for p in ps)) or "none")

if MIN_STR is not None:
    print(f"\n{len(strong):,} fitting sets have Str {MIN_STR}+; the best 15 by the same rule:")
    strong.sort(key=lambda t: (t[0], -t[1]), reverse=True)
    for key, i, ab, s in strong[:15]:
        print(f"  #{i + 1:>9,}  as rolled " + " ".join(str(v) for v in ab) + "  adjusted "
              + "  ".join(f"{k} {s[k]}" for k in NAMES) + f" | total {sum(s.values())}")
