#!/usr/bin/env python3
"""Tests for fightsim.py.

Run from the project root:

    . .\\tools\\env.ps1; & $VPY -W ignore tools\\fightsim\\test_fightsim.py

Three kinds of test:

  * ARITHMETIC -- the helper functions and the rule tables against values worked by hand
    or typed a second time from the printed page;
  * EXACT -- the simulator against exact probability on cases small enough to work out
    (one attacker and one defender, a fixed order of blows, one saving throw ...). The
    exact figure is computed here, independently of the simulator's own code, and the
    simulated figure has to land within 4.5 standard errors of it. With the seeds fixed
    the tests always give the same verdict;
  * DETERMINISM -- the same seed gives the same report, whatever was run before.

Standard library only (unittest).
"""

import json
import math
import os
import sys
import tempfile
import unittest
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fightsim as fs
from fightsim import Attack, Combatant, Effect, Special, party, simulate, play

N = 20000        # fights per simulated test
K = 4.5          # standard errors allowed between simulation and exact arithmetic

# Table 58 (PHB p.129), typed a second time from the page image, as {modified roll: (damage, % K.O.)}.
# 0 stands for "less than 1" and 20 for "20+".
T58 = {20: (2, 10), 19: (0, 1), 18: (1, 3), 17: (1, 5), 16: (1, 2), 15: (2, 6), 14: (1, 8),
       13: (2, 9), 12: (1, 5), 11: (2, 10), 10: (1, 3), 9: (1, 10), 8: (1, 9), 7: (2, 10),
       6: (2, 8), 5: (1, 3), 4: (2, 5), 3: (2, 12), 2: (2, 15), 1: (0, 2), 0: (2, 25)}


# ---- exact arithmetic used as the yardstick (written here, not borrowed from fightsim) ---------

def p_hit(need, natural_1_misses=True):
    """Chance that 1d20 reaches `need`; a 20 always hits, a 1 always misses (PHB p.121)."""
    good = 0
    for die in range(1, 21):
        if die == 20 or (die >= need and not (natural_1_misses and die == 1)):
            good += 1
    return F(good, 20)


def dice(n, sides, plus=0, floor=None):
    """Exact distribution of n dice plus a constant, as {total: probability}."""
    dist = {plus: F(1)}
    for _ in range(n):
        new = {}
        for total, p in dist.items():
            for face in range(1, sides + 1):
                new[total + face] = new.get(total + face, 0) + p / sides
        dist = new
    if floor is not None:
        out = {}
        for total, p in dist.items():
            out[max(floor, total)] = out.get(max(floor, total), 0) + p
        dist = out
    return dist


def blow(p, dmg):
    """One attack: nothing with chance 1-p, else its damage."""
    out = {0: 1 - p}
    for v, q in dmg.items():
        out[v] = out.get(v, 0) + p * q
    return out


def add(d1, d2):
    out = {}
    for a, p in d1.items():
        for b, q in d2.items():
            out[a + b] = out.get(a + b, 0) + p * q
    return out


def avg(dist):
    return sum(v * p for v, p in dist.items())


def sd(dist):
    m = avg(dist)
    return math.sqrt(float(sum(v * v * p for v, p in dist.items()) - m * m))


def dead_by_round(p, dmg, hp, pattern, rounds):
    """Exact chance a target with `hp` hit points is dead by the end of each round, against an
    attacker who hits with chance p for `dmg` and makes pattern[0], pattern[1] ... attacks in
    successive rounds. hp may be a number or a {hp: probability} distribution."""
    if not isinstance(hp, dict):
        hp = {hp: F(1)}
    out = [F(0)] * rounds
    for h, ph in hp.items():
        state = {0: F(1)}                       # damage done so far (below h) -> probability
        dead = F(0)
        for r in range(rounds):
            for _ in range(pattern[r % len(pattern)]):
                new = {}
                for done, q in state.items():
                    new[done] = new.get(done, 0) + q * (1 - p)
                    for v, pv in dmg.items():
                        if done + v >= h:
                            dead += q * p * pv
                        else:
                            new[done + v] = new.get(done + v, 0) + q * p * pv
                state = new
            out[r] += ph * dead
    return out


class Base(unittest.TestCase):
    def near(self, seen, exact, n=N, spread=None, what=""):
        """`seen` is an average over n fights; `exact` what arithmetic says it should be."""
        exact = float(exact)
        if spread is None:                      # a proportion
            spread = math.sqrt(max(exact * (1 - exact), 0.0))
        tol = K * spread / math.sqrt(n) + 1e-9
        self.assertLessEqual(abs(seen - exact), tol,
                             f"{what}: simulated {seen:.4f}, exact {exact:.4f}, allowed +/- {tol:.4f}")


# =================================================================================================
# ARITHMETIC
# =================================================================================================

class Arithmetic(Base):
    def test_hit_chance(self):
        # THAC0 18, +5, against AC 5: needs 8, thirteen faces in twenty
        self.assertEqual(fs.hit_chance(18, 5, 5), F(13, 20))
        self.assertEqual(fs.hit_chance(18, 1, 1), F(5, 20))        # needs 16
        self.assertEqual(fs.hit_chance(20, -10), F(1, 20))         # needs 30: only a natural 20
        self.assertEqual(fs.hit_chance(5, 10, 5), F(19, 20))       # needs -10: a natural 1 still misses
        self.assertEqual(fs.hit_chance(5, 10, 5, natural_1_misses=False), F(1))
        for thac0 in range(0, 21):
            for ac in range(-10, 11):
                for bonus in (-4, 0, 5):
                    self.assertEqual(fs.hit_chance(thac0, ac, bonus), p_hit(thac0 - bonus - ac))

    def test_attacks_per_round(self):
        seq = lambda rate: [fs.attacks_this_round(rate, r) for r in range(1, 7)]
        self.assertEqual(seq("1"), [1, 1, 1, 1, 1, 1])
        self.assertEqual(seq("3/2"), [1, 2, 1, 2, 1, 2])    # PHB p.127: once in the first round, twice in the second
        self.assertEqual(seq("2"), [2, 2, 2, 2, 2, 2])
        self.assertEqual(seq("2/1"), [2, 2, 2, 2, 2, 2])
        self.assertEqual(seq("5/2"), [2, 3, 2, 3, 2, 3])    # PHB p.127: twice, then three times
        self.assertEqual(seq("3"), [3, 3, 3, 3, 3, 3])
        self.assertEqual(seq("1/2"), [1, 0, 1, 0, 1, 0])    # DRAFT: a crossbow starts loaded

    def test_dice(self):
        self.assertEqual(fs.dice_mean("1d6+2"), F(11, 2))
        self.assertEqual(fs.dice_mean("3d10+3"), F(39, 2))
        self.assertEqual(fs.dice_mean("2d4-1"), 4)
        self.assertEqual(fs.dice_dist("2d4-1"), dice(2, 4, -1))
        self.assertEqual(fs.dice_dist("1d6+11"), dice(1, 6, 11))
        self.assertEqual(fs.dice_dist("7"), {7: 1})
        self.assertEqual(fs.dice_dist("d8"), dice(1, 8))
        for bad in ("", "1d", "two", "1d6+", "3x4"):
            with self.assertRaises(ValueError):
                fs.dice_dist(bad)

    def test_table_58_matches_a_second_transcription(self):
        self.assertEqual(len(fs.PUNCH), 21)
        for row in range(21):
            self.assertEqual(fs.PUNCH[row], T58[row], f"Table 58 row {row}")
        self.assertEqual(sum(d for d, _ in fs.PUNCH), 29)       # column totals, added on the page
        self.assertEqual(sum(k for _, k in fs.PUNCH), 161)

    def test_spaces_and_zones(self):
        # DMG p.57: equal size one space; one size larger two; two or more sizes larger four
        self.assertEqual(fs.spaces_taken("M", "M"), 1)
        self.assertEqual(fs.spaces_taken("L", "M"), 2)
        self.assertEqual(fs.spaces_taken("H", "M"), 4)
        self.assertEqual(fs.spaces_taken("G", "M"), 4)
        self.assertEqual(fs.spaces_taken("M", "S"), 2)
        self.assertEqual(fs.spaces_taken("S", "M"), 1)
        self.assertEqual(fs.ZONES, ("front", "front", "front", "flank", "flank", "rear"))

    def test_armor_class_by_direction(self):
        man = Combatant("Man", hp=10, ac=1, shield="small", dex_ac=4)       # hide 6, small shield, Dex 18
        self.assertEqual(fs.armor_class(man, "front", True), 1)
        self.assertEqual(fs.armor_class(man, "front", False), 2)            # past the two attacks it covers
        self.assertEqual(fs.armor_class(man, "flank", True), 2)             # a small shield is frontal only
        self.assertEqual(fs.armor_class(man, "rear", True), 6)              # no shield, no Dexterity
        self.assertEqual(fs.armor_class(man, "front", True, no_dex=True), 5)
        med = Combatant("Med", hp=10, ac=1, shield="medium", dex_ac=4)
        self.assertEqual(fs.armor_class(med, "flank", True), 1)             # "any frontal or flank attacks"
        self.assertEqual(fs.armor_class(med, "rear", True), 6)
        body = Combatant("Body", hp=10, ac=4, shield="body")
        self.assertEqual(fs.armor_class(body, "front", True, missile=True), 3)   # 2 against missiles
        self.assertEqual(fs.armor_class(body, "front", True), 4)
        bare = Combatant("Bare", hp=10, ac=6, dex_ac=4)
        self.assertEqual(fs.armor_class(bare, "flank"), 6)
        self.assertEqual(fs.armor_class(bare, "rear"), 10)

    def test_worst_round_is_exact(self):
        # Six men (THAC0 20, 1 point a hit) round a man of AC 1 with a small shield and Dex 18:
        # two blows meet the shield (need 19), three do not (need 18), one is at his back
        # (AC 6 and +2: need 12).  0.10 + 0.10 + 3 x 0.15 + 0.45 = 1.10
        man = Combatant("Man", hp=33, ac=1, shield="small", dex_ac=4)
        foe = Combatant("Foe", hp=5, thac0=20, attacks=[Attack("club", "1")])
        dist = fs.worst_round(man, party(foe, 6))
        self.assertEqual(fs.mean(dist), F(11, 10))
        self.assertEqual(sum(dist.values()), 1)
        self.assertEqual(max(dist), 6)
        self.assertEqual(fs.worst_round(man, party(foe, 9)), dist)          # no more than six can reach him
        self.assertEqual(fs.chance_at_least(dist, 6), F(1, 10) ** 2 * F(3, 20) ** 3 * F(9, 20))
        self.assertEqual(fs.mean(fs.worst_round(replace_(man, spaces=5), party(foe, 6))), F(13, 20))
        self.assertEqual(fs.mean(fs.worst_round(replace_(man, spaces=2), party(foe, 6))), F(2, 10))
        self.assertEqual(fs.mean(fs.worst_round(replace_(man, shield="medium"), party(foe, 6))), F(19, 20))
        self.assertEqual(fs.mean(fs.worst_round(replace_(man, shield="buckler"), party(foe, 6))), F(23, 20))
        # Large attackers fill two spaces each: only three reach him, and the third is on his flank
        big = Combatant("Big", hp=5, thac0=20, size="L", attacks=[Attack("club", "1")])
        self.assertEqual(fs.mean(fs.worst_round(man, party(big, 4))), F(7, 20))
        # 3/2 attackers in their two-attack round. By the attack: the shield meets the first two
        # blows of six. By the attacker: all four blows of the first two men.
        two = Combatant("Two", hp=5, thac0=20, attacks=[Attack("club", "1", rate="3/2")])
        self.assertEqual(fs.mean(fs.worst_round(man, party(two, 3), rnd=2)), 2 * F(1, 10) + 4 * F(3, 20))
        self.assertEqual(fs.mean(fs.worst_round(man, party(two, 3), rnd=2, shield_per="attacker")),
                         4 * F(1, 10) + 2 * F(3, 20))
        self.assertEqual(fs.mean(fs.worst_round(man, party(two, 3), rnd=1)), 2 * F(1, 10) + F(3, 20))
        # damage dice, the Large-target line and the one-point minimum
        ogre = Combatant("Ogre", hp=30, ac=5, size="L")
        spear = Combatant("Spear", hp=5, thac0=18, attacks=[Attack("spear", "1d6", damage_large="1d8", to_hit=1)])
        self.assertEqual(fs.mean(fs.worst_round(ogre, [spear])), F(9, 20) * F(9, 2))
        weak = Combatant("Weak", hp=5, thac0=20, attacks=[Attack("twig", "1d4-3")])
        self.assertEqual(fs.mean(fs.worst_round(Combatant("T", hp=5, ac=10), [weak])), F(11, 20))


