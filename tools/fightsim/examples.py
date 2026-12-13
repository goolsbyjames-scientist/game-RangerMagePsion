#!/usr/bin/env python3
"""The three worked examples of README.md, runnable.

    . .\\tools\\env.ps1; & $VPY -W ignore tools\\fightsim\\examples.py

The figures in the README were copied from this script's output (seed 1). Nothing here
belongs to any campaign: the hero and his enemies are stand-ins with book numbers.
"""

import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fightsim import (Attack, Combatant, Effect, Special, chance_at_least, mean, party, play,
                      quantile, simulate, worst_round)

WARRIOR_3 = (13, 15, 14, 16, 16)     # saving throws, PHB p.134, Table 60

# A strong 3rd-level specialist: 33 hp; hide, small shield and Dex 18 for AC 1; THAC0 18 with +5
# to hit; club 1d6+11 (1d3+11 against Large), three attacks in two rounds, speed factor 4.
HERO = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4, saves=WARRIOR_3,
                 attacks=[Attack("club", "1d6+11", damage_large="1d3+11", to_hit=5, rate="3/2", speed=4)])

# An ordinary 3rd-level fighter of the same trade: 3d10+3 hp, AC 5, +1 to hit, spear 1d6+2, 3/2.
THUG = Combatant("Thug", hp="3d10+3", ac=5, thac0=18, shield="small", saves=WARRIOR_3, morale=12,
                 attacks=[Attack("spear", "1d6+2", damage_large="1d8+2", to_hit=1, rate="3/2", speed=6)])


def example_1():
    print("EXAMPLE 1 -- one man against four of his own level")
    print()
    foes = party(THUG, 4)
    print(simulate([HERO], foes, trials=20000, seed=1, watch="Hero").summary())
    print()
    dist = worst_round(HERO, foes)                      # exact: no dice, no seed
    print("worst_round: average %.1f, one round in ten %d or more, most possible %d, "
          "chance of 33 or more in the one round %.2f%%"
          % (mean(dist), quantile(dist, 0.9), max(dist), 100 * chance_at_least(dist, 33)))
    print()
    print("the same fight with his back to a wall (spaces=5), then in a doorway (spaces=3):")
    for spaces in (5, 3):
        rep = simulate([replace(HERO, spaces=spaces)], foes, trials=20000, seed=1)
        print("  spaces=%d: he wins %.1f%% (+/- %.1f)" % (spaces, 100 * rep.rate("A"), 100 * rep.margin("A")))
    print()
    print("and the first two rounds of one such fight, blow by blow:")
    for line in play([HERO], foes, seed=1):
        if line.startswith("-- round 3"):
            break
        print("  " + line)
    print()


def example_2():
    print("EXAMPLE 2 -- eighty yards of open ground, six archers, and whether they run")
    print()
    bow = Attack("short bow", "1d6", kind="missile", rate="2", range=(50, 100, 150), speed=7)   # PHB p.95
    knife = Attack("dagger", "1d4", damage_large="1d3", speed=2)
    archer = Combatant("Archer", hp="1d8", ac=8, thac0=20, stance="shoot", morale=11, attacks=[knife, bow])
    for label, hero, options in (
            ("he walks in", HERO, {}),
            ("he charges the last stretch (charge=True)", replace(HERO, charge=True), {}),
            ("he charges, and they check morale (morale=True)", replace(HERO, charge=True), {"morale": True})):
        rep = simulate([hero], party(archer, 6), trials=20000, seed=1, watch="Hero", distance=80, **options)
        taken = ", ".join("%.1f" % mean(c) for c in rep.round_damage)
        print("  %-48s he wins %5.1f%%; damage in rounds 1-3: %s; hit points left %.1f%s"
              % (label, 100 * rep.rate("A"), taken, mean(rep.hp_left[0]),
                 ("; they broke in %.0f%% of fights" % (100 * rep.routs[0] / rep.trials)) if options else ""))
    print()


def example_3():
    print("EXAMPLE 3 -- a sting, a spell and a mind: effects and the contest hook")
    print()
    # a) A giant wasp: sting 1d4, and a save against poison or 3d6 more (damage on a failed save).
    venom = Effect("venom", save="ppd", fail={"damage": "3d6"}, tags=("poison",))
    wasp = Combatant("Wasp", hp="4d8", ac=4, thac0=17, size="M",
                     attacks=[Attack("sting", "1d4", kind="natural", effect=venom)])
    # b) A priest who opens with a blinding light: save against spell or -4 to hit and 4 worse
    #    on AC for the rest of the fight. It is a spell: struck first, he loses it.
    light = Effect("light", save="spell", fail={"hinder": {"to_hit": -4, "ac": 4}})
    priest = Combatant("Priest", hp="5d8", ac=7, thac0=18, attacks=[Attack("mace", "1d6+1", speed=7)],
                       specials=[Special("light", light, spell=True, speed=4)])
    # c) A mind-beast: each round a check against its power score of 16; two successes (contact,
    #    then the power) leave its prey unable to act for 1d4 rounds, no save. Then it bites.
    grip = Effect("mind grip", fail={"stun": "1d4"})
    beast = Combatant("Mind-beast", hp="5d8+2", ac=6, thac0=15,
                      attacks=[Attack("claw", "1d3", kind="natural", count=2), Attack("bite", "1d10", kind="natural")],
                      specials=[Special("mind grip", grip, check=16, needs=2)])
    plain_priest = Combatant("Priest", hp="5d8", ac=7, thac0=18, attacks=[Attack("mace", "1d6+1", speed=7)])
    plain_beast = Combatant("Mind-beast", hp="5d8+2", ac=6, thac0=15, attacks=beast.attacks)
    plain_wasp = Combatant("Wasp", hp="4d8", ac=4, thac0=17,
                           attacks=[Attack("sting", "1d4", kind="natural")])
    for label, foes in (("two wasps, no venom", party(plain_wasp, 2)), ("two wasps", party(wasp, 2)),
                        ("priest and two thugs, no spell", [plain_priest] + party(THUG, 2)),
                        ("priest (light) and two thugs", [priest] + party(THUG, 2)),
                        ("mind-beast, claws only", [plain_beast]), ("mind-beast", [beast])):
        rep = simulate([HERO], foes, trials=20000, seed=1, watch="Hero")
        print("  %-32s he wins %5.1f%% (+/- %.1f), %4.1f hit points left, down by round 3: %4.1f%%"
              % (label, 100 * rep.rate("A"), 100 * rep.margin("A"), mean(rep.hp_left[0]), 100 * rep.down_rate(3)))
    print()


if __name__ == "__main__":
    example_1()
    example_2()
    example_3()
