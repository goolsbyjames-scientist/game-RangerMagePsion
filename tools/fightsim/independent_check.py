#!/usr/bin/env python3
"""An independent check of fightsim, written apart from test_fightsim.py.

    . .\\tools\\env.ps1; & $VPY -W ignore tools\\fightsim\\independent_check.py          # about a minute
    . .\\tools\\env.ps1; & $VPY -W ignore tools\\fightsim\\independent_check.py --quick  # a smoke test

Nothing here reuses the author's tests or helpers. Every "EXACT" figure is worked out in
this file from the rule as the book gives it (by hand, by a closed form, or by exhaustive
enumeration over the dice), and only then compared with a large simulated sample. A
simulated figure must land within 4.5 standard errors of the exact one; the standard error
is worked out from the exact distribution, not from the sample.

The rules each check stands on are cited beside it. Results and what was changed because of
them are in INDEPENDENT-CHECK.md beside this file.
"""

import math
import os
import sys
import time
from fractions import Fraction as F
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fightsim as fs  # noqa: E402
from fightsim import Attack, Combatant, Effect, Special, party, play, simulate, worst_round  # noqa: E402

QUICK = "--quick" in sys.argv
N = 20000 if QUICK else 100000          # fights per sampled check
TOL = 4.5                               # standard errors allowed
RESULTS = []


def report(name, exact, got, se, note=""):
    """Record one comparison. se is the standard error of `got` under the exact model."""
    exact, got = float(exact), float(got)
    z = 0.0 if se == 0 else (got - exact) / se
    ok = abs(z) <= TOL if se else abs(got - exact) < 1e-9
    RESULTS.append((name, ok))
    print(f"  [{'ok ' if ok else 'BAD'}] {name}: exact {exact:.5f}, simulated {got:.5f}"
          + (f", z = {z:+.2f}" if se else "") + (f"   {note}" if note else ""))
    return ok


def flag(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"  [{'ok ' if ok else 'BAD'}] {name}" + (f": {detail}" if detail else ""))


def p_hit(thac0, ac, bonus):
    """PHB pp.119-121, from the text: needed = THAC0 - AC; die + bonus >= needed; a natural 20
    always hits, a natural 1 always misses. Counted face by face."""
    need = thac0 - ac
    return F(sum(1 for d in range(1, 21) if d == 20 or (d != 1 and d + bonus >= need)), 20)


def dice(expr_n, sides, plus=0):
    """Exact distribution of n d sides + plus, by enumeration."""
    out = {}
    for faces in product(range(1, sides + 1), repeat=expr_n):
        v = sum(faces) + plus
        out[v] = out.get(v, 0) + F(1, sides ** expr_n)
    return out


def dummy(name="Post", hp=10 ** 6, ac=10, **kw):
    """A target that never attacks and never moves."""
    return Combatant(name, hp=hp, ac=ac, **kw)


def prop_se(p, n):
    return math.sqrt(float(p) * (1 - float(p)) / n)


# =============================================================================================
# 1. Attack rolls
# =============================================================================================

def check_hit_tables():
    print("1. ATTACK ROLL (PHB pp.119-121): hit_chance against a face-by-face count, every case")
    bad = 0
    for thac0 in range(1, 22):
        for ac in range(-10, 11):
            for bonus in range(-8, 13):
                if fs.hit_chance(thac0, ac, bonus) != p_hit(thac0, ac, bonus):
                    bad += 1
    flag("hit_chance over 21 x 21 x 21 cases", bad == 0, f"{bad} disagree")
    # The extremes: a man who needs 25 still hits on a 20; one who needs -3 still misses on a 1.
    flag("needs 25: 1 in 20", fs.hit_chance(20, -5, 0) == F(1, 20))
    flag("needs -3: 19 in 20", fs.hit_chance(5, 10, 2) == F(19, 20))
    # Sampled: one attack a round, 1 point, on a 1-hp post. P(over in round 1) is the hit chance.
    a = Combatant("A", hp=10, thac0=18, attacks=[Attack("x", "1", to_hit=5)])
    rep = simulate([a], [dummy(hp=1, ac=5)], trials=N, seed=11)
    p = p_hit(18, 5, 5)
    report("Rhule's line on AC 5, first-round kill = 13 or better", p, rep.rounds[1] / N, prop_se(p, N))
    print()