def replace_(spec, **changes):
    from dataclasses import replace
    return replace(spec, **changes)


# =================================================================================================
# EXACT -- one attacker, one defender
# =================================================================================================

class OneOnOne(Base):
    def test_chance_to_hit_and_rounds_to_kill_one_hit_point(self):
        # THAC0 20 against AC 5 needs 15: 30%. The target has 1 hit point and cannot fight back,
        # so the round it dies in is geometric: P(round k) = 0.7^(k-1) x 0.3.
        a = Combatant("A", hp=1, thac0=20, attacks=[Attack("w", "1")])
        t = Combatant("T", hp=1, ac=5)
        rep = simulate([a], [t], trials=N, seed=11)
        self.assertEqual(rep.wins, [N, 0])
        for k in range(1, 9):
            self.near(rep.rounds[k] / N, 0.7 ** (k - 1) * 0.3, what=f"killed in round {k}")
        self.near(fs.mean(rep.rounds), 1 / 0.3, spread=math.sqrt(0.7) / 0.3, what="mean rounds")

    def test_natural_20_always_hits_and_natural_1_always_misses(self):
        t = Combatant("T", hp=1, ac=-10)
        hopeless = Combatant("A", hp=1, thac0=20, attacks=[Attack("w", "1", to_hit=-5)])     # needs 35
        rep = simulate([hopeless], [t], trials=N, seed=12, max_rounds=1)
        self.near(rep.rate("A"), 0.05, what="needs 35")
        sure = Combatant("A", hp=1, thac0=0, attacks=[Attack("w", "1", to_hit=10)])          # needs 0
        rep = simulate([sure], [t], trials=N, seed=13, max_rounds=1)
        self.near(rep.rate("A"), 0.95, what="needs 0")

    def test_expected_damage(self):
        # 1d6+2 at 45% (THAC0 18, +1, against AC 5 needs 12): 0.45 x 5.5 = 2.475 a round
        a = Combatant("A", hp=10, thac0=18, attacks=[Attack("spear", "1d6+2", to_hit=1)])
        t = Combatant("T", hp=10 ** 6, ac=5)
        rep = simulate([a], [t], trials=N, seed=14, watch="T", max_rounds=3)
        exact = blow(p_hit(12), dice(1, 6, 2))
        self.assertEqual(avg(exact), F(99, 40))
        for r in range(3):
            self.near(fs.mean(rep.round_damage[r]), avg(exact), spread=sd(exact), what=f"damage in round {r + 1}")
        for v in range(3, 9):       # and the whole distribution, value by value
            self.near(rep.round_damage[0][v] / N, exact[v], what=f"P(damage = {v})")

    def test_damage_against_large_targets_and_the_minimum_of_one(self):
        spear = [Attack("spear", "1d6+1", damage_large="1d8+1", to_hit=2)]
        a = Combatant("A", hp=10, thac0=18, attacks=spear)
        for size, dmg in (("M", dice(1, 6, 1)), ("L", dice(1, 8, 1)), ("H", dice(1, 8, 1)), ("S", dice(1, 6, 1))):
            t = Combatant("T", hp=10 ** 6, ac=6, size=size)
            rep = simulate([a], [t], trials=N, seed=15, watch="T", max_rounds=1)
            exact = blow(p_hit(18 - 2 - 6), dmg)
            self.near(fs.mean(rep.round_damage[0]), avg(exact), spread=sd(exact), what=f"size {size}")
        weak = Combatant("A", hp=10, thac0=20, attacks=[Attack("twig", "1d4-3")])
        rep = simulate([weak], [Combatant("T", hp=10 ** 6, ac=10)], trials=N, seed=16, watch="T", max_rounds=1)
        self.assertEqual(set(rep.round_damage[0]), {0, 1})      # PHB p.139: never less than 1 on a hit
        self.near(rep.round_damage[0][1] / N, 11 / 20, what="1d4-3 does 1")

    def test_exact_distribution_of_rounds_to_kill(self):
        # 3/2 attacks, 50% to hit, 1d6+11, against 20 hit points: two hits are always needed.
        a = Combatant("A", hp=10, thac0=20, attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2")])
        t = Combatant("T", hp=20, ac=4)                         # needs 20 - 5 - 4 = 11
        rep = simulate([a], [t], trials=N, seed=17)
        exact = dead_by_round(p_hit(11), dice(1, 6, 11), 20, (1, 2), 12)
        self.assertEqual(exact[0], 0)                           # one attack in round 1 cannot do it
        self.assertEqual(exact[1], F(1, 2))                     # three attacks by round 2: at least two hits
        run = 0
        for r in range(1, 9):
            run += rep.rounds[r]
            self.near(run / N, exact[r - 1], what=f"dead by round {r}")

    def test_rounds_to_drop_a_rolled_hit_point_total(self):
        # The same attacker at 65% against 3d10+3 hit points rolled afresh each fight.
        a = Combatant("A", hp=10, thac0=18, attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2")])
        t = Combatant("T", hp="3d10+3", ac=5)
        rep = simulate([a], [t], trials=N, seed=18)
        exact = dead_by_round(p_hit(8), dice(1, 6, 11), dice(3, 10, 3), (1, 2), 40)
        mean_rounds = sum((r + 1) * (exact[r] - (exact[r - 1] if r else 0)) for r in range(40))
        self.assertAlmostEqual(float(exact[-1]), 1.0, places=9)
        self.near(fs.mean(rep.rounds), mean_rounds, spread=1.2, what="mean rounds to drop him")
        run = 0
        for r in range(1, 7):
            run += rep.rounds[r]
            self.near(run / N, exact[r - 1], what=f"down by round {r}")

    def test_two_a_round_and_five_in_two(self):
        t = Combatant("T", hp=10 ** 6, ac=10)
        for rate, pattern in (("2", (2, 2, 2)), ("5/2", (2, 3, 2)), ("2/1", (2, 2, 2)), ("1/2", (1, 0, 1))):
            a = Combatant("A", hp=10, thac0=20, attacks=[Attack("w", "1", rate=rate)])
            rep = simulate([a], [t], trials=N, seed=19, watch="T", max_rounds=3)
            one = blow(p_hit(10), {1: F(1)})
            for r in range(3):
                exact = {0: F(1)}
                for _ in range(pattern[r]):
                    exact = add(exact, one)
                self.near(fs.mean(rep.round_damage[r]), avg(exact), spread=sd(exact) + 1e-9,
                          what=f"rate {rate}, round {r + 1}")

    def test_a_creature_with_several_attacks(self):
        # claw/claw/bite: 1d3, 1d3, 1d10 at THAC0 15 against AC 4 (needs 11)
        beast = Combatant("Beast", hp=30, thac0=15, attacks=[
            Attack("claw", "1d3", kind="natural", count=2), Attack("bite", "1d10", kind="natural")])
        t = Combatant("T", hp=10 ** 6, ac=4)
        rep = simulate([beast], [t], trials=N, seed=20, watch="T", max_rounds=2)
        p = p_hit(11)
        exact = add(add(blow(p, dice(1, 3)), blow(p, dice(1, 3))), blow(p, dice(1, 10)))
        self.assertEqual(avg(exact), p * (2 + 2 + F(11, 2)))
        for r in range(2):
            self.near(fs.mean(rep.round_damage[r]), avg(exact), spread=sd(exact), what="claw/claw/bite")
        self.near(rep.round_damage[0][0] / N, (1 - p) ** 3, what="all three miss")


# =================================================================================================
# EXACT -- who strikes first
# =================================================================================================

class StrikeOrder(Base):
    """Two men, one hit point each, one point a hit: the first to land a blow wins.
    A hits with chance p, B with chance q. PHB pp.124-127."""

    def duel(self, p_need, q_need, a_rate="1", b_rate="1", **opt):
        a = Combatant("A", hp=1, ac=10, thac0=p_need + 10, attacks=[Attack("w", "1", rate=a_rate)])
        b = Combatant("B", hp=1, ac=10, thac0=q_need + 10, attacks=[Attack("w", "1", rate=b_rate)])
        return simulate([a], [b], trials=N, **opt)

    def test_fixed_order(self):
        p = q = F(1, 2)                                         # both need 11
        rep = self.duel(11, 11, seed=21, initiative="a")
        self.near(rep.rate("A"), p / (1 - (1 - p) * (1 - q)), what="A always first")        # 2/3
        self.assertEqual(rep.draws, 0)
        rep = self.duel(11, 11, seed=22, initiative="b")
        self.near(rep.rate("A"), (1 - q) * p / (1 - (1 - p) * (1 - q)), what="B always first")   # 1/3

    def test_simultaneous_blows_both_land(self):
        p, q = F(1, 2), F(7, 20)                                # A needs 11, B needs 14
        rep = self.duel(11, 14, seed=23, initiative="simultaneous")
        go_on = (1 - p) * (1 - q)
        self.near(rep.rate("A"), p * (1 - q) / (1 - go_on), what="A alone lands")
        self.near(rep.rate("B"), q * (1 - p) / (1 - go_on), what="B alone lands")
        self.near(rep.draws / N, p * q / (1 - go_on), what="both land")

    def test_alternation(self):
        p, q = F(1, 2), F(7, 20)
        rep = self.duel(11, 14, seed=24, initiative="alternate")
        s = (1 - p) * (1 - q)
        # odd rounds A then B, even rounds B then A
        a_wins = (p + s * (1 - q) * p) / (1 - s * s)
        self.near(rep.rate("A"), a_wins, what="A first in odd rounds")
        self.assertEqual(rep.draws, 0)

    def test_side_initiative_with_ties(self):
        # 1d10 a side: A first 45%, B first 45%, tied (simultaneous) 10% -- PHB p.124
        p, q = F(1, 2), F(7, 20)
        rep = self.duel(11, 14, seed=25, initiative="side")
        first, tie = F(45, 100), F(10, 100)
        a = first * p + first * (1 - q) * p + tie * p * (1 - q)
        b = first * (1 - p) * q + first * q + tie * q * (1 - p)
        both = tie * p * q
        self.near(rep.rate("A"), a / (a + b + both), what="A wins")
        self.near(rep.rate("B"), b / (a + b + both), what="B wins")
        self.near(rep.draws / N, both / (a + b + both), what="both down")

    def test_second_attack_comes_after_everyone_elses_first(self):
        # PHB p.126: A attacks twice a round, B once. With A first the order is A, B, A.
        p = q = F(1, 2)
        rep = self.duel(11, 11, a_rate="2", seed=26, initiative="a")
        a = p + (1 - p) * (1 - q) * p
        b = (1 - p) * q
        self.near(rep.rate("A"), a / (a + b), what="A, B, A")           # 5/7; A, A, B would give 6/7
        rep = self.duel(11, 11, a_rate="2", seed=27, initiative="b")    # B, A, A
        b = q
        a = (1 - q) * (p + (1 - p) * p)
        self.near(rep.rate("A"), a / (a + b), what="B, A, A")           # 3/7

    def test_both_with_two_attacks(self):
        # PHB p.127: first attacks in initiative order, then second attacks in the same order.
        p = q = F(1, 2)
        rep = self.duel(11, 11, a_rate="2", b_rate="2", seed=28, initiative="a")    # A, B, A, B
        s = (1 - p) * (1 - q)
        a = p + s * p
        b = (1 - p) * q + s * (1 - p) * q
        self.near(rep.rate("A"), a / (a + b), what="A, B, A, B")        # 2/3

    def test_weapon_speed_decides_group_initiative(self):
        # Optional group initiative (PHB p.125): one die a side, each adds his weapon speed.
        # A's weapon has speed 2, B's speed 7. A strikes first when dA + 2 < dB + 7, i.e.
        # dA - dB < 5; together when dA - dB = 5; after when dA - dB > 5.
        first = F(sum(1 for x in range(1, 11) for y in range(1, 11) if x - y < 5), 100)
        tie = F(sum(1 for x in range(1, 11) for y in range(1, 11) if x - y == 5), 100)
        last = 1 - first - tie
        self.assertEqual((first, tie, last), (F(85, 100), F(5, 100), F(10, 100)))
        p = q = F(1, 2)
        a = Combatant("A", hp=1, thac0=21, attacks=[Attack("dagger", "1", speed=2)])
        b = Combatant("B", hp=1, thac0=21, attacks=[Attack("halberd", "1", speed=7)])
        rep = simulate([a], [b], trials=N, seed=29, initiative="group")
        wa = first * p + last * (1 - q) * p + tie * p * (1 - q)
        wb = first * (1 - p) * q + last * q + tie * q * (1 - p)
        both = tie * p * q
        self.near(rep.rate("A"), wa / (wa + wb + both), what="the quicker weapon")
        self.near(rep.draws / N, both / (wa + wb + both), what="both down")
        # a natural attack takes its modifier from size: Large +6 against a speed-2 dagger
        big = Combatant("B", hp=1, thac0=21, size="L", attacks=[Attack("claw", "1", kind="natural")])
        rep2 = simulate([a], [big], trials=N, seed=30, initiative="group")
        first = F(sum(1 for x in range(1, 11) for y in range(1, 11) if x + 2 < y + 6), 100)
        tie = F(sum(1 for x in range(1, 11) for y in range(1, 11) if x + 2 == y + 6), 100)
        last = 1 - first - tie
        wa = first * p + last * (1 - q) * p + tie * p * (1 - q)
        wb = first * (1 - p) * q + last * q + tie * q * (1 - p)
        self.near(rep2.rate("A"), wa / (wa + wb + tie * p * q), what="dagger against Large claws")

    def test_individual_initiative(self):
        # each rolls his own d10; equal speeds: first 45%, tie 10%
        a = Combatant("A", hp=1, thac0=21, attacks=[Attack("w", "1", speed=4)])
        b = Combatant("B", hp=1, thac0=21, attacks=[Attack("w", "1", speed=4)])
        rep = simulate([a], [b], trials=N, seed=31, initiative="individual")
        p = q = F(1, 2)
        first, tie = F(45, 100), F(10, 100)
        wa = first * p + first * (1 - q) * p + tie * p * (1 - q)
        both = tie * p * q
        self.near(rep.rate("A"), wa / (2 * wa + both), what="individual initiative")

    def test_a_symmetrical_fight_is_even(self):
        man = Combatant("Man", hp="2d8", ac=5, thac0=18, attacks=[Attack("sword", "1d8")])
        rep = simulate(party(man, 3, "Red"), party(man, 3, "Blue"), trials=6000, seed=32)
        diff = rep.rate("A") - rep.rate("B")
        self.assertLess(abs(diff), K * math.sqrt(2 * 0.25 / 6000))


# =================================================================================================
# EXACT -- many against one: spaces, shield, rear
# =================================================================================================

class Surrounded(Base):
    MAN = dict(hp=10 ** 6, ac=1, shield="small", dex_ac=4)
    FOE = Combatant("Foe", hp=5, thac0=20, attacks=[Attack("club", "1")])

    def round_one(self, man, foes, seed, **opt):
        rep = simulate(foes, [man], trials=N, seed=seed, watch=man.name, max_rounds=1, **opt)
        return fs.mean(rep.round_damage[0])

    def test_six_round_one_man(self):
        man = Combatant("Man", **self.MAN)
        need = {"shielded": 19, "front": 18, "flank": 18, "rear": 12}       # rear: AC 6 and +2 to hit
        exact = {0: F(1)}
        for where in ("shielded", "shielded", "front", "flank", "flank", "rear"):
            exact = add(exact, blow(p_hit(need[where]), {1: F(1)}))
        self.assertEqual(avg(exact), F(11, 10))
        self.near(self.round_one(man, party(self.FOE, 6), 41), avg(exact), spread=sd(exact), what="six on one")
        self.near(self.round_one(man, party(self.FOE, 8), 42), avg(exact), spread=sd(exact), what="eight: two cannot reach")
        # five or fewer: nobody has his back
        five = add(add(blow(F(1, 10), {1: F(1)}), blow(F(1, 10), {1: F(1)})), {0: F(1)})
        for _ in range(3):
            five = add(five, blow(F(3, 20), {1: F(1)}))
        self.near(self.round_one(man, party(self.FOE, 5), 43), avg(five), spread=sd(five), what="five on one")

    def test_a_wall_at_his_back(self):
        man = Combatant("Man", spaces=5, **self.MAN)
        self.near(self.round_one(man, party(self.FOE, 6), 44), 0.65, spread=0.75, what="no rear space")
        man = Combatant("Man", spaces=3, **self.MAN)
        self.near(self.round_one(man, party(self.FOE, 6), 45), 0.35, spread=0.56, what="a doorway")

    def test_shield_sizes(self):
        for shield, exact in (("medium", 0.95), ("buckler", 1.15), ("body", 0.95), (None, 1.20)):
            spec = dict(self.MAN, shield=shield)
            if shield is None:
                spec["ac"] = 2
            man = Combatant("Man", **spec)
            self.near(self.round_one(man, party(self.FOE, 6), 46), exact, spread=0.95, what=f"shield {shield}")

    def test_large_attackers_take_two_spaces(self):
        man = Combatant("Man", **self.MAN)
        big = Combatant("Big", hp=5, thac0=20, size="L", attacks=[Attack("club", "1")])
        self.near(self.round_one(man, party(big, 5), 47), 0.35, spread=0.56, what="three Large attackers")
        huge = Combatant("Huge", hp=5, thac0=20, size="H", attacks=[Attack("club", "1")])
        self.near(self.round_one(man, party(huge, 3), 48), 0.10, spread=0.30, what="one Huge attacker (four spaces)")

    def test_shield_by_attack_or_by_attacker(self):
        man = Combatant("Man", **self.MAN)
        two = Combatant("Two", hp=5, thac0=20, attacks=[Attack("club", "1", rate="2")])
        self.near(self.round_one(man, party(two, 3), 49), 2 * 0.10 + 4 * 0.15, spread=0.85, what="by attack")
        self.near(self.round_one(man, party(two, 3), 50, shield_per="attacker"), 4 * 0.10 + 2 * 0.15,
                  spread=0.8, what="by attacker")

    def test_simulation_agrees_with_worst_round(self):
        man = Combatant("Man", hp=10 ** 6, ac=1, shield="small", dex_ac=4)
        mixed = party(Combatant("Brute", hp=9, thac0=17, size="L", attacks=[Attack("club", "1d6+4")]), 2) + \
            party(Combatant("Knife", hp=4, thac0=20, attacks=[Attack("knife", "1d4-1", rate="2")]), 3)
        exact = fs.worst_round(man, mixed, rnd=1)
        rep = simulate(mixed, [man], trials=N, seed=51, watch="Man", max_rounds=1)
        self.near(fs.mean(rep.round_damage[0]), fs.mean(exact), spread=sd(exact), what="mixed attackers")
        for v in (0, 1, 5, 10):
            self.near(rep.round_damage[0][v] / N, exact.get(v, 0), what=f"P(damage = {v})")

    def test_armor_check_at_the_start(self):
        # a check of 16 (80%) makes his AC one better for the fight: 0.8 x 5% + 0.2 x 10%
        man = Combatant("Man", hp=10 ** 6, ac=1, ac_check=(16, 1))
        self.near(self.round_one(man, [self.FOE], 52), 0.8 * 0.05 + 0.2 * 0.10, what="armor check")
        man = Combatant("Man", hp=10 ** 6, ac=1, ac_check=(20, 1))          # a 20 always fails
        self.near(self.round_one(man, [self.FOE], 53), 0.95 * 0.05 + 0.05 * 0.10, what="a 20 fails")


# =================================================================================================
# EXACT -- saving throws and effects
# =================================================================================================

class Effects(Base):
    SAVES = (13, 15, 14, 16, 16)        # warrior 3-4, PHB Table 60

    def caster(self, effect, **special):
        return Combatant("Caster", hp=10, specials=[Special("spell", effect, **special)])

    def test_damage_and_half_damage(self):
        # save against spell 16: fails on 1-15 (75%). 10 points, half if saved.
        fire = Effect("fire", save="spell", fail={"damage": "10"}, made={"half": True})
        t = Combatant("T", hp=10 ** 6, saves=self.SAVES)
        rep = simulate([self.caster(fire)], [t], trials=N, seed=61, watch="T", max_rounds=2)
        self.near(rep.round_damage[0][10] / N, 0.75, what="failed save")
        self.near(rep.round_damage[0][5] / N, 0.25, what="made save")
        self.assertEqual(set(rep.round_damage[1]), {0})         # one use only

    def test_save_modifiers_bonuses_and_immunity(self):
        t = Combatant("T", hp=10 ** 6, saves=self.SAVES, save_bonus={"mental": 4}, immune=("sleep",))
        hard = Effect("hold", save="spell", save_mod=-2, fail={"damage": "1"})                # fails on 1-17
        rep = simulate([self.caster(hard)], [t], trials=N, seed=62, watch="T", max_rounds=1)
        self.near(fs.mean(rep.round_damage[0]), 0.85, what="save at -2")
        mind = Effect("fear", save="spell", fail={"damage": "1"}, tags=("mental",))            # +4: fails on 1-11
        rep = simulate([self.caster(mind)], [t], trials=N, seed=63, watch="T", max_rounds=1)
        self.near(fs.mean(rep.round_damage[0]), 0.55, what="save at +4")
        for effect in (Effect("sleep", fail={"damage": "1"}), Effect("x", fail={"damage": "1"}, tags=("sleep",))):
            rep = simulate([self.caster(effect)], [t], trials=500, seed=64, watch="T", max_rounds=1)
            self.assertEqual(set(rep.round_damage[0]), {0})
        poison = Effect("venom", save="ppd", fail={"dead": True}, tags=("poison",))
        hardy = Combatant("T", hp=10, saves=self.SAVES, save_bonus={"poison": 2})               # needs 11 on the die
        rep = simulate([self.caster(poison)], [hardy], trials=N, seed=65, max_rounds=1)
        self.near(rep.rate("A"), 0.50, what="death on a failed poison save")

    def test_out_of_the_fight(self):
        sleep = Effect("sleep", fail={"out": "5"})              # no save
        t = Combatant("T", hp=30, attacks=[Attack("w", "1d8")])
        rep = simulate([self.caster(sleep)], [t], trials=300, seed=66, watch="T", initiative="a")
        self.assertEqual(rep.wins, [300, 0])                    # a lone sleeper has lost (PHB p.120)
        self.assertEqual(set(rep.rounds), {1})
        self.assertEqual(rep.down_by, [300, 300, 300])
        self.assertEqual(dict(rep.fate), {"helpless": 300})
        # with a companion still up the fight goes on, and the sleeper is hit automatically
        hitter = Combatant("Hitter", hp=10, thac0=20, attacks=[Attack("w", "1", to_hit=-30)])
        guard = Combatant("Guard", hp=10 ** 6)
        rep = simulate([self.caster(sleep), hitter], [t, guard], trials=300, seed=67, watch="T",
                       initiative="a", max_rounds=3)
        self.assertEqual(set(rep.round_damage[1]), {1})         # needs 50 on the die, and still hits
        self.assertEqual(set(rep.round_damage[2]), {1})

    def test_stun_and_hinder(self):
        # stunned: cannot act, and is hit at +4 (PHB p.120, Table 51)
        stun = Effect("stun", fail={"stun": "3"})
        hitter = Combatant("Hitter", hp=10, thac0=20, attacks=[Attack("w", "1")])
        t = Combatant("T", hp=10 ** 6, ac=5, attacks=[Attack("w", "1000", to_hit=30)])
        rep = simulate([self.caster(stun), hitter], [t], trials=N, seed=68, watch="T",
                       initiative="a", max_rounds=3, tactics="focus")
        self.assertEqual(rep.wins[1], 0)                        # he never gets to use that weapon
        for r in range(3):
            self.near(fs.mean(rep.round_damage[r]), 0.5, what="+4 to hit a stunned man")      # needs 15 - 4
        # blinded: -4 to hit and 4 worse on Armor Class, for the rest of the fight
        blind = Effect("light", save="spell", fail={"hinder": {"to_hit": -4, "ac": 4}})
        t = Combatant("T", hp=10 ** 6, ac=5, thac0=20, saves=self.SAVES, attacks=[Attack("w", "1")])
        foe = Combatant("Caster", hp=10 ** 6, ac=10, thac0=20, attacks=[Attack("w", "1")],
                        specials=[Special("light", blind)])
        rep = simulate([foe], [t], trials=N, seed=69, watch="T", initiative="a", max_rounds=3)
        # round 1 is the spell; from round 2 he is hit on 15 if he saved, 11 if he did not
        self.near(fs.mean(rep.round_damage[1]), 0.25 * 0.30 + 0.75 * 0.50, what="blinded man's AC")
        rep = simulate([foe], [t], trials=N, seed=70, watch="Caster", initiative="a", max_rounds=3)
        # and he hits AC 10 on 10 if he saved, 14 if he did not
        self.near(fs.mean(rep.round_damage[1]), 0.25 * 0.55 + 0.75 * 0.35, what="blinded man's attacks")

    def test_poison_on_a_hit_with_onset_and_a_second_save(self):
        # a sting: 1 point, then save against poison or 20 more; those who fail save again or
        # are helpless four rounds later
        para = Effect("paralysis", save="ppd", fail={"out": "100"}, delay="4")
        venom = Effect("venom", save="ppd", fail={"damage": "20", "then": para}, tags=("poison",))
        bee = Combatant("Bee", hp=10 ** 6, thac0=10, attacks=[Attack("sting", "1", kind="natural", effect=venom)])
        t = Combatant("T", hp=10 ** 6, ac=10, saves=self.SAVES)
        rep = simulate([bee], [t], trials=N, seed=71, watch="T", max_rounds=1)
        hit, fail = 0.95, 0.60                                  # needs 0; save 13 fails on 1-12
        self.near(rep.round_damage[0][21] / N, hit * fail, what="stung and poisoned")
        self.near(rep.round_damage[0][1] / N, hit * (1 - fail), what="stung, save made")
        # one sting only, then nothing: paralysis arrives in round 5 for those who failed twice
        once = Combatant("Bee", hp=10 ** 6, specials=[Special("sting", venom)])
        rep = simulate([once], [t], trials=N, seed=72, watch="T", max_rounds=6)
        self.near(rep.rate("A"), fail * fail, what="paralyzed in the end")
        self.assertEqual(set(r for r in rep.rounds if r < 6), {5})

    def test_spell_lost_when_the_caster_is_struck_first(self):
        # PHB p.111. The swordsman goes first and needs 10 against the caster's AC 10 -- the
        # caster's own AC is 6, but 4 of it is Dexterity, which he loses while casting.
        death = Effect("death", fail={"dead": True})
        mage = Combatant("Mage", hp=10 ** 6, ac=6, dex_ac=4, specials=[Special("spell", death, spell=True)])
        sword = Combatant("Sword", hp=10, thac0=20, attacks=[Attack("sword", "1")])
        rep = simulate([sword], [mage], trials=N, seed=73, initiative="a", max_rounds=2)
        self.near(rep.rate("B"), 0.45, what="spell survives")
        self.assertEqual(rep.wins[0], 0)
        rep = simulate([sword], [mage], trials=N, seed=74, initiative="b", max_rounds=2)
        self.assertEqual(rep.wins[1], N)                        # cast before anyone could strike

    def test_contest_then_effect(self):
        # The hook for a telepath on an open mind: score 16, two successes (contact, then the
        # power), then the effect. Done by the end of round 2 at 0.8 x 0.8 = 64%; the round it
        # lands is negative binomial.
        crush = Effect("power", fail={"dead": True})
        psi = Combatant("Psi", hp=10, specials=[Special("power", crush, check=16, needs=2)])
        t = Combatant("T", hp=30)
        rep = simulate([psi], [t], trials=N, seed=75)
        for k in range(2, 7):
            self.near(rep.rounds[k] / N, (k - 1) * 0.8 ** 2 * 0.2 ** (k - 2), what=f"power lands in round {k}")
        self.assertEqual(rep.rounds[1], 0)
        sure = Combatant("Psi", hp=10, specials=[Special("power", crush, check=20)])     # a 20 always fails
        rep = simulate([sure], [t], trials=N, seed=76, max_rounds=1)
        self.near(rep.rate("A"), 0.95, what="score 20")
        dim = Combatant("Psi", hp=10, specials=[Special("power", crush, check=-3)])      # a 1 always succeeds
        rep = simulate([dim], [t], trials=N, seed=176, max_rounds=1)
        self.near(rep.rate("A"), 0.05, what="score -3")
        # with no limit on uses it lands again on every later success
        ache = Effect("ache", fail={"damage": "1"})
        psi = Combatant("Psi", hp=10, specials=[Special("ache", ache, check=10, uses=None)])
        rep = simulate([psi], [Combatant("T", hp=10 ** 6)], trials=N, seed=77, watch="T", max_rounds=3)
        for r in range(3):
            self.near(fs.mean(rep.round_damage[r]), 0.5, what="repeating power")

    def test_area_effect_and_massive_damage(self):
        breath = Effect("breath", save="breath", fail={"damage": "6d6"}, made={"half": True})
        dragon = Combatant("Dragon", hp=100, specials=[Special("breath", breath, targets="all")])
        men = party(Combatant("Man", hp=10 ** 6, saves=self.SAVES), 3)
        rep = simulate([dragon], men, trials=4000, seed=78, watch="Man 3", max_rounds=1)
        self.near(fs.mean(rep.round_damage[0]), 0.75 * 21 + 0.25 * 10.25, n=4000, spread=7.5, what="breath on the third man")
        # PHB p.141: 50 points from one attack is a save against death (13: dies on 1-12)
        blast = Effect("blast", fail={"damage": "50"})
        t = Combatant("T", hp=200, saves=self.SAVES)
        rep = simulate([self.caster(blast)], [t], trials=N, seed=79, max_rounds=1)
        self.near(rep.rate("A"), 0.60, what="massive damage")
        rep = simulate([self.caster(blast)], [t], trials=500, seed=80, max_rounds=1, massive_damage=False)
        self.assertEqual(rep.wins[0], 0)


# =================================================================================================
# EXACT -- punching and overbearing
# =================================================================================================

def best_row(die, bonus, need, adjust, shift, prefer="damage", natural_20=True):
    """What the rules give a puncher who rolled `die`: None for a miss, else (damage, % K.O.)."""
    best = None
    for g in {adjust, 0, -adjust}:
        if not (die + bonus + g >= need or (natural_20 and die == 20)):
            continue
        row = max(0, min(20, die + bonus + g))
        for c in range(-shift, shift + 1):
            dmg, ko = T58[max(0, min(20, row + c))]
            key = (dmg, ko) if prefer == "damage" else (ko, dmg)
            if best is None or key > best[0]:
                best = (key, dmg, ko)
    return None if best is None else best[1:]


class Unarmed(Base):
    def test_punching_table(self):
        # THAC0 20 against AC 10 needs 10: rolls 10 to 20 land, on rows 10 to 20+.
        puncher = Combatant("P", hp=10, thac0=20, attacks=[Attack("fist", kind="punch")])
        t = Combatant("T", hp=10 ** 6, ac=10)
        rep = simulate([puncher], [t], trials=N, seed=81, watch="T", max_rounds=1)
        exact = {}
        for die in range(1, 21):
            dmg = T58[die][0] if die >= 10 else 0
            exact[dmg] = exact.get(dmg, 0) + F(1, 20)
        self.assertEqual(avg(exact), F(14, 20))
        self.near(fs.mean(rep.round_damage[0]), avg(exact), spread=sd(exact), what="punch damage")
        for v in (0, 1, 2):
            self.near(rep.round_damage[0][v] / N, exact[v], what=f"P({v} points)")

    def test_strength_bonus_and_no_automatic_miss(self):
        # +9 to hit against AC 10 needs 1: every roll lands, the natural 1 included (PHB p.129),
        # on rows 10 (die 1) to 20+ (die 11 and up). The Strength bonus, 3, is added to each.
        puncher = Combatant("P", hp=10, thac0=20, attacks=[Attack("fist", "3", kind="punch", to_hit=9)])
        t = Combatant("T", hp=10 ** 6, ac=10)
        rep = simulate([puncher], [t], trials=N, seed=82, watch="T", max_rounds=1)
        exact = {}
        for die in range(1, 21):
            dmg = T58[min(20, die + 9)][0] + 3
            exact[dmg] = exact.get(dmg, 0) + F(1, 20)
        self.assertEqual(avg(exact), F(32, 20) + 3)
        self.near(fs.mean(rep.round_damage[0]), avg(exact), spread=sd(exact), what="punch with bonus")
        self.assertNotIn(0, rep.round_damage[0])

    def test_gladiator_and_specialist_choose_their_blow(self):
        # +5 to hit, may add or take 4 after the roll (DS-RULES p.25), may move the result one
        # row (DS-WW p.29), two punches a round, +10 damage, against AC 5 (needs 13).
        for prefer in ("damage", "ko"):
            fist = Attack("fist", "10", kind="punch", to_hit=5, rate="2", adjust=4, shift=1, prefer=prefer)
            puncher = Combatant("P", hp=10, thac0=18, attacks=[fist])
            t = Combatant("T", hp=10 ** 6, ac=5)
            rep = simulate([puncher], [t], trials=N, seed=83, watch="T", max_rounds=1)
            one = {}
            for die in range(1, 21):
                got = best_row(die, 5, 13, 4, 1, prefer)
                dmg = 0 if got is None else got[0] + 10
                one[dmg] = one.get(dmg, 0) + F(1, 20)
            self.assertEqual(one.get(0, 0), F(3, 20))           # lands on a die of 4 or more: 85%
            two = add(one, one)
            self.near(fs.mean(rep.round_damage[0]), avg(two), spread=sd(two), what=f"two chosen punches ({prefer})")

    def test_knockout_chance_and_stun(self):
        # A pulled punch that always lands on "20+" (10% K.O.) against a beast whose bite always
        # kills unless it rolls a 1. The puncher goes first each round: the beast bites only if
        # it was not stunned. The beast is not "armed", so it gets no blow in first.
        fist = Attack("fist", kind="punch", to_hit=40, pull=True)
        puncher = Combatant("P", hp=5, thac0=20, attacks=[fist])
        beast = Combatant("Beast", hp=50, thac0=-20, attacks=[Attack("bite", "100", kind="natural")])
        rep = simulate([puncher], [beast], trials=N, seed=84, initiative="a", max_rounds=1, watch="Beast")
        self.near(rep.rate("B"), 0.9 * 0.95, what="not knocked out, then bites")
        self.assertEqual(set(rep.round_damage[0]), {0})         # a pulled punch does no damage
        immune = Combatant("Beast", hp=50, thac0=-20, immune=("ko",), attacks=[Attack("bite", "100", kind="natural")])
        rep = simulate([puncher], [immune], trials=N, seed=85, initiative="a", max_rounds=1)
        self.near(rep.rate("B"), 0.95, what="immune to instant knockouts")

    def test_armed_defender_strikes_first(self):
        # PHB p.130: the same puncher against a man with a weapon in his hand. The defender
        # strikes first whatever the initiative, at +4 to hit: he needs 1, so only a 1 misses.
        fist = Attack("fist", kind="punch", to_hit=40, pull=True)
        puncher = Combatant("P", hp=5, thac0=20, attacks=[fist])
        armed = Combatant("Guard", hp=50, thac0=15, attacks=[Attack("sword", "100")])
        rep = simulate([puncher], [armed], trials=N, seed=86, initiative="a", max_rounds=1)
        # first blow: 95%. If it misses (5%): punch (10% stuns), else his own attack needs 5: 80%
        self.near(rep.rate("B"), 0.95 + 0.05 * 0.9 * 0.80, what="armed defender")
        # +4 damage on that blow: 1 point +4 against 5 hit points kills, 1 point alone does not
        weak = Combatant("Guard", hp=50, thac0=15, attacks=[Attack("stick", "1", rate="1/2")])
        rep = simulate([puncher], [weak], trials=N, seed=87, initiative="a", max_rounds=2)
        self.near(rep.rounds[1] / N, 0.95, what="+4 damage on the first blow")

    def test_temporary_damage_knocks_out_and_most_of_it_comes_back(self):
        fist = Attack("fist", "4", kind="punch", to_hit=40)     # always row 20+: 2 + 4 = 6 a punch
        puncher = Combatant("P", hp=30, thac0=20, attacks=[fist])
        t = Combatant("T", hp=11, ac=10, immune=("ko",))
        rep = simulate([puncher], [t], trials=200, seed=88, watch="T", deaths_door=True)
        self.assertEqual(set(rep.rounds), {2})                  # 6, then 12: down in round 2
        self.assertEqual(dict(rep.fate), {"out cold": 200})     # unconscious, not dying (PHB p.129)
        # the winner's own bruises: 12 points taken, a quarter of it real
        brawler = Combatant("T", hp=30, ac=10, thac0=20, immune=("ko",), attacks=[Attack("fist", "4", kind="punch", to_hit=40)])
        small = Combatant("P", hp=11, thac0=20, immune=("ko",), attacks=[fist])
        rep = simulate([small], [brawler], trials=200, seed=89, initiative="a", watch="T")
        self.assertEqual(rep.wins, [0, 200])
        self.assertEqual(set(rep.watch_hp), {27})               # two punches taken: 12 x 25% = 3 real

    def test_overbearing(self):
        # Six men, THAC0 20, on a man of AC 1: 20 - 1 - 5 (five extra men) = 14, 35% a round.
        # Down in round 1 and held in round 2: 0.35^2. By round 3 also miss, down, held.
        grab = [Attack("grab", kind="overbear")]
        men = party(Combatant("Slave", hp=8, thac0=20, attacks=grab), 6)
        t = Combatant("T", hp=30, ac=1)
        rep = simulate(men, [t], trials=N, seed=90, watch="T", max_rounds=3)
        p = 0.35
        self.assertEqual(rep.down_by[0], 0)
        self.near(rep.down_rate(2), p * p, what="pinned by round 2")
        self.near(rep.down_rate(3), p * p + (1 - p) * p * p, what="pinned by round 3")
        self.near(rep.fate["pinned"] / N, p * p + (1 - p) * p * p, what="fate")
        # size: Large attackers +4 (need 10 with six... only three fit: 20 - 1 - 2 - 4 = 13)
        big = party(Combatant("Giant", hp=8, thac0=20, size="L", attacks=grab), 6)
        rep = simulate(big, [t], trials=N, seed=91, watch="T", max_rounds=2)
        self.near(rep.down_rate(2), 0.40 ** 2, what="three Large men")
        # legs: a four-legged target is -4 (need 18)
        horse = Combatant("T", hp=30, ac=1, legs=4)
        rep = simulate(men, [horse], trials=N, seed=92, watch="T", max_rounds=2)
        self.near(rep.down_rate(2), 0.15 ** 2, what="four legs")
        # the weakest attacker's number: one THAC0 20 man among five of THAC0 10
        mixed = party(Combatant("Vet", hp=8, thac0=10, attacks=grab), 5) + [Combatant("Boy", hp=8, thac0=20, attacks=grab)]
        rep = simulate(mixed, [t], trials=N, seed=93, watch="T", max_rounds=2)
        self.near(rep.down_rate(2), 0.35 ** 2, what="weakest link")
        rep = simulate(men, [t], trials=N, seed=94, watch="T", max_rounds=3, pin_after=2)
        self.near(rep.down_rate(3), p ** 3, what="two further successes to pin")

    def test_armed_man_strikes_first_at_those_who_rush_him(self):
        # His sword (needs 1 with the +4: only a 1 misses) kills a man a blow. One free blow at
        # the group by default; 'each' gives one at every man.
        grab = [Attack("grab", kind="overbear")]
        men = party(Combatant("Slave", hp=1, thac0=20, attacks=grab), 6)
        t = Combatant("T", hp=30, ac=1, thac0=5, attacks=[Attack("sword", "5")])
        rep = simulate(men, [t], trials=N, seed=95, initiative="a", overbear_strikes="each")
        # round 1: six free blows, then his own attack (needs 5 against AC 10: -5, so 95%)
        k6 = 0.95 ** 6
        k5 = 6 * 0.95 ** 5 * 0.05
        self.near(rep.rounds[1] / N, k6 + k5 * 0.95, what="one blow at each")
        rep = simulate(men, [t], trials=N, seed=96, initiative="a", pin_after=99)
        self.assertEqual(rep.rounds[1] + rep.rounds[2], 0)      # two kills a round at most
        self.assertEqual(rep.wins, [0, N])


# =================================================================================================
# EXACT -- morale, Death's Door, regeneration
# =================================================================================================

class Options(Base):
    KILL = Effect("bolt", fail={"dead": True})

    def test_morale_break(self):
        # One of four falls: "25% of their group has fallen". Rating 11, -2 (a quarter lost),
        # -2 (no enemy slain), +2 (three to one): 9. 2d10 is 9 or less 36 times in 100.
        hero = Combatant("Hero", hp=10 ** 6, specials=[Special("bolt", self.KILL)])
        mob = party(Combatant("Thug", hp=10, morale=11), 4)
        rep = simulate([hero], mob, trials=N, seed=101, morale=True, max_rounds=3)
        self.near(rep.rate("A"), 0.64, what="they break")
        self.assertEqual(rep.routs[0], rep.wins[0])
        self.assertEqual(set(rep.rounds), {1, 3})
        rep = simulate([hero], mob, trials=500, seed=102, max_rounds=3)             # morale off
        self.assertEqual(rep.wins[0], 0)
        brave = party(Combatant("Thug", hp=10, morale=20, morale_mod=2), 4)         # 20 after the -2: cannot fail
        rep = simulate([hero], brave, trials=500, seed=103, morale=True, max_rounds=3)
        self.assertEqual(rep.wins[0], 0)
        unrated = party(Combatant("Thug", hp=10), 4)                                # never checks
        rep = simulate([hero], unrated, trials=500, seed=104, morale=True, max_rounds=3)
        self.assertEqual(rep.wins[0], 0)

    def test_two_checks_in_one_round(self):
        # One of two falls: 25% and 50% at once, so two checks, the second at -1. Rating 12,
        # -4 (half lost), -2 (no enemy slain): 6, then 5. Stays on 15% x 10%.
        hero = Combatant("Hero", hp=10 ** 6, specials=[Special("bolt", self.KILL)])
        pair = party(Combatant("Thug", hp=10, morale=12), 2)
        rep = simulate([hero], pair, trials=N, seed=105, morale=True, max_rounds=2)
        self.near(rep.rate("A"), 1 - 0.15 * 0.10, what="two checks")

    def test_leader_falls(self):
        # The leader of five is killed: 20% lost is under a quarter, so the only check is for
        # the leader. Rating 12, -4 (most powerful ally killed), -2 (no enemy slain), +2 (four
        # to one): 8. 2d10 is 8 or less 28 times in 100.
        hero = Combatant("Hero", hp=10 ** 6, specials=[Special("bolt", self.KILL)])
        band = [Combatant("Chief", hp=10, morale=14, leader=True)] + party(Combatant("Thug", hp=10, morale=12), 4)
        rep = simulate([hero], band, trials=N, seed=106, morale=True, max_rounds=2, tactics=("leader", "focus"))
        self.near(rep.rate("A"), 0.72, what="leader down")
        rep = simulate([hero], list(reversed(band)), trials=2000, seed=107, morale=True, max_rounds=2)
        self.assertEqual(rep.wins[0], 0)                        # a follower falls instead: no check at 20%

    def test_nobody_runs_from_a_beaten_enemy(self):
        # He kills one of two cowards in the same instant that the other kills him: the survivor
        # has won and does not check morale.
        hero = Combatant("Hero", hp=5, specials=[Special("bolt", self.KILL)])
        pair = [Combatant("Thug 1", hp=10, morale=2), Combatant("Thug 2", hp=10, morale=2, specials=[Special("bolt", self.KILL)])]
        rep = simulate([hero], pair, trials=200, seed=108, morale=True, initiative="simultaneous")
        self.assertEqual(rep.wins, [0, 200])
        rep = simulate([hero], [pair[0], Combatant("Thug 2", hp=10, morale=2)], trials=200, seed=109, morale=True)
        self.assertEqual(rep.wins, [200, 0])                    # with him still standing, the survivor runs

    def test_deaths_door(self):
        hurt = Effect("blow", fail={"damage": "5"})
        foe = Combatant("Foe", hp=10 ** 6, specials=[Special("blow", hurt)])
        man = Combatant("Man", hp=5)
        friend = Combatant("Friend", hp=10 ** 6)
        # PHB p.141: at 0 he is dead
        rep = simulate([man], [foe], trials=50, seed=111, watch="Man")
        self.assertEqual(dict(rep.fate), {"dead": 50})
        self.assertEqual(rep.wins, [0, 50])
        # DS-RULES p.71: at 0 he falls and is alive until -10 -- alone, nobody stops the bleeding
        rep = simulate([man], [foe], trials=50, seed=112, watch="Man", deaths_door=True)
        self.assertEqual(dict(rep.fate), {"dying, untended": 50})
        self.assertEqual(rep.down_by, [50, 50, 50])
        # with a companion who does nothing for him he loses 1 a round: 0 in round 1, -9 in round 10
        rep = simulate([man, friend], [foe], trials=50, seed=113, watch="Man", deaths_door=True, max_rounds=10)
        self.assertEqual(dict(rep.fate), {"dying, untended": 50})
        rep = simulate([man, friend], [foe], trials=50, seed=114, watch="Man", deaths_door=True, max_rounds=11)
        self.assertEqual(dict(rep.fate), {"dead": 50})
        # a companion who spends a round on his wounds stops it
        nurse = Combatant("Friend", hp=10 ** 6, tends=True)
        rep = simulate([man, nurse], [foe], trials=50, seed=115, watch="Man", deaths_door=True, max_rounds=30)
        self.assertEqual(dict(rep.fate), {"dying, tended": 50})
        log = play([man, nurse], [foe], seed=1, deaths_door=True, max_rounds=4)
        self.assertIn("   Man: dying, -1 hp", log)              # one point lost before the round of tending
        # a blow that takes him to -10 or beyond kills outright
        big = Combatant("Foe", hp=10 ** 6, specials=[Special("blow", Effect("blow", fail={"damage": "15"}))])
        rep = simulate([man], [big], trials=50, seed=116, watch="Man", deaths_door=True)
        self.assertEqual(dict(rep.fate), {"dead": 50})

    def test_regeneration(self):
        chip = Effect("chip", fail={"damage": "3"})
        foe = Combatant("Foe", hp=10 ** 6, specials=[Special("chip", chip, uses=None)])
        plain = Combatant("Troll", hp=10)
        rep = simulate([foe], [plain], trials=20, seed=121)
        self.assertEqual(set(rep.rounds), {4})                  # 10, 7, 4, 1, -2
        troll = Combatant("Troll", hp=10, regen=(2, 1))         # 2 a round
        rep = simulate([foe], [troll], trials=20, seed=122)
        self.assertEqual(set(rep.rounds), {8})                  # net 1 a round after the first
        tick = Effect("tick", fail={"damage": "1"})
        foe = Combatant("Foe", hp=10 ** 6, specials=[Special("tick", tick, uses=None)])
        rep = simulate([foe], [Combatant("Man", hp=12)], trials=20, seed=123)
        self.assertEqual(set(rep.rounds), {12})
        rep = simulate([foe], [Combatant("Man", hp=12, regen=(1, 10))], trials=20, seed=124)     # 1 a turn
        self.assertEqual(set(rep.rounds), {13})
        rep = simulate([foe], [Combatant("Man", hp=12, regen=(5, 1))], trials=5, seed=125, max_rounds=40)
        self.assertEqual(rep.draws, 5)                          # never above his full hit points, never down

    def test_tactics(self):
        strike = [Attack("w", "1000", to_hit=40)]               # kills whatever it is aimed at, 19 in 20
        hero = Combatant("Hero", hp=10 ** 6, thac0=20, attacks=strike)
        foes = [Combatant("Ox", hp=90), Combatant("Runt", hp=3), Combatant("Chief", hp=40, leader=True)]
        first = {}
        for tactic in ("focus", "weakest", "strongest", "leader"):
            for seed in range(1, 40):
                log = play([hero], foes, seed=seed, tactics=(tactic, "focus"), max_rounds=1)
                hits = [line for line in log if "hits for" in line]
                if hits:
                    first[tactic] = hits[0].split(" at ")[1].split(" (")[0]
                    break
        self.assertEqual(first, {"focus": "Ox", "weakest": "Runt", "strongest": "Ox", "leader": "Chief"})
        # 'spread': three attackers take one enemy each; 'focus': all three on the first
        trio = party(Combatant("Man", hp=10, thac0=20, attacks=[Attack("w", "1")]), 3)
        targets = party(Combatant("T", hp=10 ** 6, ac=10), 3)
        rep = simulate(trio, targets, trials=N, seed=126, watch="T 3", tactics=("spread", "focus"), max_rounds=1)
        self.near(fs.mean(rep.round_damage[0]), 0.55, what="spread")
        rep = simulate(trio, targets, trials=300, seed=127, watch="T 3", max_rounds=1)
        self.assertEqual(set(rep.round_damage[0]), {0})


# =================================================================================================
# EXACT -- missiles and the approach
# =================================================================================================

class Missiles(Base):
    BOW = Attack("short bow", "1", kind="missile", rate="2", range=(50, 100, 150))     # PHB Table 45, p.95

    def test_range_rate_of_fire_and_approach(self):
        # An archer (THAC0 20) and a man with AC 10 walking at him from 100 yards at MV 12, which
        # is 40 yards a round. Everyone moves, then missiles fly: 60 yards in round 1 (medium,
        # needs 12), 20 yards in round 2 (short, needs 10), and in round 3 he arrives.
        archer = Combatant("Archer", hp=10 ** 6, ac=10, thac0=20, stance="shoot", attacks=[self.BOW])
        man = Combatant("Man", hp=10 ** 6, ac=10, thac0=20, attacks=[Attack("club", "1")])
        rep = simulate([archer], [man], trials=N, seed=131, distance=100, watch="Man", max_rounds=3)
        two = lambda p: add(blow(p, {1: F(1)}), blow(p, {1: F(1)}))
        for r, p in enumerate((p_hit(12), p_hit(10), p_hit(10))):
            self.near(fs.mean(rep.round_damage[r]), avg(two(p)), spread=sd(two(p)), what=f"arrows, round {r + 1}")
        rep = simulate([archer], [man], trials=N, seed=132, distance=100, watch="Archer", max_rounds=3)
        self.assertEqual(set(rep.round_damage[0]) | set(rep.round_damage[1]), {0})  # not there yet
        self.near(fs.mean(rep.round_damage[2]), 0.55, what="he arrives in round 3")
        # long range is -5; beyond long range there is no shot
        rep = simulate([archer], [man], trials=N, seed=133, distance=180, watch="Man", max_rounds=3)
        self.near(fs.mean(rep.round_damage[0]), 2 * 0.30, spread=0.65, what="long range (140 yards)")
        rep = simulate([archer], [man], trials=200, seed=134, distance=400, watch="Man", max_rounds=3)
        self.assertEqual(set(rep.round_damage[0]) | set(rep.round_damage[2]), {0})

    def test_ammunition_runs_out(self):
        bow = Attack("short bow", "1", kind="missile", rate="2", range=(50, 100, 150), ammo=3, to_hit=40)
        archer = Combatant("Archer", hp=10 ** 6, thac0=20, stance="shoot", attacks=[bow])
        man = Combatant("Man", hp=10 ** 6, mv=0)
        rep = simulate([archer], [man], trials=2000, seed=135, distance=30, watch="Man", max_rounds=3)
        self.assertEqual(max(rep.round_damage[0]), 2)           # two arrows (only a natural 1 misses)
        self.assertEqual(max(rep.round_damage[1]), 1)           # the third and last arrow
        self.assertEqual(set(rep.round_damage[2]), {0})
        self.near(fs.mean(rep.round_damage[0]), 1.9, n=2000, spread=0.31, what="two arrows")
        self.near(fs.mean(rep.round_damage[1]), 0.95, n=2000, what="the last arrow")

    def test_throwing_on_the_way_in(self):
        # PHB p.128: half his move and half his rate of fire. A javelin a round (range 20/40/60,
        # Table 45) becomes one in two rounds. From 50 yards he walks 20 a round (MV 12): throws
        # at 30 yards in round 1 (medium), nothing in round 2, and from 10 yards he closes and
        # strikes in round 3.
        javelin = Attack("javelin", "1", kind="missile", range=(20, 40, 60))
        thrower = Combatant("Man", hp=10 ** 6, thac0=20, fire_on_approach=True,
                            attacks=[Attack("club", "2"), javelin])
        post = Combatant("Post", hp=10 ** 6, ac=10)
        rep = simulate([thrower], [post], trials=N, seed=136, distance=50, watch="Post", max_rounds=3)
        self.near(fs.mean(rep.round_damage[0]), 0.45, what="javelin at medium range")
        self.assertEqual(set(rep.round_damage[1]), {0})
        self.near(fs.mean(rep.round_damage[2]), 2 * 0.55, spread=1.0, what="club in round 3")
        runner = Combatant("Man", hp=10 ** 6, thac0=20, attacks=[Attack("club", "2"), javelin])
        rep = simulate([runner], [post], trials=N, seed=137, distance=50, watch="Post", max_rounds=3)
        self.assertEqual(set(rep.round_damage[0]), {0})         # runs 40 yards
        self.near(fs.mean(rep.round_damage[1]), 2 * 0.55, spread=1.0, what="club in round 2")

    def test_charge(self):
        # PHB p.128: from 50 yards (MV 12: 20 yards and a blow, or a 60-yard charge) he charges:
        # +2 to hit, and for that round no Dexterity bonus and 1 worse on AC.
        charger = Combatant("Man", hp=10 ** 6, ac=4, dex_ac=2, thac0=20, charge=True, attacks=[Attack("spear", "1")])
        post = Combatant("Post", hp=10 ** 6, ac=10, thac0=20, attacks=[Attack("club", "1")])
        rep = simulate([charger], [post], trials=N, seed=138, distance=50, watch="Post", max_rounds=2)
        self.near(fs.mean(rep.round_damage[0]), 0.65, what="charging blow (+2)")
        self.near(fs.mean(rep.round_damage[1]), 0.55, what="the round after")
        rep = simulate([charger], [post], trials=N, seed=139, distance=50, watch="Man", max_rounds=2)
        self.near(fs.mean(rep.round_damage[0]), 0.40, what="charger's AC 7 (needs 13)")
        self.near(fs.mean(rep.round_damage[1]), 0.25, what="his AC 4 again (needs 16)")
        # and the charged side gets -2 on initiative: with 1d10 each, the post strikes first when
        # dB - 2 < dA (64 times in 100), together 8 times, after 28 times.
        first = F(sum(1 for a in range(1, 11) for b in range(1, 11) if b - 2 < a), 100)
        tie = F(sum(1 for a in range(1, 11) for b in range(1, 11) if b - 2 == a), 100)
        self.assertEqual((first, tie), (F(64, 100), F(8, 100)))
        glass = Combatant("Man", hp=1, ac=10, thac0=21, charge=True, attacks=[Attack("spear", "1", to_hit=-2)])
        glass_post = Combatant("Post", hp=1, ac=10, thac0=21, attacks=[Attack("club", "1")])
        rep = simulate([glass], [glass_post], trials=N, seed=140, distance=50, max_rounds=1)
        p = q = F(1, 2)                                         # the charger needs 11 with his +2; no Dex either side
        q = p_hit(21 - 11)                                      # the post against AC 10 + 1
        last = 1 - first - tie
        a_wins = last * p + first * (1 - q) * p + tie * p * (1 - q)
        self.near(rep.rate("A"), a_wins, what="charged side is quicker")

    def test_firing_into_a_melee(self):
        # PHB p.132: the archer's friend and one enemy are fighting; each counts 1, so half the
        # arrows go at the friend (AC 10, needs 10). A Large enemy counts 2: a third.
        archer = Combatant("Archer", hp=10 ** 6, thac0=20, stance="shoot", back=30, attacks=[self.BOW])
        friend = Combatant("Friend", hp=10 ** 6, ac=10, thac0=20, attacks=[Attack("club", "1")])
        for size, share in (("M", F(1, 2)), ("L", F(1, 3)), ("S", F(2, 3))):
            enemy = Combatant("Enemy", hp=10 ** 6, ac=10, size=size)
            rep = simulate([friend, archer], [enemy], trials=N, seed=141, watch="Friend", max_rounds=2)
            one = blow(share * p_hit(10), {1: F(1)})
            self.near(fs.mean(rep.round_damage[1]), 2 * avg(one), spread=sd(add(one, one)), what=f"friend hit, enemy size {size}")
        rep = simulate([friend, archer], [enemy], trials=300, seed=142, watch="Friend", max_rounds=2,
                       fire_into_melee=False)
        self.assertEqual(set(rep.round_damage[1]), {0})


# =================================================================================================
# DETERMINISM and plumbing
# =================================================================================================

class Determinism(Base):
    def sides(self):
        hero = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4, ac_check=(16, 1),
                         saves=(13, 15, 14, 16, 16), regen=(1, 5),
                         attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2", damage_large="1d3+11", speed=4)])
        thug = Combatant("Thug", hp="3d10+3", ac=5, thac0=18, morale=12,
                         attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2", speed=6)])
        boss = Combatant("Boss", hp="7d10", ac=2, thac0=14, leader=True, morale=14,
                         attacks=[Attack("sword", "1d8+1", rate="3/2", speed=5)],
                         specials=[Special("glare", Effect("glare", save="spell", fail={"stun": "1d4"}), check=12)])
        return [hero], [boss] + party(thug, 3)

    def test_same_seed_same_report(self):
        a, b = self.sides()
        for opt in ({}, {"initiative": "group", "morale": True, "deaths_door": True, "tactics": ("leader", "spread")},
                    {"initiative": "individual", "distance": 60}):
            first = simulate(a, b, trials=1500, seed=7, watch="Hero", **opt).to_dict()
            simulate(a, b, trials=300, seed=99, **opt)                          # something else in between
            again = simulate(a, b, trials=1500, seed=7, watch="Hero", **opt).to_dict()
            self.assertEqual(first, again)
            other = simulate(a, b, trials=1500, seed=8, watch="Hero", **opt).to_dict()
            self.assertNotEqual(first, other)
        self.assertEqual(play(a, b, seed=5), play(a, b, seed=5))
        self.assertNotEqual(play(a, b, seed=5), play(a, b, seed=6))

    def test_report_adds_up(self):
        a, b = self.sides()
        rep = simulate(a, b, trials=2000, seed=3, watch="Hero", morale=True)
        self.assertEqual(sum(rep.wins) + rep.draws, 2000)
        self.assertEqual(sum(rep.rounds.values()), 2000)
        self.assertEqual(sum(rep.fate.values()), 2000)
        self.assertEqual(sum(rep.hp_left[0].values()), rep.wins[0])
        self.assertEqual(sum(rep.hp_left[1].values()), rep.wins[1])
        self.assertEqual(sum(rep.watch_hp.values()), rep.wins[0])
        self.assertTrue(rep.down_by[0] <= rep.down_by[1] <= rep.down_by[2])
        self.assertEqual(rep.fate["standing"], rep.wins[0])
        self.assertTrue(all(1 <= hp <= 33 for hp in rep.watch_hp))
        self.assertAlmostEqual(rep.rate("A") + rep.rate("B") + rep.draws / 2000, 1.0)
        self.assertLess(rep.margin("A"), 0.03)
        text = rep.summary("title")
        for word in ("side A wins", "side B wins", "rounds:", "Hero:", "down by the end of round 1"):
            self.assertIn(word, text)

    def test_descriptions_are_checked(self):
        with self.assertRaises(ValueError):
            Attack("sword")                                     # no damage dice
        with self.assertRaises(ValueError):
            Attack("bow", "1d6", kind="missile")                # no range
        with self.assertRaises(ValueError):
            Combatant("X", hp=5, size="Q")
        with self.assertRaises(ValueError):
            Combatant("X", hp=5, shield="tower")
        with self.assertRaises(ValueError):
            Combatant("X", hp=5, saves=(1, 2, 3))
        with self.assertRaises(ValueError):                     # overbearing is all a man does that round
            Combatant("X", hp=5, attacks=[Attack("club", "1d6"), Attack("grab", kind="overbear")])
        with self.assertRaises(ValueError):
            simulate([Combatant("X", hp=5)], [Combatant("X", hp=5)])            # same name twice
        with self.assertRaises(ValueError):
            simulate([Combatant("X", hp=5)], [Combatant("Y", hp=5)], watch="Z")
        with self.assertRaises(TypeError):
            simulate([Combatant("X", hp=5)], [Combatant("Y", hp=5)], moral=True)
        with self.assertRaises(ValueError):
            simulate([Combatant("X", hp=5)], [Combatant("Y", hp=5)], initiative="dice")
        needs_saves = Combatant("X", hp=5, specials=[Special("s", Effect("e", save="spell", fail={"dead": True}))])
        with self.assertRaises(ValueError):
            simulate([needs_saves], [Combatant("Y", hp=5)], trials=1)           # the target has no saves listed

    def test_json_and_command_line(self):
        fight = {
            "title": "test",
            "a": [{"name": "Hero", "hp": 33, "ac": 1, "thac0": 18, "shield": "small", "dex_ac": 4,
                   "attacks": [{"name": "club", "damage": "1d6+11", "to_hit": 5, "rate": "3/2"}]}],
            "b": [{"name": "Thug", "count": 3, "hp": "3d10+3", "ac": 5, "thac0": 18,
                   "attacks": [{"name": "spear", "damage": "1d6+2", "to_hit": 1, "rate": "3/2"}]}],
            "options": {"watch": "Hero", "trials": 400, "seed": 4},
        }
        rep = simulate(fight["a"], fight["b"], trials=400, seed=4, watch="Hero")
        hero = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4,
                         attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2")])
        thug = Combatant("Thug", hp="3d10+3", ac=5, thac0=18, attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2")])
        same = simulate([hero], party(thug, 3), trials=400, seed=4, watch="Hero")
        self.assertEqual(rep.to_dict(), same.to_dict())
        path = os.path.join(tempfile.gettempdir(), "fightsim_test_fight.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fight, fh)
        try:
            import contextlib
            import io
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(fs.main([path, "--json"]), 0)
            self.assertEqual(json.loads(out.getvalue())["wins"], rep.wins)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(fs.main([path, "--show"]), 0)
            self.assertIn("-- round 1 --", out.getvalue())
        finally:
            os.remove(path)
        # effects and specials can be written as plain JSON objects too
        wasp = Combatant(**json.loads("""{"name": "Wasp", "hp": 5,
            "attacks": [{"name": "sting", "damage": "1", "kind": "natural",
                         "effect": {"name": "venom", "save": "ppd", "fail": {"damage": "2d6",
                                    "then": {"name": "numb", "fail": {"out": "3"}, "delay": "2"}}}}],
            "specials": [{"name": "buzz", "effect": {"name": "fear", "save": "spell", "fail": {"stun": "1d4"}},
                          "check": 12, "uses": null}],
            "saves": [13, 15, 14, 16, 16], "regen": [1, 10], "ac_check": [16, 1], "immune": ["sleep"]}"""))
        self.assertIsInstance(wasp.attacks[0].effect, Effect)
        self.assertIsInstance(wasp.attacks[0].effect.fail["then"], Effect)
        self.assertIsInstance(wasp.specials[0], Special)
        self.assertEqual(wasp.saves["breath"], 16)
        man = Combatant("Man", hp=20, saves=(13, 15, 14, 16, 16))
        self.assertEqual(sum(simulate([wasp], [man], trials=50, seed=1).rounds.values()), 50)


# =================================================================================================
# FIXES FROM THE INDEPENDENT CHECK (INDEPENDENT-CHECK.md, 15 Nov 2026) -- kept so they stay fixed
# =================================================================================================

class IndependentCheckFixes(Base):
    def _spell_round_one(self, speed, **options):
        """A always hits (but on a 1) and goes for a caster whose spell lands on A for 1 point.
        Returns the share of fights in which the spell went off in round 1."""
        hero = Combatant("A", hp=10 ** 6, thac0=1, attacks=[Attack("x", "1", to_hit=30)])
        zap = Effect("zap", fail={"damage": "1"})
        caster = Combatant("Caster", hp=10 ** 6, ac=10, specials=[Special("zap", zap, spell=True, speed=speed)])
        rep = simulate([hero], [caster], trials=N, seed=5, watch="A", max_rounds=1, **options)
        return fs.mean(rep.round_damage[0])

    def test_a_tie_does_not_spoil_a_spell(self):
        # PHB p.124: on a tie "everything happens simultaneously"; PHB p.111: a spell is lost only
        # if the caster is struck *before* it is cast. Lost when A's d10 < B's d10, A's die not a 1.
        exact = 1 - F(45, 100) * F(19, 20)
        self.near(self._spell_round_one(0), exact, what="spell goes off, casting time 0")

    def test_casting_time_counts_in_side_initiative(self):
        # PHB p.127, "Spellcasting and Initiative" (not an optional rule): casting time 4 is
        # added to the caster's side roll. Lost when A's d10 < B's d10 + 4.
        lost = F(sum(1 for a in range(1, 11) for b in range(1, 11) if a < b + 4), 100) * F(19, 20)
        self.near(self._spell_round_one(4), 1 - lost, what="spell goes off, casting time 4")

    def test_a_failed_save_spoils_a_spell(self):
        # PHB p.111: "fails to make a saving throw before the spell is cast". A fires a no-damage
        # effect that the caster always fails; A always acts first (initiative 'a').
        nag = Effect("nag", save="spell", save_mod=-30, fail={"hinder": {"to_hit": 0}})
        a = Combatant("A", hp=10 ** 6, specials=[Special("nag", nag, uses=None)])
        zap = Effect("zap", fail={"damage": "1"})
        caster = Combatant("Caster", hp=10 ** 6, saves=(13, 15, 14, 16, 16),
                           specials=[Special("zap", zap, spell=True)])
        rep = simulate([a], [caster], trials=200, seed=6, watch="A", max_rounds=1, initiative="a")
        self.assertEqual(fs.mean(rep.round_damage[0]), 0)

    def test_a_man_with_no_room_shoots(self):
        bow = Attack("bow", "1", kind="missile", rate="2", range=(50, 100, 150))
        archer = Combatant("Archer", hp=10, thac0=20, attacks=[Attack("knife", "1"), bow])
        log = play(party(archer, 7), [Combatant("Post", hp=10 ** 6)], seed=1, max_rounds=1)
        self.assertTrue(any(line.startswith("Archer 7 bow") for line in log))

    def test_shooters_close(self):
        knife, bow = Attack("knife", "1"), Attack("bow", "1", kind="missile", rate="2", range=(50, 100, 150))
        shooter = Combatant("Archer", hp=10, thac0=20, stance="shoot", attacks=[knife, bow])
        walker = Combatant("Walker", hp=10 ** 6, attacks=[Attack("club", "1")])
        for close, word in ((False, "bow"), (True, "knife")):
            log = play([walker], party(shooter, 2), seed=1, max_rounds=1, shooters_close=close)
            self.assertTrue(any(line.startswith(f"Archer 2 {word}") for line in log), close)


if __name__ == "__main__":
    unittest.main(verbosity=2)
