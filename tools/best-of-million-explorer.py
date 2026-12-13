#!/usr/bin/env python3
"""Best-of-a-million for one build: a half-elf ranger (explorer) / thief /
psionicist (tribal). Rules for "best" are fixed here, before rolling.

ABILITIES: 1,000,000 sets of 4d4+4 in order (DS-RULES p.2), half-elf
+1 Dex, -1 Con (DS-RULES p.3). A set fits only if, adjusted, it meets:
  ranger Str 13, Dex 13, Con 14, Wis 14 (PHB p.35)
  psionicist Con 11, Int 12, Wis 15 (DS-RULES p.21)
  thief Dex 9 (PHB p.35); Explorer kit Int 12 (PHBR11)
Fitting sets rank by: classes earning +10% XP (rules.md s.1: all primes 16+;
ranger Str/Dex/Wis, psionicist Con/Wis, thief Dex), then adjusted total,
then the lowest score; ties to the earliest set.

WILD TALENT (tribal kit, DS-WW p.28): 1,000,000 rolls on DS-WW Tables I-VII
(table code shared with athas-best-of-million.py). At most three extra powers
including prerequisites. Results rank by: Time Travel obtainable within that
cap (it brings teleport and time shift: three powers), then how it came
(free choice of any science > free choice of a psychoportation science >
Time Travel rolled), then fewest other powers spent; ties to the earliest.

Usage: python3 tools/best-of-million-explorer.py [seed] [N]
"""
import random, sys, pathlib

seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000

# Borrow the wild-talent tables and roller from the general tool, without its main loop.
src = (pathlib.Path(__file__).parent / "athas-best-of-million.py").read_text(encoding="utf-8")
src = src.split("def wt_score")[0]
ns = {"__name__": "wt"}
saved = sys.argv; sys.argv = ["x"]; exec(src, ns); sys.argv = saved
R = random.Random(seed)
ns["R"] = R            # the tables' dice now draw from this seed
d = lambda n: R.randint(1, n)

MIN = {"Str": 13, "Dex": 13, "Con": 14, "Int": 12, "Wis": 15}
NAMES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]

def adjust(ab):
    s = dict(zip(NAMES, ab)); s["Dex"] += 1; s["Con"] -= 1; return s

def bonus_classes(s):
    n = 0
    n += all(s[k] >= 16 for k in ("Str", "Dex", "Wis"))  # ranger
    n += all(s[k] >= 16 for k in ("Con", "Wis"))         # psionicist
    n += s["Dex"] >= 16                                   # thief
    return n

TT_OK_COMPANIONS = {"Teleport", "Time Shift*", "choose: any Psychoportation devotion"}
def tt_score(powers):
    names = [n for _, n in powers]
    how = 0
    if "CHOOSE-SCI:ANY" in names: how, src_name = 3, "CHOOSE-SCI:ANY"
    elif "CHOOSE-SCI:Psychoportation" in names: how, src_name = 2, "CHOOSE-SCI:Psychoportation"
    elif "Time Travel*" in names: how, src_name = 1, "Time Travel*"
    else: return (0, 0, 0)
    others = list(names); others.remove(src_name)
    if any(o not in TT_OK_COMPANIONS for o in others):
        return (0, 0, 0)       # another power already spends the cap
    return (1, how, -len(others))

best, best_key, n_fit, totals = None, None, 0, {}
wt_best, wt_key, wt_log, wt_i, tt_count = None, None, None, None, 0
for i in range(N):
    ab = [d(4) + d(4) + d(4) + d(4) + 4 for _ in range(6)]
    s = adjust(ab)
    if all(s[k] >= v for k, v in MIN.items()):
        n_fit += 1
        k = (bonus_classes(s), sum(s.values()), min(s.values()))
        totals[k] = totals.get(k, 0) + 1
        if best_key is None or k > best_key:
            best, best_key, best_i, best_raw = s, k, i, ab
    p, log = ns["wild_talent"]()
    k2 = tt_score(p)
    tt_count += k2[0]
    if wt_key is None or k2 > wt_key:
        wt_best, wt_key, wt_log, wt_i = p, k2, log, i

print(f"seed {seed}, {N:,} sets and {N:,} wild talents")
print(f"sets fitting the build: {n_fit:,}")
print(f"best set #{best_i:,}: rolled {best_raw} -> half-elf {best}")
print(f"  +10% classes {best_key[0]}, total {best_key[1]}, lowest {best_key[2]}, sets this good: {totals[best_key]}")
print(f"wild talents giving Time Travel within the cap: {tt_count:,}")
print(f"best wild talent #{wt_i:,}: {wt_best} key {wt_key}")
print("  rolls:", " | ".join(wt_log))