# =============================================================================================
# 2. Rates of attack, and dropping a foe
# =============================================================================================

def kill_round_dist(p, dmg, hp, rate, rounds=12):
    """Exact P(the foe of `hp` is down by the end of round r), r = 1..rounds, for one attacker
    hitting with chance p for `dmg` ({value: prob}) at `rate` (PHB p.127: 3/2 is once in the
    first round and twice in the second). Dynamic programme over damage done so far."""
    per_round = {"1": [1] * rounds, "3/2": [1, 2] * (rounds // 2), "2": [2] * rounds}[rate]
    state = {0: F(1)}
    out = []
    for r in range(rounds):
        for _ in range(per_round[r]):
            new = {}
            for done, q in state.items():
                if done >= hp:
                    new[done] = new.get(done, 0) + q
                    continue
                new[done] = new.get(done, 0) + q * (1 - p)
                for v, pv in dmg.items():
                    k = min(hp, done + max(1, v))
                    new[k] = new.get(k, 0) + q * p * pv
            state = new
        out.append(state.get(hp, 0))
    return out


def check_rates_and_kills():
    print("2. RATES OF ATTACK (PHB p.127) AND DROPPING A FOE")
    # 3/2 by round: rounds 1-6 give 1, 2, 1, 2, 1, 2; 5/2 gives 2, 3; 1/2 gives 1, 0.
    flag("3/2 gives 1,2,1,2,1,2", [fs.attacks_this_round("3/2", r) for r in range(1, 7)] == [1, 2, 1, 2, 1, 2])
    flag("5/2 gives 2,3,2,3", [fs.attacks_this_round("5/2", r) for r in range(1, 5)] == [2, 3, 2, 3])
    flag("2 gives 2,2,2", [fs.attacks_this_round("2", r) for r in range(1, 4)] == [2, 2, 2])
    # Damage per round from a 3/2 attacker on a post: p, 2p, p (one point a hit).
    a = Combatant("A", hp=10, thac0=20, attacks=[Attack("x", "1", rate="3/2")])
    rep = simulate([a], [dummy("Post", ac=10)], trials=N // 4, seed=12, watch="Post", max_rounds=3)
    p = p_hit(20, 10, 0)
    for r, k in ((1, 1), (2, 2), (3, 1)):
        m = fs.mean(rep.round_damage[r - 1])
        report(f"3/2 on a post, damage in round {r}", k * p, m, math.sqrt(k * float(p * (1 - p)) / (N // 4)))
    # Rhule's club (+5, 1d6+11, 3/2) on a typical gladiator's AC 5 with exactly 20 hp: two hits
    # always do it (24 or more), one never does (17 at most).
    p = p_hit(18, 5, 5)
    exact = kill_round_dist(p, dice(1, 6, 11), 20, "3/2")
    hero = Combatant("Hero", hp=33, thac0=18, attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2")])
    rep = simulate([hero], [dummy("Glad", hp=20, ac=5)], trials=N, seed=13)
    cum = 0
    for r in (1, 2, 3, 4):
        cum += rep.rounds[r]
        report(f"club drops 20 hp by end of round {r}", exact[r - 1], cum / N, prop_se(exact[r - 1], N))
    flag("by hand: 3p^2(1-p)+p^3 for round 2 = 0.71825", exact[1] == 3 * p * p * (1 - p) + p ** 3,
         f"{float(exact[1]):.5f}")
    # The same club on 3d10+3 hp: the hit points rolled afresh each fight.
    total = [F(0)] * 6
    for hp, php in dice(3, 10, 3).items():
        e = kill_round_dist(p, dice(1, 6, 11), hp, "3/2", rounds=6)
        total = [t + php * x for t, x in zip(total, e)]
    rep = simulate([hero], [dummy("Glad", hp="3d10+3", ac=5)], trials=N, seed=14)
    cum = 0
    for r in (1, 2, 3):
        cum += rep.rounds[r]
        report(f"club drops 3d10+3 by end of round {r}", total[r - 1], cum / N, prop_se(total[r - 1], N))
    # Two on one, no randomness in damage: two attackers, 5 points a hit, 50% each, on 10 hp.
    a = Combatant("A", hp=10, thac0=20, attacks=[Attack("x", "5", to_hit=0)])   # needs 10 on AC 10: 11/20... set AC
    pa = F(1, 2)
    post = dummy("Post", hp=10, ac=9)     # THAC0 20 vs AC 9 needs 11: 10 faces in 20
    assert p_hit(20, 9, 0) == pa
    rep = simulate(party(a, 2), [post], trials=N, seed=15)
    report("two on one, 5 a hit, 10 hp: over in round 1 = 1/4", F(1, 4), rep.rounds[1] / N, prop_se(F(1, 4), N))
    p2 = 1 - F(1, 16) - F(4, 16)
    report("two on one: over by round 2 = 11/16", p2, (rep.rounds[1] + rep.rounds[2]) / N, prop_se(p2, N))
    print()


# =============================================================================================
# 3. Initiative and the duel (PHB p.124: 1d10 a side, low first, a tie is simultaneous)
# =============================================================================================

def check_duel():
    print("3. INITIATIVE (PHB p.124) IN A DUEL: closed form against the simulator")
    # Each man has 1 hp; A hits with pa, B with pb. In a round: A first with chance 45/100,
    # B first 45/100, a tie 10/100 (both strike; both may fall: a draw).
    for pa, pb in ((F(13, 20), F(5, 20)), (F(10, 20), F(10, 20))):
        first = F(45, 100)          # P(A's d10 lower) = 45/100; P(tie) = 10/100
        tie = F(10, 100)
        wa = first * pa + first * (1 - pb) * pa + tie * pa * (1 - pb)
        wb = first * pb + first * (1 - pa) * pb + tie * pb * (1 - pa)
        dr = tie * pa * pb
        tot = wa + wb + dr
        # THAC0 20 against AC 10 needs 10: a bonus of b hits on faces 10-b .. 20, i.e. 11+b of them
        A = Combatant("A", hp=1, ac=10, thac0=20, attacks=[Attack("x", "1", to_hit=int(pa * 20) - 11)])
        B = Combatant("B", hp=1, ac=10, thac0=20, attacks=[Attack("x", "1", to_hit=int(pb * 20) - 11)])
        assert p_hit(20, 10, A.attacks[0].to_hit) == pa and p_hit(20, 10, B.attacks[0].to_hit) == pb
        rep = simulate([A], [B], trials=N, seed=21)
        report(f"duel pa={pa} pb={pb}: A wins", wa / tot, rep.rate("A"), prop_se(wa / tot, N))
        report(f"duel pa={pa} pb={pb}: both fall together", dr / tot, rep.draws / N, prop_se(dr / tot, N))
    # Casting time (PHB p.127, "Spellcasting and Initiative", not an optional rule): the caster
    # adds it to his side's d10. A spell is lost if he is struck before it goes off (PHB p.111).
    # A always hits but on a 1 and goes for the caster; the caster's spell is lost when A's d10
    # is strictly lower than B's d10 + casting time, and A's die is not a 1.
    for s in (0, 4):
        lost = F(sum(1 for a in range(1, 11) for b in range(1, 11) if a < b + s), 100) * F(19, 20)
        hero = Combatant("A", hp=10 ** 6, thac0=1, attacks=[Attack("x", "1", to_hit=30)])
        zap = Effect("zap", fail={"damage": "1"})
        caster = Combatant("Caster", hp=10 ** 6, ac=10, specials=[Special("zap", zap, spell=True, speed=s)])
        rep = simulate([hero], [caster], trials=N // 5, seed=30 + s, watch="A", max_rounds=1)
        report(f"casting time {s}: the spell goes off in round 1", 1 - lost, fs.mean(rep.round_damage[0]),
               prop_se(1 - lost, N // 5))
    print()


# =============================================================================================
# 4. Facing, the shield, Dexterity and the man behind (DMG pp.57-58; PHB p.101)
# =============================================================================================

def ring_expected(defender_ac, dex_ac, shield_two, attackers):
    """Expected hits in one round on a man of front AC `defender_ac` (shield and Dex counted)
    from attackers standing in order: three front, two flank, one rear (DMG p.57). A small
    shield turns "two frontal attacks" (PHB p.101): the first two front blows here. A flank
    blow does not meet a small shield; a rear blow meets neither shield nor Dexterity and is
    +2 (DMG p.58). attackers: list of (thac0, bonus)."""
    zones = ["front", "front", "front", "flank", "flank", "rear"]
    blocks, total = 0, []
    for (thac0, bonus), zone in zip(attackers, zones):
        ac, b = defender_ac, bonus
        if zone == "front":
            if shield_two and blocks >= 2:
                ac += 1
            blocks += 1
        elif zone == "flank":
            ac += 1 if shield_two else 0
        else:
            ac += dex_ac + (1 if shield_two else 0)
            b += 2
        total.append(p_hit(thac0, ac, b))
    return total


def check_facing():
    print("4. FACING (DMG p.57), SHIELD (PHB p.101), DEXTERITY AND THE REAR (DMG p.58)")
    hero = Combatant("Hero", hp=10 ** 6, ac=1, thac0=18, shield="small", dex_ac=4)
    for n in (2, 3, 5, 6, 7):
        foe = Combatant("G", hp=10, ac=5, thac0=18, attacks=[Attack("spear", "1", to_hit=1)])
        ps = ring_expected(1, 4, True, [(18, 1)] * min(n, 6))
        rep = simulate([hero], party(foe, n), trials=N // 5, seed=40 + n, watch="Hero", max_rounds=1)
        var = sum(p * (1 - p) for p in ps)
        report(f"{n} gladiators round him, hits in round 1", sum(ps), fs.mean(rep.round_damage[0]),
               math.sqrt(float(var) / (N // 5)))
    # The sixth man: AC 1 + 4 (Dexterity) + 1 (shield) = 6, at +2: THAC0 18, +1 needs 9.
    flag("the man behind needs 9 (AC 6, +2)", p_hit(18, 6, 3) == F(12, 20))
    # Large attackers take two spaces each (DMG p.57): three half-giants, not four, reach a man;
    # they fill spaces 1-2, 3-4 and 5-6, so the third stands on his flank (no small shield).
    hg = Combatant("HG", hp=40, ac=6, thac0=17, size="L", attacks=[Attack("club", "1")])
    ps = [p_hit(17, 1, 0), p_hit(17, 1, 0), p_hit(17, 2, 0)]
    rep = simulate([hero], party(hg, 4), trials=N // 5, seed=48, watch="Hero", max_rounds=1)
    report("four half-giants (L): three reach him, hits in round 1", sum(ps), fs.mean(rep.round_damage[0]),
           math.sqrt(float(sum(p * (1 - p) for p in ps)) / (N // 5)))
    # The exact worst round agrees with the same hand count (three 3/2 gladiators in round 2:
    # six blows, the first two on the shield, the other four at AC 2).
    g = Combatant("G", hp=20, ac=5, thac0=18, attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2")])
    wr = worst_round(Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4), party(g, 3))
    exact = (2 * p_hit(18, 1, 1) + 4 * p_hit(18, 2, 1)) * F(11, 2)
    flag("worst_round, 3 gladiators, mean = (2 x 25% + 4 x 30%) x 5.5 = 9.35",
         fs.mean(wr) == exact, f"{float(fs.mean(wr)):.4f} against {float(exact):.4f}")
    print()


# =============================================================================================
# 5. Missiles (PHB p.131: medium -2, long -5; Table 45, p.95)
# =============================================================================================

def check_missiles():
    print("5. MISSILES: range bands and rate of fire (PHB pp.95, 131)")
    for gap, mod in ((5, 0), (15, -2), (25, -5)):
        sling = Attack("sling", "1", kind="missile", rate="1", range=(10, 20, 30))
        s = Combatant("Slinger", hp=10, thac0=20, stance="shoot", attacks=[sling])
        post = dummy("Post", ac=5)
        rep = simulate([s], [post], trials=N // 5, seed=50 + gap, distance=gap, watch="Post", max_rounds=1)
        p = p_hit(20, 5, mod)
        report(f"sling at {gap} yd (modifier {mod})", p, fs.mean(rep.round_damage[0]), prop_se(p, N // 5))
    bow = Attack("bow", "1", kind="missile", rate="2", range=(50, 100, 150))
    s = Combatant("Archer", hp=10, thac0=20, stance="shoot", attacks=[bow])
    rep = simulate([s], [dummy("Post", ac=10)], trials=N // 5, seed=56, distance=40, watch="Post", max_rounds=1)
    p = p_hit(20, 10, 0)
    report("short bow, two shots a round at AC 10", 2 * p, fs.mean(rep.round_damage[0]),
           math.sqrt(2 * float(p * (1 - p)) / (N // 5)))
    print()


# =============================================================================================
# 6. Saving throws (PHB pp.134-135)
# =============================================================================================

def check_saves():
    print("6. SAVING THROWS: the die plus modifiers must equal or beat the number (PHB p.134)")
    for tags, bonus in (((), 0), (("poison",), 2)):
        eff = Effect("venom", save="ppd", fail={"damage": "1"}, tags=tags)
        caster = Combatant("Caster", hp=10, specials=[Special("spit", eff, uses=None)])
        victim = dummy("V", saves=(13, 15, 14, 16, 16), save_bonus={"poison": 2})
        rep = simulate([caster], [victim], trials=N // 5, seed=60 + bonus, watch="V", max_rounds=1)
        p_fail = F(sum(1 for d in range(1, 21) if d + bonus < 13), 20)
        report(f"save 13, bonus {bonus}: fails", p_fail, fs.mean(rep.round_damage[0]), prop_se(p_fail, N // 5))
    print()


# =============================================================================================
# 7. Punching (PHB p.129, Table 58; DS-RULES p.25; DS-WW p.29)
# =============================================================================================

TABLE58 = {  # row: (damage, % K.O.), typed here from the page, not copied from the code
    20: (2, 10), 19: (0, 1), 18: (1, 3), 17: (1, 5), 16: (1, 2), 15: (2, 6), 14: (1, 8),
    13: (2, 9), 12: (1, 5), 11: (2, 10), 10: (1, 3), 9: (1, 10), 8: (1, 9), 7: (2, 10),
    6: (2, 8), 5: (1, 3), 4: (2, 5), 3: (2, 12), 2: (2, 15), 1: (0, 2), 0: (2, 25)}


def row(x):
    return TABLE58[max(0, min(20, x))]


def punch_exact(thac0, ac, bonus, str_dmg, adjust_set, shift):
    """Expected damage and K.O. chance of one punch. The roll is d20 + bonus; it hits if it
    reaches THAC0 - AC (a natural 20 always does; a natural 1 is no automatic miss, PHB p.129).
    The gladiator may then move his total by any amount in `adjust_set` (DS-RULES p.25); the
    specialist may then read one row up or down (DS-WW p.29). He takes the most damage, then
    the best K.O. chance among the readings that still hit."""
    need = thac0 - ac
    ed, eko = F(0), F(0)
    global PUNCH_SQ
    PUNCH_SQ = F(0)                     # E[damage^2], for the standard error
    for d in range(1, 21):
        best = None
        for g in adjust_set:
            t = d + bonus + g
            if not (d == 20 or t >= need):
                continue
            for c in range(-shift, shift + 1):
                dm, ko = row(t + c)
                if best is None or (dm, ko) > best:
                    best = (dm, ko)
        if best:
            ed += F(1, 20) * (best[0] + str_dmg)
            PUNCH_SQ += F(1, 20) * (best[0] + str_dmg) ** 2
            eko += F(1, 20) * F(best[1], 100)
    return ed, eko


PUNCH_SQ = F(0)


def punch_se(ed, n):
    return math.sqrt(float(PUNCH_SQ - ed * ed) / n)


def check_punching():
    print("7. PUNCHING: Table 58, the gladiator's 4 points, the specialist's row")
    for ac, adj, shift, label in ((5, (0,), 0, "plain fist +4, Str +9"), (5, (-4, 0, 4), 1, "Rhule: +/-4 and a row"),
                                  (10, (-4, 0, 4), 1, "Rhule on AC 10")):
        fist = Attack("fist", "10", kind="punch", to_hit=5, rate="1", adjust=4 if len(adj) > 1 else 0, shift=shift)
        a = Combatant("Boxer", hp=10, thac0=18, attacks=[fist])
        post = Combatant("Post", hp=10 ** 6, ac=ac, immune=("ko",))      # no stun to change round 2
        rep = simulate([a], [post], trials=N // 5, seed=70 + ac + shift, watch="Post", max_rounds=1)
        ed, _ = punch_exact(18, ac, 5, 10, adj, shift)
        report(f"{label}, damage of one punch", ed, fs.mean(rep.round_damage[0]), punch_se(ed, N // 5))
    # The reading of "up to 4" (any shift from -4 to +4) is worth this much more:
    exact4, _ = punch_exact(18, 5, 5, 10, (-4, 0, 4), 1)
    upto4, _ = punch_exact(18, 5, 5, 10, tuple(range(-4, 5)), 1)
    print(f"       note: 'exactly 4 or none' gives {float(exact4):.3f} a punch; 'any amount up to 4' "
          f"gives {float(upto4):.3f}")
    # Natural 1 is no automatic miss for a punch: a man who needs 1 or less hits on every face.
    fist = Attack("fist", "0", kind="punch", to_hit=10)
    a = Combatant("Boxer", hp=10, thac0=10, attacks=[fist])
    rep = simulate([a], [Combatant("Post", hp=10 ** 6, ac=10, immune=("ko",))], trials=4000, seed=79,
                   watch="Post", max_rounds=1)
    ed, _ = punch_exact(10, 10, 10, 0, (0,), 0)
    report("a punch that cannot miss (a 1 hits too)", ed, fs.mean(rep.round_damage[0]), punch_se(ed, 4000))
    print()


# =============================================================================================
# 8. Overbearing (PHB pp.129-130)
# =============================================================================================

def check_overbearing():
    print("8. OVERBEARING: one roll for the group, the weakest man's number, +1 a man (PHB pp.129-130)")
    men = [Combatant(f"M{t}", hp=10, thac0=t, attacks=[Attack("rush", kind="overbear")]) for t in (20, 19, 18)]
    target = Combatant("T", hp=10 ** 6, ac=1)        # unarmed: no blow before the rush
    # weakest THAC0 20 against AC 1 needs 19; two extra men: 17. p = 4/20.
    p = F(4, 20)
    rep = simulate(men, [target], trials=N, seed=81)
    report("pulled down then pinned: over in round 2 = p^2", p * p, rep.rounds[2] / N, prop_se(p * p, N))
    report("over in round 3 = (1-p) p^2", (1 - p) * p * p, rep.rounds[3] / N, prop_se((1 - p) * p * p, N))
    # A Large man alone: +4 for size. THAC0 17 against AC 1: needs 16, then 12 -> 9/20.
    hg = Combatant("HG", hp=40, thac0=17, size="L", attacks=[Attack("rush", kind="overbear")])
    rep = simulate([hg], [target], trials=N, seed=82)
    p = F(9, 20)
    report("a half-giant alone, +4 for size: over in round 2", p * p, rep.rounds[2] / N, prop_se(p * p, N))
    print()


# =============================================================================================
# 9. Death's Door (DS-RULES p.71) and massive damage (PHB p.141)
# =============================================================================================

def check_deaths_door():
    print("9. HOVERING ON DEATH'S DOOR (DS-RULES p.71)")
    hero = Combatant("Hero", hp=3, ac=10, thac0=20)
    foe = Combatant("Foe", hp=10, thac0=0, attacks=[Attack("x", "7", to_hit=20)])   # always hits for 7
    log = play([hero], [foe], seed=1, deaths_door=True, watch="Hero")
    flag("down at -4, the fight ends with him dying", any("dying, -4" in line for line in log), log[-2])
    rep = simulate([hero], [foe], trials=200, seed=2, deaths_door=True, watch="Hero")
    flag("fate: dying, untended (alone)", rep.fate.get("dying, untended", 0) == 200, str(dict(rep.fate)))
    rep = simulate([hero], [foe], trials=200, seed=2, deaths_door=False, watch="Hero")
    flag("without the rule: dead at 0", rep.fate.get("dead", 0) == 200, str(dict(rep.fate)))
    print()


# =============================================================================================
# 10. Shooters with no room, and the shooters_close switch
# =============================================================================================

def check_shooters():
    print("10. SHOOTERS: a man with a bow and no room to close shoots; shooters_close")
    bow = Attack("bow", "1", kind="missile", rate="2", range=(50, 100, 150))
    knife = Attack("knife", "1")
    archer = Combatant("Archer", hp=10, thac0=20, attacks=[knife, bow])
    post = Combatant("Post", hp=10 ** 6, ac=10)
    log = play(party(archer, 7), [post], seed=1, max_rounds=1)
    flag("seven men round one: the seventh shoots instead of standing idle",
         any(line.startswith("Archer 7 bow") for line in log), next((l for l in log if "Archer 7" in l), "silent"))
    shooter = Combatant("Archer", hp=10, thac0=20, stance="shoot", attacks=[knife, bow])
    walker = Combatant("Walker", hp=10 ** 6, ac=10, attacks=[Attack("club", "0")])
    for close, word in ((False, "bow"), (True, "knife")):
        log = play([walker], party(shooter, 2), seed=1, max_rounds=1, shooters_close=close)
        flag(f"shooters_close={close}: the second archer uses his {word} at a man on his spot",
             any(line.startswith(f"Archer 2 {word}") for line in log))
    print()


# =============================================================================================
# 11. Use: two fights set up from the README and the books alone
# =============================================================================================

def rhule_from_sheet(**kw):
    """Rhule, typed here from PLAYER/character/freed-mul-gladiator.md, not from profiles.py:
    33 hp; AC 1 = hide 6, small shield 1, Dex 18 (4); THAC0 18; club +5 (Str 21 +4, spec. +1),
    1d6+11 / 1d3+11 (Str +9, spec. +2), 3/2 (PHB Table 35), speed 4; saves 13/15/14/16/16
    (PHB Table 60, warrior 3), +2 against poison (Con 21); regenerates 1 hp in 5 turns (50
    rounds); Armor Optimization 16 (Dex 18 - 2) for -1 AC."""
    spec = dict(name="Rhule", hp=33, ac=1, thac0=18, shield="small", dex_ac=4, mv=12,
                saves=(13, 15, 14, 16, 16), save_bonus={"poison": 2, "mental": 4, "dodge": 4},
                regen=(1, 50), ac_check=(16, 1),
                attacks=[Attack("club", "1d6+11", damage_large="1d3+11", to_hit=5, rate="3/2", speed=4)])
    spec.update(kw)
    return Combatant(**spec)


def check_use():
    print("11. USE: Rhule against two half-giant guards and a templar; against six gith with slings")
    # Profile cross-check: the campaign's profile against the sheet as typed above.
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "campaigns",
                                        "athas-freed-mul", "GM-ONLY", "research", "sim"))
        import profiles as P
        mine, theirs = rhule_from_sheet(), P.rhule()
        same = all(getattr(mine, f) == getattr(theirs, f) for f in
                   ("hp", "ac", "thac0", "shield", "dex_ac", "mv", "saves", "regen", "ac_check"))
        a, b = mine.attacks[0], theirs.attacks[0]
        same = same and (a.damage, a.damage_large, a.to_hit, a.rate, a.speed) == \
            (b.damage, b.damage_large, b.to_hit, b.rate, b.speed)
        flag("profiles.rhule() matches the sheet line by line", same)
    except ImportError:
        print("  (campaign profiles not found: skipped)")
    camp = dict(deaths_door=True, watch="Rhule", initiative="side")
    n = 4000 if QUICK else 20000
    # Half-giant guard, DS-IT-NIB p.33 (by eye): F3, AC 6, MV 15, 3d8+12, THAC0 17, stone club 1d6+4.
    # +2 to hit for the Strength the table leaves out of THAC0 (18/76-90 for +4 damage, PHB p.19).
    # Size L here (two spaces each); DS-MC2 prints H -- an open question.
    guard = Combatant("Guard", hp="3d8+12", ac=6, thac0=17, mv=15, size="L", saves=(13, 15, 14, 16, 16),
                      attacks=[Attack("stone club", "1d6+4", damage_large="1d3+4", to_hit=2, speed=4)])
    # Templar-wife, T3 (DS-MON-DM sheet-9): AC 9, 20 hp, THAC0 20, bone khopesh 2d4-1 at -1.
    # One spell: light at his eyes (PHB p.255; casting time 4): save against spell or blinded,
    # -4 to hit and 4 worse on AC for the fight.
    light = Effect("light", save="spell", fail={"hinder": {"to_hit": -4, "ac": 4}})
    templar = Combatant("Templar", hp=20, ac=9, thac0=20, saves=(10, 14, 13, 16, 15), leader=True,
                        attacks=[Attack("bone khopesh", "2d4-1", damage_large="1d6-1", to_hit=-1, speed=9)],
                        specials=[Special("light", light, spell=True, speed=4)])
    plain = Combatant("Templar", hp=20, ac=9, thac0=20, saves=(10, 14, 13, 16, 15), leader=True,
                      attacks=templar.attacks)
    for label, foes, opts in (("two guards", party(guard, 2), {}),
                              ("two guards, templar without the spell", party(guard, 2) + [plain], {}),
                              ("two guards, templar with light", party(guard, 2) + [templar], {}),
                              ("the same, he goes for the templar first", party(guard, 2) + [templar],
                               {"tactics": ("leader", "focus")}),
                              ("the same, guards at 0 (the other reading)", [replace_hit(g, -2) for g in party(guard, 2)]
                               + [templar], {"tactics": ("leader", "focus")})):
        rep = simulate([rhule_from_sheet()], foes, trials=n, seed=91, **camp, **opts)
        print(f"     {label:45s} he wins {100 * rep.rate('A'):5.1f}% (+/- {100 * rep.margin('A'):.1f}); "
              f"hp left {fs.mean(rep.hp_left[0]):4.1f}; down by round 3 {100 * rep.down_rate(3):4.1f}%")
    # Gith of the Blackspines, DS-IT-NIB p.33: AC 6, MV 10, 3d8, THAC0 17, obsidian-headed spear
    # 1d6-1 (no penalty to hit; -2 is an open reading, see INDEPENDENT-CHECK.md); sling with sling
    # stones, used normally on Athas (DS-RULES p.51): 1d4, rate 1, 40/80/160 yd (PHB p.95, by eye).
    sling = Attack("sling", "1d4", damage_large="1d4", kind="missile", rate="1", range=(40, 80, 160))
    spear = Attack("obsidian-headed spear", "1d6-1", damage_large="1d8-1", speed=6)
    weak = Attack("obsidian-headed spear", "1d6-1", damage_large="1d8-1", to_hit=-2, speed=6)
    for label, kw, opts, arm in (
            ("they close, slinging at half rate (fire_on_approach)", dict(fire_on_approach=True), {}, spear),
            ("the same, spear at -2 (the open reading)", dict(fire_on_approach=True), {}, weak),
            ("they close without slinging", {}, {}, spear),
            ("they stand and sling (stance='shoot')", dict(stance="shoot"), {}, spear),
            ("they stand and sling, then draw spears (shooters_close)", dict(stance="shoot"),
             {"shooters_close": True}, spear)):
        gith = Combatant("Gith", hp="3d8", ac=6, thac0=17, mv=10, saves=(13, 15, 14, 16, 16),
                         attacks=[arm, sling], **kw)
        rep = simulate([rhule_from_sheet()], party(gith, 6), trials=n, seed=92, distance=60, **camp, **opts)
        print(f"     {label:56s} he wins {100 * rep.rate('A'):5.1f}%; damage rounds 1-3 "
              + ", ".join(f"{fs.mean(c):.1f}" for c in rep.round_damage) + f"; hp left {fs.mean(rep.hp_left[0]):.1f}")
    print()


def replace_hit(c, bonus):
    from dataclasses import replace
    return replace(c, attacks=[replace(a, to_hit=a.to_hit + bonus) for a in c.attacks])


# =============================================================================================
# 12. Determinism and speed
# =============================================================================================

def check_speed():
    print("12. DETERMINISM AND SPEED")
    hero = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4, ac_check=(16, 1),
                     attacks=[Attack("club", "1d6+11", damage_large="1d3+11", to_hit=5, rate="3/2", speed=4)])
    g = Combatant("G", hp="3d10+3", ac=5, thac0=18, attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2")])
    t0 = time.perf_counter()
    r1 = simulate([hero], party(g, 6), trials=10000, seed=7, watch="Hero", deaths_door=True)
    dt = time.perf_counter() - t0
    r2 = simulate([hero], party(g, 6), trials=10000, seed=7, watch="Hero", deaths_door=True)
    flag("10,000 six-on-one fights", dt < 30, f"{dt:.1f} s")
    flag("same seed, same report", r1.to_dict() == r2.to_dict())
    print()


def main():
    t0 = time.perf_counter()
    for check in (check_hit_tables, check_rates_and_kills, check_duel, check_facing, check_missiles,
                  check_saves, check_punching, check_overbearing, check_deaths_door, check_shooters,
                  check_use, check_speed):
        check()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS)} checks, {len(bad)} failed, {time.perf_counter() - t0:.0f} s")
    for n in bad:
        print("   FAILED:", n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
