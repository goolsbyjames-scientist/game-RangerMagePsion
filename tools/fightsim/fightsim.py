#!/usr/bin/env python3
"""fightsim -- a small, checkable fight simulator for AD&D 2nd Edition.

It plays a fight between two sides round by round, thousands of times, and reports

  * how often each side wins, with the sampling error;
  * the hit points the winner has left;
  * how many rounds it took;
  * how often one named character is down by the end of rounds 1, 2 and 3, and how
    much damage he takes in each of those rounds.

Standard library only. The same seed always gives the same result.

Every rule carries its book and page: PHB = Player's Handbook (revised), DMG = Dungeon
Master's Guide, DS-RULES = Dark Sun Rules Book, DS-WW = The Will and the Way, SJ-CONC =
Concordance of Arcane Space, PHBR1 = Complete Fighter's Handbook. "By eye" means the
number was read from the printed page image, not from the text conversion. "DRAFT"
marks a ruling the books do not give; README.md lists every one of them.

Quick start, from the project root:

    import sys; sys.path.insert(0, "tools/fightsim")
    from fightsim import Combatant, Attack, party, simulate

    hero = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4,
                     attacks=[Attack("club", "1d6+11", to_hit=5, rate="3/2")])
    thug = Combatant("Thug", hp="3d10+3", ac=5, thac0=18,
                     attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2")])
    print(simulate([hero], party(thug, 4), trials=20000, seed=1, watch="Hero").summary())

The file is in seven parts: 1 dice and exact arithmetic, 2 rule tables, 3 how a
combatant is described, 4 the fight itself, 5 running many fights and the report,
6 the exact "worst round", 7 the command line.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, replace
from fractions import Fraction
from functools import lru_cache
from typing import Optional, Union

__all__ = [
    "Attack", "Combatant", "Effect", "Special", "Report", "party", "simulate", "play",
    "worst_round", "chance_at_least", "quantile", "mean", "hit_chance", "dice_dist",
    "dice_mean", "attacks_this_round", "armor_class", "spaces_taken", "PUNCH", "MORALE_MODS",
]

# =============================================================================================
# 1. Dice and exact arithmetic
# =============================================================================================

_TERM = re.compile(r"([+-]?)(?:(\d*)d(\d+)|(\d+))")


@lru_cache(maxsize=None)
def _parse(expr):
    """'2d4-1' -> (((1, 2, 4),), -1). A bare number is a constant."""
    text = str(expr).replace(" ", "").lower()
    dice, const, pos = [], 0, 0
    for m in _TERM.finditer(text):
        if m.start() != pos:
            break
        pos = m.end()
        sign = -1 if m.group(1) == "-" else 1
        if m.group(3):
            dice.append((sign, int(m.group(2) or 1), int(m.group(3))))
        else:
            const += sign * int(m.group(4))
    if not text or pos != len(text):
        raise ValueError(f"not a dice expression: {expr!r}")
    return tuple(dice), const


def roll(expr, rng):
    """Roll a dice expression ('3d10+3', '1d6-1', or a plain number) with the given random.Random."""
    if isinstance(expr, int):
        return expr
    dice, total = _parse(expr)
    for sign, n, sides in dice:
        for _ in range(n):
            total += sign * (int(rng.random() * sides) + 1)
    return total


@lru_cache(maxsize=None)
def _dist(expr):
    dice, const = _parse(expr)
    dist = {const: Fraction(1)}
    for sign, n, sides in dice:
        for _ in range(n):
            new = {}
            for total, p in dist.items():
                for face in range(1, sides + 1):
                    key = total + sign * face
                    new[key] = new.get(key, 0) + p / sides
            dist = new
    return tuple(sorted(dist.items()))


def dice_dist(expr):
    """Exact distribution of a dice expression: {total: probability as a Fraction}."""
    return dict(_dist(expr))


def dice_mean(expr):
    """Exact average of a dice expression."""
    return sum(v * p for v, p in _dist(expr))


def hit_chance(thac0, ac, to_hit=0, natural_1_misses=True):
    """Exact chance that one attack roll hits.

    PHB pp.119-120: subtract the target's Armor Class from the attacker's THAC0; he must roll
    that number or more on 1d20 after his bonuses. PHB p.121: "a roll of 20 is always
    considered a hit and a roll of 1 is always a miss". Punches are the exception to the
    second half (PHB p.129): pass natural_1_misses=False for them.
    """
    need = thac0 - to_hit - ac
    good = sum(1 for die in range(1, 21)
               if die == 20 or (die >= need and not (natural_1_misses and die == 1)))
    return Fraction(good, 20)


def attacks_this_round(rate, rnd):
    """How many attacks a rate such as '3/2' gives in round number `rnd` (1, 2, 3 ...).

    PHB p.127: 3/2 is "once in the first round and twice in the second"; 5/2 is "twice in
    the first round and three times in the second". Rates come from PHB Table 35 (p.71, by
    eye) for specialists, Table 15 (p.36) for warriors, Table 45 (p.95, by eye) for missiles.
    A rate under one (a heavy crossbow's 1/2, "one shot every other round", PHB p.128) is
    taken to start loaded and shoot in rounds 1, 3, 5 -- DRAFT, the book does not say which.
    """
    rate = Fraction(rate)
    if rate >= 1:
        return math.floor(rnd * rate) - math.floor((rnd - 1) * rate)
    return math.ceil(rnd * rate) - math.ceil((rnd - 1) * rate)


# =============================================================================================
# 2. Rule tables
# =============================================================================================

SIZES = "TSMLHG"  # Tiny, Small, Medium, Large, Huge, Gargantuan

# DMG p.57, the facing diagram (by eye): three front spaces, two flank spaces, one rear space.
# "Opponents first occupy the front, then the flanks, and finally the rear."
ZONES = ("front", "front", "front", "flank", "flank", "rear")

# PHB p.101. name: (AC bonus, attacks it can be used against in a round, does it cover the flanks)
#   buckler: "only one attack per melee round (of the user's choice)"
#   small:   "two frontal attacks of the user's choice"
#   medium:  "any frontal or flank attacks"
#   body:    1 against melee and 2 against missiles, "from the front or front flank sides"
# "Attacks from the rear or rear flanks cannot be blocked by a shield."
SHIELDS = {"buckler": (1, 1, True), "small": (1, 2, False), "medium": (1, None, True), "body": (1, None, True)}

# PHB p.125, Table 56 (by eye): initiative modifier of a creature using natural weapons, by size.
NATURAL_SPEED = {"T": 0, "S": 3, "M": 3, "L": 6, "H": 9, "G": 12}

# PHB p.132, firing into a melee: "Each Medium figure counts as 1. Small (S) figures count as
# 1/2, Large as 2, Huge as 4, and Gargantuan as 6." Tiny is not listed; counted as Small (DRAFT).
MELEE_WEIGHT = {"T": 0.5, "S": 0.5, "M": 1, "L": 2, "H": 4, "G": 6}

# PHB p.134, Table 60: the five saving throws, in the book's order of priority.
SAVES = ("ppd", "rsw", "pp", "breath", "spell")

# PHB p.129, Table 58, Punching and Wrestling Results (by eye): (damage, % K.O.) by modified
# attack roll. Index 0 is "Less than 1", index 20 is "20+".
PUNCH = [
    (2, 25),                                      # less than 1  Haymaker
    (0, 2), (2, 15), (2, 12), (2, 5), (1, 3),     # 1 Wild swing, 2 Uppercut, 3 Hook, 4 Rabbit punch, 5 Glancing blow
    (2, 8), (2, 10), (1, 9), (1, 10), (1, 3),     # 6 Jab, 7 Combination, 8 Uppercut, 9 Combination, 10 Glancing blow
    (2, 10), (1, 5), (2, 9), (1, 8), (2, 6),      # 11 Hook, 12 Kidney punch, 13 Hook, 14 Uppercut, 15 Jab
    (1, 2), (1, 5), (1, 3), (0, 1), (2, 10),      # 16 Glancing blow, 17 Kidney punch, 18 Rabbit punch, 19 Wild swing, 20+ Haymaker
]

# DMG p.71, Table 50, the situational modifiers to a morale rating that the simulator can work
# out for itself. The shaded rows of that table are smeared in our scan of the DMG; the same
# rows were read by eye from the reprint of the table in SJ-CONC p.62, and two of them are
# confirmed by the worked example on DMG p.72. Change a value here if your table differs.
MORALE_MODS = {
    "lost_quarter": -2,    # "Creature has lost 25% of its hp*"  (*or its group that share of its number)
    "lost_half": -4,       # "Creature has lost 50% of its hp*"
    "no_enemy_slain": -2,  # "No enemy slain" (legible in the DMG)
    "leader_lost": -4,     # "Most powerful ally killed" -- applied when the side's `leader` is down
    "outnumbered": -4,     # "Outnumbered 3 (or more) to 1"
    "outnumber": 2,        # "Outnumber opponent 3 to 1 or more"
    "extra_check": -1,     # "Each additional check required in round" (legible in the DMG)
}

UP, DYING, DEAD, OUT_COLD, PINNED, FLED = "standing", "dying", "dead", "out cold", "pinned", "fled"
TACTICS = ("focus", "spread", "weakest", "strongest", "leader")
INITIATIVE = ("side", "group", "individual", "alternate", "a", "b", "simultaneous")


def spaces_taken(attacker_size, defender_size):
    """Spaces one attacker fills around a defender (DMG p.57).

    "When creatures of equal size are battling, up to six can surround a single figure. ... If
    the attacker is one size greater than the defenders, he occupies two spaces on the diagram.
    For creatures two sizes or more larger ... the attacker occupies four spaces." The book gives
    no figure for attackers smaller than the defender; they are counted as one space (DRAFT).
    """
    diff = SIZES.index(attacker_size) - SIZES.index(defender_size)
    return 1 if diff <= 0 else 2 if diff == 1 else 4


def armor_class(spec, zone="front", shielded=True, missile=False, no_dex=False):
    """The Armor Class one attack meets. `spec.ac` is his full AC to the front, shield and
    Dexterity included; this takes away what does not cover the attack.

    DMG p.58: "Characters attacked from the rear do not gain their Dexterity-based Armor Class
    bonus" (so also PHB p.119). PHB p.101: a shield protects only the front and flanks, and only
    against the number of attacks its size allows (see SHIELDS). `no_dex` is for a man casting
    a spell (PHB p.111) or charging (PHB p.128).
    """
    ac = spec.ac
    if zone == "rear" or no_dex:
        ac += spec.dex_ac
    if spec.shield:
        bonus, _, covers_flank = SHIELDS[spec.shield]
        if not shielded or zone == "rear" or (zone == "flank" and not covers_flank):
            ac += bonus
        elif missile and spec.shield == "body":
            ac -= 1
    return ac


# =============================================================================================
# 3. How a combatant is described
# =============================================================================================

@dataclass
class Effect:
    """Something that asks for a saving throw (or allows none) and then does something:
    a poison, a spell, a breath weapon, a psionic power.

    save      one of 'ppd' (paralyzation, poison, death magic), 'rsw' (rod, staff, wand), 'pp'
              (petrification, polymorph), 'breath', 'spell' -- PHB p.134 -- or None for no save.
    save_mod  added to the victim's die roll ("Saving throw modifiers affect a character's die
              roll, not the saving throw number needed", PHB p.135). Hold person on one target: -2.
    fail      what happens on a failed save (or always, if there is no save);
    made      what happens on a made save. Each is a dict with any of these keys:
                'damage': '4d6'      hit points lost
                'half': True         (in `made` only) half the damage `fail` would have done
                'out': '2d4'         helpless for that many rounds: asleep, held, paralyzed. He is
                                     hit automatically (PHB p.120, Table 51)
                'stun': '1d4'        cannot act for that many rounds; attacks on him are at +4
                'dead': True         killed outright
                'hinder': {'to_hit': -4, 'ac': 4, 'rounds': '1d4'}   blinded, slowed and the like;
                                     leave 'rounds' out for the rest of the fight
                'then': Effect(...)  a second effect that follows this result
    delay     onset time in rounds, as dice ('2d12'): the result lands that much later.
    tags      words the victim's `save_bonus` and `immune` can refer to: ('poison',), ('mental',).
    """
    name: str = "effect"
    save: Optional[str] = None
    save_mod: int = 0
    fail: dict = field(default_factory=dict)
    made: dict = field(default_factory=dict)
    delay: Optional[str] = None
    tags: tuple = ()

    def __post_init__(self):
        if self.save is not None and self.save not in SAVES:
            raise ValueError(f"{self.name}: save must be one of {SAVES} or None")
        self.tags = tuple(self.tags)
        for result in (self.fail, self.made):
            if isinstance(result.get("then"), dict):
                result["then"] = Effect(**result["then"])


@dataclass
class Attack:
    """One line of a combatant's attack routine.

    damage        dice against Small and Medium targets, every bonus included ('1d6+11').
                  For a punch it is the bonus added to the table's 0, 1 or 2 ('10').
    damage_large  dice against Large and bigger targets (PHB p.139; Table 44, pp.94-95).
    to_hit        every bonus to the attack roll: Strength, specialization, magic, material.
    thac0         only if this attack uses a different THAC0 from the combatant's own.
    rate          attacks a round with this one weapon: '1', '3/2', '2', '5/2', '1/2'. These are
                  "true multiples": the second comes after everyone's first (PHB pp.126-127).
    count         identical attack forms made together in the same instant (two claws).
    kind          'weapon' (hand-held, the default), 'natural' (claws, bite), 'missile', 'punch'
                  or 'overbear'.
    speed         initiative modifier, used by 'group' and 'individual' initiative: the weapon's
                  speed factor (PHB Table 44). Left out, a natural attack uses the creature's
                  size (Table 56) and anything else 0.
    range         missiles: (short, medium, long) in yards (PHB Table 45, p.95).
    ammo          missiles: how many he has. None = no limit.
    effect        an Effect that follows every hit (a poisoned sting).
    adjust        punches: points he may add to or take from his roll after seeing it. The
                  Athasian gladiator has 4 (DS-RULES p.25).
    shift         punches: rows he may move the table result up or down. A punching specialist
                  has 1 (DS-WW p.29).
    prefer        punches: which row he takes when he has a choice, 'damage' or 'ko'.
    pull          punches: pulled -- no damage, the K.O. chance remains (PHB p.129).
    """
    name: str = "weapon"
    damage: Optional[str] = None
    to_hit: int = 0
    rate: Union[str, int] = "1"
    kind: str = "weapon"
    damage_large: Optional[str] = None
    thac0: Optional[int] = None
    count: int = 1
    speed: Optional[int] = None
    range: Optional[tuple] = None
    ammo: Optional[int] = None
    effect: Optional[Effect] = None
    adjust: int = 0
    shift: int = 0
    prefer: str = "damage"
    pull: bool = False

    def __post_init__(self):
        if self.kind not in ("weapon", "natural", "missile", "punch", "overbear"):
            raise ValueError(f"{self.name}: unknown kind {self.kind!r}")
        if self.damage is None:
            if self.kind in ("punch", "overbear"):
                self.damage = "0"
            else:
                raise ValueError(f"{self.name}: an attack needs its damage dice")
        self.damage = str(self.damage)
        _parse(self.damage)
        if self.damage_large is not None:
            self.damage_large = str(self.damage_large)
            _parse(self.damage_large)
        if self.kind == "missile":
            if self.range is None or len(self.range) != 3:
                raise ValueError(f"{self.name}: a missile needs range=(short, medium, long) in yards")
            self.range = tuple(self.range)
        if isinstance(self.effect, dict):
            self.effect = Effect(**self.effect)
        self.frac = Fraction(self.rate)  # the rate as a number


@dataclass
class Special:
    """Something a combatant does instead of attacking: a spell, a breath, a power.
    Specials are tried in the order listed, before any attack, one a round (PHB p.122: one
    basic action a round).

    effect   the Effect it delivers.
    uses     how many times he can do it. None = every round.
    targets  'one' (his tactic picks), 'all' (every enemy), or a number.
    when     the first round he may use it.
    speed    initiative modifier: a spell's casting time, +1 for a breath weapon, +3 for an
             innate ability (PHB p.125, Table 56). A spell's casting time counts in side
             initiative too (PHB p.127); the others only in 'group' and 'individual'.
    spell    True if it is cast like a spell (PHB p.111): the caster has no Dexterity bonus to
             AC that round, and if he is struck, or fails a saving throw, before it goes off
             it is lost. A blow struck in the same instant (a tie, PHB p.124) does not spoil it.
    check    THE CONTEST HOOK. If set, he must first roll this score or less on 1d20 each round
             (a 20 always fails, a 1 always succeeds). After `needs` successes in all, the effect
             lands, and it lands again on every later success while uses remain. A telepath
             against an open mind is check=16, needs=2: contact, then the power.
    range    yards. None = no limit.
    """
    name: str = "special"
    effect: Optional[Effect] = None
    uses: Optional[int] = 1
    targets: Union[str, int] = "one"
    when: int = 1
    speed: int = 0
    spell: bool = False
    check: Optional[int] = None
    needs: int = 1
    range: Optional[float] = None

    def __post_init__(self):
        if isinstance(self.effect, dict):
            self.effect = Effect(**self.effect)
        if self.effect is None:
            raise ValueError(f"{self.name}: a special needs an effect")


@dataclass
class Combatant:
    """One fighter, as the simulator needs him described. README.md has the full table.

    hp          a number, or dice rolled afresh for every fight ('3d10+3').
    ac          his full Armor Class to the front, shield and Dexterity included.
    thac0       his THAC0 before bonuses (PHB Table 53, p.121; DMG Table 39, p.53).
    attacks     list of Attack. All the hand-to-hand ones are used every round he is in reach;
                missiles are used when he is not.
    size        T, S, M, L, H or G.
    mv          movement rate. In a fight he moves ten times that many feet a round (PHB p.128).
    shield      None, 'buckler', 'small', 'medium' or 'body'. Its point is already in `ac`.
    dex_ac      how many points of `ac` are owed to Dexterity. Lost against rear attacks.
    spaces      open spaces around him (DMG p.57): 6 in the open, 5 with his back to a wall,
                3 in a doorway. The first three are front, the next two flank, the last rear.
    legs        for overbearing (PHB p.129): -2 to the attempt for every leg beyond two.
    saves       his five saving throws (PHB Table 60, p.134), as a dict or in the book's order:
                (paralyzation/poison/death, rod/staff/wand, petrification/polymorph, breath, spell).
    save_bonus  bonus to his save die by effect tag: {'poison': 2}.
    immune      effect names or tags that do nothing to him. 'ko' switches off instant knockouts.
    morale      morale rating, 2 to 20 (DMG p.71). None = never checks. Never rate a player character.
    morale_mod  the Table 50 modifiers the simulator cannot see: alignment, Hit Dice, home ground.
    leader      True for the side's leader: a target for the 'leader' tactic, and his fall is a
                morale check for his side.
    regen       (hit points, every how many rounds): (3, 1) each round; (1, 10) each turn.
    specials    list of Special.
    stance      'close' (walk up and fight; the default) or 'shoot' (stand and use missiles until
                someone reaches him).
    charge      True: he charges whenever that lets him strike a round sooner (PHB p.128).
    fire_on_approach  True: while closing he advances at half speed and throws or shoots at half
                rate (PHB p.128) instead of running flat out.
    back        yards he starts behind his own side's front line.
    init_mod    initiative modifier of his own (PHB Table 55), used by 'group' and 'individual'.
    to_hit_mod  a standing modifier to all his attack rolls (PHB Table 51: higher ground +1).
    ac_check    (score, bonus): a d20 check at the start of the fight; on the score or less
                (a 20 always fails) his AC is that much better for the whole fight. Armor
                Optimization on Athas is (score, 1) (DS-RULES p.44).
    tends       True: he spends his round tending a dying ally (Death's Door, DS-RULES p.71).
    """
    name: str
    hp: Union[int, str]
    ac: int = 10
    thac0: int = 20
    attacks: list = field(default_factory=list)
    size: str = "M"
    mv: int = 12
    shield: Optional[str] = None
    dex_ac: int = 0
    spaces: int = 6
    legs: int = 2
    saves: Optional[dict] = None
    save_bonus: dict = field(default_factory=dict)
    immune: tuple = ()
    morale: Optional[int] = None
    morale_mod: int = 0
    leader: bool = False
    regen: Optional[tuple] = None
    specials: list = field(default_factory=list)
    stance: str = "close"
    charge: bool = False
    fire_on_approach: bool = False
    back: float = 0.0
    init_mod: int = 0
    to_hit_mod: int = 0
    ac_check: Optional[tuple] = None
    tends: bool = False

    def __post_init__(self):
        self.attacks = [a if isinstance(a, Attack) else Attack(**a) for a in self.attacks]
        self.specials = [s if isinstance(s, Special) else Special(**s) for s in self.specials]
        if not isinstance(self.hp, int):
            self.hp = str(self.hp)
            _parse(self.hp)
        if self.size not in SIZES:
            raise ValueError(f"{self.name}: size must be one of {', '.join(SIZES)}")
        if self.shield is not None and self.shield not in SHIELDS:
            raise ValueError(f"{self.name}: shield must be one of {sorted(SHIELDS)} or None")
        if self.stance not in ("close", "shoot"):
            raise ValueError(f"{self.name}: stance must be 'close' or 'shoot'")
        if self.saves is not None and not isinstance(self.saves, dict):
            if len(self.saves) != 5:
                raise ValueError(f"{self.name}: give all five saving throws")
            self.saves = dict(zip(SAVES, self.saves))
        self.immune = tuple(self.immune)
        if self.regen is not None:
            self.regen = tuple(self.regen)
        if self.ac_check is not None:
            self.ac_check = tuple(self.ac_check)
        # worked out once, used every round
        self.melee = [(i, a) for i, a in enumerate(self.attacks) if a.kind != "missile"]
        if len(self.melee) > 1 and any(a.kind == "overbear" for _, a in self.melee):
            raise ValueError(f"{self.name}: a man who overbears does nothing else hand to hand that round")
        self.shots = [(i, a) for i, a in enumerate(self.attacks) if a.kind == "missile"]
        self.weapon = next((a for a in self.attacks if a.kind == "weapon"), None)


def party(spec, n, name=None):
    """n copies of one combatant, named 'Name 1' ... 'Name n'."""
    spec = spec if isinstance(spec, Combatant) else Combatant(**spec)
    base = name or spec.name
    return [replace(spec, name=f"{base} {i}") for i in range(1, n + 1)]


def _side(members):
    """Accept one Combatant, a dict, or a list of either (a dict may carry 'count': n)."""
    if isinstance(members, (Combatant, dict)):
        members = [members]
    out = []
    for m in members:
        if isinstance(m, dict):
            m = dict(m)
            n = m.pop("count", 1)
            c = Combatant(**m)
            out.extend(party(c, n) if n > 1 else [c])
        else:
            out.append(m)
    if not out:
        raise ValueError("a side needs at least one combatant")
    return out


# =============================================================================================
# 4. The fight
# =============================================================================================

class _Fighter:
    """One combatant in one fight: his description plus everything that changes in play."""

    __slots__ = ("spec", "side", "hp", "max_hp", "bruise", "status", "pos", "target", "ring",
                 "stun_until", "helpless_until", "prone", "pulled", "pins", "mods", "pending",
                 "tended", "ac_bonus", "uses", "progress", "ammo", "fell", "rushed", "struck",
                 "charging", "casting", "blocks", "answered", "action", "init")

    def __init__(self, spec, side, pos, rng):
        self.spec, self.side, self.pos = spec, side, float(pos)
        self.hp = self.max_hp = max(1, roll(spec.hp, rng))
        self.bruise = 0            # punching damage taken so far (PHB p.129)
        self.status = UP
        self.target = None         # the enemy he is fighting hand to hand
        self.ring = []             # the enemies placed around him, first comer first (DMG p.57)
        self.stun_until = 0        # last round in which he is stunned
        self.helpless_until = 0    # last round in which he is asleep, held or paralyzed
        self.prone, self.pulled, self.pins = False, 0, 0
        self.mods = []             # (last round, change to hit, change to AC)
        self.pending = []          # (round due, effect) -- poisons with an onset time
        self.tended = False
        self.ac_bonus = 0
        if spec.ac_check:
            score, bonus = spec.ac_check
            die = int(rng.random() * 20) + 1
            if die <= score and die != 20:
                self.ac_bonus = bonus
        self.uses = [s.uses for s in spec.specials]
        self.progress = [0] * len(spec.specials)
        self.ammo = [a.ammo for a in spec.attacks]
        self.fell = 0              # the round he went down
        self.rushed = 0            # the last round an overbearing attempt was made on him
        self.struck = self.charging = self.casting = False
        self.blocks, self.answered = 0, []      # shield used this round; unarmed attackers already answered
        self.action, self.init = None, 0

    def can_act(self, rnd):
        return self.status == UP and rnd > self.stun_until and rnd > self.helpless_until

    def mod(self, which, rnd):
        """Sum of his 'hinder' results still running: which=1 to hit, which=2 Armor Class."""
        return sum(m[which] for m in self.mods if m[0] >= rnd)


class _Fight:
    """One fight, played to the end. `run()` returns what happened."""

    def __init__(self, side_a, side_b, rng, opt, log=None):
        self.rng, self.rnd, self.opt, self.log = rng, rng.random, opt, log
        self.tactics = opt["tactics"]
        self.round = 0
        self.sides = ([_Fighter(s, 0, -s.back, rng) for s in side_a],
                      [_Fighter(s, 1, opt["distance"] + s.back, rng) for s in side_b])
        self.all = self.sides[0] + self.sides[1]
        self.apart = any(x.pos for x in self.all)       # does anybody start at a distance?
        self.at = {}
        self.watch = next((x for x in self.all if x.spec.name == opt["watch"]), None)
        self.took = [0, 0, 0]                           # damage the watched man takes in rounds 1-3
        self.down = [False, False, False]               # is he down at the end of rounds 1-3
        self.broke = [False, False]                     # did this side's morale fail
        self.pointblank = False                         # did a shooter with a hand weapon loose into a melee on his spot

    # ---- small helpers ----------------------------------------------------------------------

    def d(self, sides):
        return int(self.rnd() * sides) + 1

    def say(self, text):
        if self.log is not None:
            self.log.append(text)

    # ---- who fights whom, and from where ------------------------------------------------------

    def _order(self, x):
        """x's enemies still on their feet, best target first by his side's tactic."""
        foes = [e for e in self.sides[1 - x.side] if e.status == UP]
        tactic = self.tactics[x.side]
        if tactic == "weakest":
            foes.sort(key=lambda e: e.hp - e.bruise)
        elif tactic == "strongest":
            foes.sort(key=lambda e: e.bruise - e.hp)
        elif tactic == "leader":
            foes.sort(key=lambda e: not e.spec.leader)
        elif tactic == "spread":
            foes.sort(key=lambda e: sum(1 for y in e.ring if y is not x))
        return foes                                     # 'focus': the order they were listed in

    def _room(self, t, x):
        """Is there space left around t for x? (DMG p.57)"""
        used = sum(spaces_taken(y.spec.size, t.spec.size) for y in t.ring)
        return used + spaces_taken(x.spec.size, t.spec.size) <= t.spec.spaces

    def _zone(self, x, t):
        """Where x stands around t: the first comers hold the front, then the flanks, then the rear."""
        used = 0
        for y in t.ring:
            if y is x:
                break
            used += spaces_taken(y.spec.size, t.spec.size)
        return ZONES[min(used, 5)]

    def _leave(self, x):
        if x.target is not None and x in x.target.ring:
            x.target.ring.remove(x)
        x.target = None

    def _release(self, x):
        """x is out of the fight: he gives up his place, and the men around him need new targets."""
        self._leave(x)
        for y in x.ring:
            y.target = None
        x.ring = []

    def _engage(self, x):
        """The enemy x fights hand to hand: the one he has while it stands, otherwise the best by
        his side's tactic that still has room around it. 'weakest' looks again every time."""
        t = x.target
        keep = t is not None and t.status == UP
        if keep and self.tactics[x.side] != "weakest":
            return t
        for e in self._order(x):
            if e is t:
                return t
            if self._room(e, x):
                self._leave(x)
                e.ring.append(x)
                x.target = e
                return e
        return t if keep else None

    def _in_melee(self, e):
        return any(y.pos == e.pos for y in e.ring) or (e.target is not None and e.target.pos == e.pos)

    def _mark(self, x, atk):
        """Whom a missile is loosed at. PHB p.132, "Firing into a Melee": the DM counts the figures
        in the immediate area by size and rolls to see who is the target, friend or foe."""
        foes = [e for e in self._order(x) if abs(x.pos - e.pos) <= atk.range[2]]
        for e in foes:
            if not self._in_melee(e):
                return e
        if not foes or not self.opt["fire_into_melee"]:
            return None
        t = foes[0]
        crowd = [t] + [y for y in t.ring if y.pos == t.pos and y is not x]
        if t.target is not None and t.target.pos == t.pos and t.target not in crowd and t.target is not x:
            crowd.append(t.target)
        pick = self.rnd() * sum(MELEE_WEIGHT[y.spec.size] for y in crowd)
        for y in crowd:
            pick -= MELEE_WEIGHT[y.spec.size]
            if pick < 0:
                return y
        return t

    def _walk(self, x, t, dist):
        """Move x up to `dist` yards toward t, never past him."""
        gap = t.pos - x.pos
        x.pos += max(-dist, min(dist, gap))

    # ---- one round ----------------------------------------------------------------------------

    def _round(self):
        self.round += 1
        r = self.round
        self.say(f"-- round {r} --")
        for x in self.all:
            x.struck = x.charging = x.casting = False
            x.blocks, x.answered, x.action = 0, [], None
            if x.status == DYING and not x.tended:
                x.hp -= 1                               # DS-RULES p.71: "loses 1 hit point each round"
                if x.hp <= -10:
                    x.status = DEAD
                    self.say(f"{x.spec.name} bleeds out")
            elif x.status == UP:
                regen = x.spec.regen
                if regen and r > 1 and (r - 1) % regen[1] == 0:
                    x.hp = min(x.max_hp, x.hp + regen[0])
                if x.pending:
                    due = [e for when, e in x.pending if when <= r]
                    x.pending = [(when, e) for when, e in x.pending if when > r]
                    for e in due:
                        self._apply(e, x, delayed=True)
        if self.apart:
            self.at = {id(x): x.pos for x in self.all}  # where everyone stood when the round began
        actors = [x for x in self.all if x.can_act(r)]
        for x in actors:
            self._declare(x)                            # PHB p.122: intentions first ...
        actors = [x for x in actors if x.action is not None]
        self._initiative(actors)                        # ... then initiative ...
        # ... then everything in order. PHB pp.126-127: a creature's different attack forms all
        # come at its place in the order; second and later attacks with the same weapon come
        # after everyone has had a first, again in initiative order.
        queue, seq = [], 0
        for x in actors:
            kind, what = x.action
            if kind == "attack":
                for i, atk, n in what:
                    for turn in range(n):
                        for _ in range(atk.count):
                            queue.append((turn, x.init, seq, x, (i, atk)))
                            seq += 1
            else:
                queue.append((0, x.init, seq, x, None))
                seq += 1
        queue.sort(key=lambda q: q[:3])
        i = 0
        while i < len(queue):
            j = i
            while j < len(queue) and queue[j][:2] == queue[i][:2]:
                j += 1
            # Everyone with the same number acts at once (PHB p.124): a man dropped by a blow
            # struck at the same instant still strikes his own.
            able = {id(q[3]) for q in queue[i:j] if q[3].can_act(r)}
            # ... and a blow struck in the same instant does not spoil a spell: it was not struck
            # "before the spell is cast" (PHB p.111). Fixed in the independent check: a tie used
            # to cost the caster his spell whenever his enemy's blow was resolved first.
            hit_before = {id(q[3]) for q in queue[i:j] if q[3].struck}
            for _, _, _, x, what in queue[i:j]:
                if id(x) not in able:
                    continue
                kind, data = x.action
                if kind == "attack":
                    self._strike(x, *what)
                elif kind == "special":
                    self._special(x, data, id(x) in hit_before)
                elif kind == "overbear":
                    self._overbear(x, able)
                elif kind == "tend":
                    data.tended = True                  # DS-RULES p.71: a round spent on his wounds
                    self.say(f"{x.spec.name} stops {data.spec.name}'s bleeding")
            i = j
        for x in self.all:
            if x.prone and x.pulled < r:                # DRAFT: no hold on him this round, he gets up
                x.prone, x.pins = False, 0
        if self.opt["morale"]:
            self._morale()

    def _declare(self, x):
        """What x means to do this round, and any moving he does to get there."""
        s, r = x.spec, self.round
        if self.opt["deaths_door"] and s.tends:
            for ally in self.sides[x.side]:
                if ally.status == DYING and not ally.tended:
                    x.action = ("tend", ally)
                    return
        for i, sp in enumerate(s.specials):
            if x.uses[i] != 0 and r >= sp.when and self._in_range(x, sp):
                x.action = ("special", i)
                x.casting = sp.spell
                return
        shots = [(i, a) for i, a in s.shots if x.ammo[i] != 0]
        pressed = any(e.status == UP and e.pos == x.pos for e in x.ring)
        if shots and not pressed and self.opt["shooters_close"]:
            # DRAFT (independent check, 15 Nov 2026): positions are one line of yards, so an
            # enemy who has reached a shooter's spot is within a step of every man standing
            # there. With shooters_close=True a shooter with a hand-to-hand weapon then joins
            # the melee instead of loosing point-blank into it with half his shots at his own
            # side (PHB p.132). The default (False) keeps him shooting until a man engages him.
            # Neither is a rule; the two can differ by several points either way: run both.
            pressed = any(e.status == UP and abs(e.pos - x.pos) < 1e-6 for e in self.sides[1 - x.side])
        elif shots and not pressed and s.melee and s.stance == "shoot" and \
                any(e.status == UP and abs(e.pos - x.pos) < 1e-6 for e in self.sides[1 - x.side]):
            self.pointblank = True                      # the report says so: assumption 17 is in play
        if s.melee and (s.stance == "close" or not shots or pressed):
            t = self._engage(x)
            if t is None:
                if shots:                               # no room round anyone: he shoots instead
                    self._act_attack(x, shots)
                return
            if self.apart:
                # how far he has to go: as things stood when the round began, or less if the
                # other man has already come to him
                gap = min(abs(self.at[id(x)] - self.at[id(t)]), abs(x.pos - t.pos))
                step = s.mv * 10 / 3.0                  # PHB p.128: ten times his rate in feet, here in yards
                if gap > step / 2:                      # "up to half his allowed distance and still ... attack"
                    if s.charge and gap <= step * 1.5:  # PHB p.128: a charge, half as far again, then a blow
                        x.charging = True
                    elif s.fire_on_approach and shots:  # half speed and half the rate of fire
                        self._walk(x, t, step / 2)
                        self._act_attack(x, shots, half=True)
                        return
                    else:
                        self._walk(x, t, step)
                        return
                self._walk(x, t, step * 1.5 if x.charging else step / 2)
            if s.melee[0][1].kind == "overbear":
                x.action = ("overbear", s.melee[0][1])
            else:
                self._act_attack(x, s.melee)
        elif shots:
            self._act_attack(x, shots)

    def _act_attack(self, x, pairs, half=False):
        routine = []
        for i, atk in pairs:
            n = attacks_this_round(atk.frac / 2 if half else atk.frac, self.round)
            if n:
                routine.append((i, atk, n))
        if routine:
            x.action = ("attack", routine)

    def _in_range(self, x, sp):
        foes = [e for e in self.sides[1 - x.side] if e.status == UP]
        if sp.range is None:
            return bool(foes)
        return any(abs(x.pos - e.pos) <= sp.range for e in foes)

    def _initiative(self, actors):
        """PHB pp.124-126. 'side': 1d10 a side, low roll first, a tie is simultaneous. 'group'
        (optional rule): the same die, each combatant adding his own modifier -- weapon speed,
        size for natural weapons, casting time. 'individual' (optional): a die each. The other
        modes use no dice: 'alternate' gives side A the first blow in odd rounds and side B in
        even ones; 'a' and 'b' fix it; 'simultaneous' has everyone act at once."""
        mode, r = self.opt["initiative"], self.round
        # PHB p.128: a charge gives the opponents "a -2 bonus to their initiative rolls".
        charged = [-2 if any(y.charging for y in self.sides[1 - s]) else 0 for s in (0, 1)]
        die = [0, 0]
        if mode in ("side", "group"):
            die = [self.d(10) + charged[0], self.d(10) + charged[1]]
            self.say(f"initiative: A {die[0]}, B {die[1]}")
        for x in actors:
            if mode == "side":
                # PHB p.127 and DMG p.57, "Spellcasting and Initiative" -- not an optional rule:
                # a spell's casting time "is added to the caster's initiative roll".
                x.init = die[x.side] + self._casting(x)
            elif mode == "group":
                x.init = die[x.side] + self._speed(x)
            elif mode == "individual":
                x.init = self.d(10) + charged[x.side] + self._speed(x)
            elif mode == "alternate":
                x.init = (x.side + r + 1) % 2
            elif mode == "a":
                x.init = x.side
            elif mode == "b":
                x.init = 1 - x.side
            else:
                x.init = 0

    @staticmethod
    def _casting(x):
        """The casting time of the spell x is casting this round, or 0 (PHB p.127)."""
        kind, what = x.action
        if kind == "special" and x.spec.specials[what].spell:
            return x.spec.specials[what].speed
        return 0

    def _speed(self, x):
        """A combatant's own initiative modifier (PHB p.125, Table 56)."""
        kind, what = x.action
        speed = 0
        if kind == "attack":
            atk = what[0][1]
            if atk.speed is not None:
                speed = atk.speed
            elif atk.kind == "natural":
                speed = NATURAL_SPEED[x.spec.size]
        elif kind == "special":
            speed = x.spec.specials[what].speed
        return speed + x.spec.init_mod

    # ---- attacks ------------------------------------------------------------------------------

    def _strike(self, x, i, atk):
        """One attack from x's routine, at whoever he is now fighting."""
        if atk.kind == "missile":
            if x.ammo[i] == 0:
                return
            t = self._mark(x, atk)
            if t is None:
                return
            if x.ammo[i] is not None:
                x.ammo[i] -= 1
            gap = abs(x.pos - t.pos)                    # PHB p.131: medium range -2, long range -5
            self._swing(x, atk, t, "front", 0 if gap <= atk.range[0] else -2 if gap <= atk.range[1] else -5)
            return
        t = self._engage(x)
        if t is None or abs(x.pos - t.pos) > 1e-6:
            return                                      # nobody left in reach: the blow is lost
        if atk.kind == "punch" and not self._dares(x, t):
            return
        self._swing(x, atk, t, self._zone(x, t), 2 if x.charging else 0)    # PHB p.128: +2 on a charge

    def _dares(self, x, t):
        """PHB p.130, "Weapons in Defense": "an armed defender is automatically allowed to strike
        with his weapon before the unarmed attack is made, regardless of the initiative die roll
        ... the defender gains a +4 bonus to his attack and damage rolls. If the attacker survives,
        he can then attempt his attack." Taken as one extra blow against each unarmed attacker
        each round (DRAFT: the book does not say how often). True if x may still punch."""
        weapon = t.spec.weapon
        if weapon is None or x in t.answered or not t.can_act(self.round):
            return True
        t.answered.append(x)
        self._swing(t, weapon, x, "front", 4, 4)
        return x.can_act(self.round)

    def _ac(self, t, a, zone, missile=False):
        """The Armor Class this one attack meets (see armor_class)."""
        spec, shielded = t.spec, True
        if spec.shield:
            _, limit, covers_flank = SHIELDS[spec.shield]
            if limit is not None and (zone == "front" or (zone == "flank" and covers_flank)):
                if self.opt["shield_per"] == "attacker" and a in t.ring:
                    shielded = t.ring.index(a) < limit      # a reading: the first N men round him, all their blows
                else:                                       # PHB p.101: N attacks a round. DRAFT: the first N
                    shielded = t.blocks < limit
                    t.blocks += shielded
        ac = armor_class(spec, zone, shielded, missile, t.casting or t.charging)
        if t.charging:
            ac += 1                                     # PHB p.128: "they suffer an AC penalty of 1"
        if t.mods:
            ac += t.mod(2, self.round)
        return ac - t.ac_bonus

    def _swing(self, a, atk, t, zone, hit_mod=0, dmg_mod=0):
        """One attack roll by a against t, and its damage. True on a hit."""
        r = self.round
        ac = self._ac(t, a, zone, atk.kind == "missile")
        bonus = atk.to_hit + a.spec.to_hit_mod + hit_mod
        if a.mods:
            bonus += a.mod(1, r)
        if zone == "rear":
            bonus += 2                                  # PHB p.120, Table 51: rear attack +2
        if t.prone or r <= t.stun_until:
            bonus += 4                                  # Table 51: defender stunned or prone +4
        need = (a.spec.thac0 if atk.thac0 is None else atk.thac0) - ac
        die = self.d(20)
        auto = r <= t.helpless_until                    # Table 51: sleeping or held -- automatic
        if atk.kind == "punch":
            return self._punch(a, atk, t, die, die + bonus, need, auto)
        # PHB p.121: "a roll of 20 is always considered a hit and a roll of 1 is always a miss"
        hit = auto or die == 20 or (die != 1 and die + bonus >= need)
        if not hit:
            self.say(f"{a.spec.name} {atk.name} at {t.spec.name} ({zone}, AC {ac}): "
                     f"needs {need - bonus}, rolls {die}, misses")
            return False
        large = atk.damage_large and t.spec.size in "LHG"       # PHB p.139; Table 44
        dmg = max(1, roll(atk.damage_large if large else atk.damage, self.rng) + dmg_mod)   # p.139: never under 1
        self.say(f"{a.spec.name} {atk.name} at {t.spec.name} ({zone}, AC {ac}): "
                 f"needs {need - bonus}, rolls {die}, hits for {dmg}")
        self._hurt(t, dmg)
        if atk.effect is not None:
            self._apply(atk.effect, t)
        return True

    def _punch(self, a, atk, t, die, total, need, auto):
        """PHB p.129. "A normal attack roll is made"; on a hit, "cross-index the character's
        modified attack roll" on Table 58 for damage and % K.O. "Punching and wrestling attacks
        can succeed on attack rolls of 1 or less", so a natural 1 is no automatic miss. The
        Strength bonus applies -- here to every row, the 0-damage ones too (DRAFT). A gladiator
        may add or take away `adjust` after the roll (DS-RULES p.25, read as exactly that many
        points or none); a specialist may move the result `shift` rows (DS-WW p.29)."""
        best = None
        for g in ((atk.adjust, 0, -atk.adjust) if atk.adjust else (0,)):
            if not (auto or die == 20 or total + g >= need):
                continue
            row = max(0, min(20, total + g))
            for c in range(-atk.shift, atk.shift + 1):
                dmg, ko = PUNCH[max(0, min(20, row + c))]
                key = (dmg, ko) if atk.prefer == "damage" else (ko, dmg)
                if best is None or key > best[0]:
                    best = (key, dmg, ko, max(0, min(20, row + c)))
        if best is None:
            self.say(f"{a.spec.name} {atk.name} at {t.spec.name}: rolls {die} ({total}), misses")
            return False
        _, dmg, ko, row = best
        dealt = 0 if atk.pull else max(0, dmg + roll(atk.damage, self.rng))
        t.bruise += dealt                               # 25% real, 75% temporary: split after the fight
        t.struck = t.struck or dealt > 0
        if t is self.watch and self.round <= 3:
            self.took[self.round - 1] += dealt
        text = f"{a.spec.name} {atk.name} at {t.spec.name}: rolls {die}, row {row}, {dealt} points"
        # "% K.O. ... If this number or less is rolled on percentile dice, the victim is stunned
        # for 1d10 rounds."
        if "ko" not in t.spec.immune and self.d(100) <= ko:
            t.stun_until = max(t.stun_until, self.round + self.d(10))
            text += f", stunned until round {t.stun_until}"
        self.say(text)
        self._check(t)
        return True

    def _hurt(self, t, dmg):
        """Take hit points away and see whether he is still up."""
        if t.status in (DEAD, FLED):
            return
        t.hp -= dmg
        t.struck = True
        if t is self.watch and self.round <= 3:
            self.took[self.round - 1] += dmg
        # PHB p.141, Death From Massive Damage: 50 or more points from a single attack is a
        # saving throw against death, or he dies.
        if dmg >= 50 and self.opt["massive_damage"] and t.spec.saves and t.hp > 0:
            if self.d(20) < t.spec.saves["ppd"]:
                self._kill(t)
                return
        self._check(t)

    def _kill(self, t):
        if t.status == UP:
            t.fell = self.round
        self._release(t)
        t.hp = min(t.hp, 0)
        t.status = DEAD
        self.say(f"   {t.spec.name} is dead")

    def _check(self, t):
        """PHB p.141: at 0 hit points a character is slain. With Hovering on Death's Door
        (DS-RULES p.71) he instead "falls to the ground unconscious" at 0 and is alive until -10.
        PHB p.129: at 0 from punching, or punching and wounds together, he "immediately falls
        unconscious"."""
        if t.status in (DEAD, FLED):
            return
        if t.hp <= 0:
            new = DYING if (self.opt["deaths_door"] and t.hp > -10) else DEAD
        elif t.hp - t.bruise <= 0:
            new = OUT_COLD
        else:
            return
        if t.status == UP:
            t.fell = self.round
            self._release(t)
            self.say(f"   {t.spec.name} is down ({new}, {t.hp} hp)")
        if not (t.status == PINNED and new == OUT_COLD):
            t.status = new

    def _overbear(self, x, able):
        """PHB pp.129-130. "To overbear an opponent, a normal attack roll is made", modified by 4
        for every size class between them and by -2 for every leg the defender has beyond two.
        Several attackers make "only one attack roll with a +1 bonus for each attacker beyond the
        first", at the to-hit number of the weakest, with the size of the largest. A success
        pulls him down; "a character can be pinned if further successful overbearing attacks are
        rolled each round", without the +4 for a prone target."""
        r = self.round
        t = self._engage(x)
        if t is None or t.rushed == r or abs(x.pos - t.pos) > 1e-6:
            return
        t.rushed = r
        group = [y for y in t.ring if (id(y) in able or y.can_act(r)) and y.action
                 and y.action[0] == "overbear" and abs(y.pos - t.pos) < 1e-6]
        # The armed defender strikes first, at +4 to hit and damage (PHB p.130). DRAFT: one blow
        # against the group; overbear_strikes='each' gives him one at every man who closes.
        weapon = t.spec.weapon
        if weapon is not None and t.can_act(r):
            for y in (group if self.opt["overbear_strikes"] == "each" else group[:1]):
                self._swing(t, weapon, y, "front", 4, 4)
            group = [y for y in group if y.can_act(r)]
        if not group:
            return
        ac = t.spec.ac - t.ac_bonus + (t.mod(2, r) if t.mods else 0)
        need = max(y.spec.thac0 - y.action[1].to_hit - y.spec.to_hit_mod for y in group) - ac
        need -= len(group) - 1
        need -= 4 * (max(SIZES.index(y.spec.size) for y in group) - SIZES.index(t.spec.size))
        need += 2 * max(0, t.spec.legs - 2)
        die = self.d(20)
        won = die == 20 or (die != 1 and die >= need)
        self.say(f"{len(group)} try to overbear {t.spec.name}: need {need}, roll {die}"
                 + (", and have him" if won else ""))
        if not won:
            return
        t.pulled = r
        if not t.prone:
            t.prone = True                              # pulled down
            return
        t.pins += 1
        if t.pins >= self.opt["pin_after"]:             # DRAFT: so many further successes and he is held
            t.fell = r
            self._release(t)
            t.status = PINNED
            self.say(f"   {t.spec.name} is pinned")

    # ---- spells, breath, poison, powers ---------------------------------------------------------

    def _special(self, x, i, struck=None):
        sp, r = x.spec.specials[i], self.round
        if sp.spell and (x.struck if struck is None else struck):
            # PHB p.111: "if the spellcaster is struck by a weapon or fails to make a saving throw
            # before the spell is cast, the caster's concentration is disrupted. The spell is lost".
            self.say(f"{x.spec.name} loses {sp.name}: struck while casting")
            self._spend(x, i)
            return
        if sp.check is not None:
            # A power check (PHBR5, "Power Checks", under the marker "Table 1:"): 1d20 at or under
            # the score; "A '20' always indicates failure. A '1' always indicates ... success".
            die = self.d(20)
            if die != 1 and (die == 20 or die > sp.check):
                self.say(f"{x.spec.name} {sp.name}: check {sp.check}, rolls {die}, fails")
                return
            x.progress[i] += 1
            if x.progress[i] < sp.needs:
                self.say(f"{x.spec.name} {sp.name}: check made ({x.progress[i]} of {sp.needs})")
                return
        foes = self._order(x)
        if sp.range is not None:
            foes = [e for e in foes if abs(x.pos - e.pos) <= sp.range]
        if sp.targets != "all":
            foes = foes[:1 if sp.targets == "one" else int(sp.targets)]
        self.say(f"{x.spec.name} uses {sp.name}")
        for t in foes:
            self._apply(sp.effect, t)
        self._spend(x, i)

    def _spend(self, x, i):
        if x.uses[i] is not None:
            x.uses[i] -= 1

    def _apply(self, eff, t, delayed=False):
        """Saving throw, then the result. PHB p.134: "The result must be equal to or greater than
        the character's saving throw number." No roll succeeds or fails automatically."""
        if t.status in (DEAD, FLED):
            return
        immune = t.spec.immune
        if eff.name in immune or any(tag in immune for tag in eff.tags):
            self.say(f"   {eff.name} does nothing to {t.spec.name}")
            return
        if eff.delay and not delayed:
            t.pending.append((self.round + max(1, roll(eff.delay, self.rng)), eff))
            return
        saved = False
        if eff.save:
            if t.spec.saves is None:
                raise ValueError(f"{t.spec.name} needs saving throws to resist {eff.name}")
            die = self.d(20)
            total = die + eff.save_mod + sum(t.spec.save_bonus.get(tag, 0) for tag in eff.tags)
            saved = total >= t.spec.saves[eff.save]
            if not saved:
                t.struck = True                         # PHB p.111: a failed save disrupts a spell
            self.say(f"   {t.spec.name} saves against {eff.name}: needs {t.spec.saves[eff.save]}, "
                     f"rolls {total}, {'made' if saved else 'failed'}")
        result = eff.made if saved else eff.fail
        if not result:
            return
        r = self.round
        if result.get("dead"):
            self._kill(t)
            return
        if result.get("half"):
            self._hurt(t, roll(eff.fail.get("damage", 0), self.rng) // 2)
        elif result.get("damage"):
            self._hurt(t, max(0, roll(result["damage"], self.rng)))
        if "out" in result:
            t.helpless_until = max(t.helpless_until, r + roll(result["out"], self.rng))
        if "stun" in result:
            t.stun_until = max(t.stun_until, r + roll(result["stun"], self.rng))
        if "hinder" in result:
            h = result["hinder"]
            last = r + roll(h["rounds"], self.rng) if h.get("rounds") else 10 ** 9
            t.mods.append((last, h.get("to_hit", 0), h.get("ac", 0)))
        if "then" in result:
            self._apply(result["then"], t)

    # ---- morale ---------------------------------------------------------------------------------

    def _morale(self):
        """DMG p.71. Checks are made when "25% of their group has fallen", when "50% of their
        group has fallen", when "a companion is slain after more than 50% of the group has
        fallen", and when "their leader deserts or is slain". "Roll 2d10. If the total rolled on
        the dice is equal to or less than the morale rating, the creature is unaffected ... If
        the roll is greater, it panics and flees". One roll is made for the side and read against
        each member's own rating; checks are made at the end of the round (DRAFT timing, as
        SJ-CONC p.62 does it)."""
        r = self.round
        for s in (0, 1):
            side = self.sides[s]
            new = [x for x in side if x.fell == r]
            if not new or all(x.spec.morale is None for x in side) or self._beaten(1 - s):
                continue                                # nobody runs from an enemy already beaten
            n = len(side)
            gone = sum(1 for x in side if x.status != UP)
            before = gone - len(new)
            checks = (before * 4 < n <= gone * 4) + (before * 2 < n <= gone * 2) + (before * 2 > n)
            checks += any(x.spec.leader for x in new)
            for extra in range(checks):
                dice = self.d(10) + self.d(10)
                for x in side:
                    if x.status != UP or x.spec.morale is None:
                        continue
                    rating = x.spec.morale + x.spec.morale_mod + self._morale_mods(x) \
                        + extra * MORALE_MODS["extra_check"]
                    if dice > rating:
                        self._release(x)
                        x.status = FLED
                        self.broke[s] = True
                        self.say(f"{x.spec.name} breaks and runs (morale {rating}, rolled {dice})")

    def _morale_mods(self, x):
        side, foes = self.sides[x.side], self.sides[1 - x.side]
        gone = sum(1 for y in side if y.status != UP)
        loss = max(gone / len(side), 1 - (x.hp - x.bruise) / x.max_hp)
        m = MORALE_MODS["lost_half"] if loss >= 0.5 else MORALE_MODS["lost_quarter"] if loss >= 0.25 else 0
        if all(y.status == UP for y in foes):
            m += MORALE_MODS["no_enemy_slain"]
        if any(y.spec.leader and y.status != UP for y in side):
            m += MORALE_MODS["leader_lost"]
        mine, theirs = len(side) - gone, sum(1 for y in foes if y.status == UP)
        if theirs >= 3 * mine:
            m += MORALE_MODS["outnumbered"]
        elif mine >= 3 * theirs:
            m += MORALE_MODS["outnumber"]
        return m

    # ---- the whole fight ------------------------------------------------------------------------

    def _beaten(self, s):
        """A side has lost when nobody on it can fight on: all are down, fled, pinned or helpless.
        PHB p.120: a sleeping or held defender, once "no other fighting is going on", "can be
        slain automatically"."""
        return not any(x.status == UP and x.helpless_until <= self.round for x in self.sides[s])

    def _is_down(self, x):
        return x.status != UP or x.helpless_until > self.round

    def run(self):
        a_out = b_out = False
        while self.round < self.opt["max_rounds"] and not (a_out or b_out):
            self._round()
            a_out, b_out = self._beaten(0), self._beaten(1)
            if self.watch is not None and self.round <= 3:
                self.down[self.round - 1] = self._is_down(self.watch)
        w = self.watch
        if w is not None:
            for r in range(self.round, 3):
                self.down[r] = self._is_down(w)
        winner = None if a_out == b_out else (1 if a_out else 0)
        left = None
        if winner is not None:
            left = sum(self._real_hp(x) for x in self.sides[winner] if x.status == UP)
        fate = hp = None
        if w is not None:
            hp = self._real_hp(w)
            fate = w.status
            if w.status == UP and w.helpless_until > self.round:
                fate = "helpless"
            elif w.status == DYING:
                friends = winner == w.side and any(y.status == UP for y in self.sides[w.side])
                fate = "dying, tended" if (w.tended or friends) else "dying, untended"
        rout = winner is not None and self.broke[1 - winner]
        return winner, self.round, left, tuple(self.down), tuple(self.took), fate, hp, rout, self.pointblank

    @staticmethod
    def _real_hp(x):
        """Hit points once the fight is over: "Only 25% of the damage caused by a bare-handed
        attack is normal damage. The remaining 75% is temporary ... calculate the percentage
        split at the end of all combat" (PHB p.129). A half is rounded down, as in the example
        on PHBR1 p.82."""
        return x.hp - math.ceil(x.bruise / 4 - 0.5)


# =============================================================================================
# 5. Many fights, and the report
# =============================================================================================

_DEFAULTS = {
    "tactics": ("focus", "focus"),  # one word a side: focus, spread, weakest, strongest, leader
    "initiative": "side",           # side, group, individual, alternate, a, b, simultaneous
    "distance": 0.0,                # yards between the two sides when the fight begins
    "watch": None,                  # name of the character to follow
    "deaths_door": False,           # Hovering on Death's Door (DS-RULES p.71)
    "morale": False,                # DMG morale checks for combatants that have a rating
    "shield_per": "attack",         # 'attack': PHB p.101 as written. 'attacker': the first N attackers
    "overbear_strikes": "one",      # blows an armed man gets at a group overbearing him: 'one' or 'each'
    "pin_after": 1,                 # further successes, once he is down, that pin him
    "fire_into_melee": True,        # do archers shoot at a target their friends are fighting?
    "shooters_close": False,        # True: a shooter whose spot an enemy has reached draws steel (DRAFT)
    "massive_damage": True,         # PHB p.141: 50 points from one attack, save against death
    "max_rounds": 100,              # a fight still going after this many rounds has no winner
}


def _options(given):
    unknown = set(given) - set(_DEFAULTS)
    if unknown:
        raise TypeError(f"unknown option(s): {', '.join(sorted(unknown))}")
    opt = dict(_DEFAULTS, **given)
    if isinstance(opt["tactics"], str):
        opt["tactics"] = (opt["tactics"], opt["tactics"])
    opt["tactics"] = tuple(opt["tactics"])
    if len(opt["tactics"]) != 2 or any(t not in TACTICS for t in opt["tactics"]):
        raise ValueError(f"tactics must be two of {TACTICS}")
    if opt["initiative"] not in INITIATIVE:
        raise ValueError(f"initiative must be one of {INITIATIVE}")
    if opt["shield_per"] not in ("attack", "attacker"):
        raise ValueError("shield_per must be 'attack' or 'attacker'")
    if opt["overbear_strikes"] not in ("one", "each"):
        raise ValueError("overbear_strikes must be 'one' or 'each'")
    return opt


def _sides(side_a, side_b, opt):
    a, b = _side(side_a), _side(side_b)
    names = [c.name for c in a + b]
    if len(set(names)) != len(names):
        raise ValueError("every combatant needs a different name (use party() for copies)")
    if opt["watch"] is not None and opt["watch"] not in names:
        raise ValueError(f"nobody is called {opt['watch']!r}")
    return a, b


def quantile(dist, q):
    """The smallest value v with P(X <= v) >= q, for a Counter or an exact {value: probability}."""
    total = sum(dist.values())
    run = 0
    for v in sorted(dist):
        run += dist[v]
        if run >= q * total:
            return v
    return max(dist)


def mean(dist):
    """Average of a Counter or of an exact {value: probability}."""
    total = sum(dist.values())
    return sum(v * n for v, n in dist.items()) / total if total else float("nan")


def chance_at_least(dist, value):
    """P(X >= value) for a Counter or an exact {value: probability}."""
    return sum(n for v, n in dist.items() if v >= value) / sum(dist.values())


class Report:
    """What `simulate` found. The numbers are plain attributes; `summary()` prints them.

    trials, seed      how many fights, and the seed that reproduces them
    wins              [fights side A won, fights side B won]
    draws             fights with no winner: both sides down in the same exchange, or the round limit
    routs             [fights A won because B's morale broke, the same for B]
    rounds            Counter: rounds the fight lasted
    hp_left           [Counter, Counter]: total hit points of the winners still standing, by winner
    watch             the name followed, or None
    down_by           [n, n, n]: fights in which he was down at the end of rounds 1, 2 and 3
    round_damage      [Counter, Counter, Counter]: damage he took in rounds 1, 2 and 3
    fate              Counter: how the fight left him
    watch_hp          Counter: his hit points at the end, in the fights his side won
    pointblank        fights in which a shooter with a hand weapon kept loosing into a melee
                      on his own spot (README assumption 17); summary() then says so
    """

    def __init__(self, trials, seed, watch, max_rounds):
        self.trials, self.seed, self.watch, self.max_rounds = trials, seed, watch, max_rounds
        self.wins, self.draws, self.routs = [0, 0], 0, [0, 0]
        self.rounds = Counter()
        self.hp_left = [Counter(), Counter()]
        self.down_by = [0, 0, 0]
        self.round_damage = [Counter(), Counter(), Counter()]
        self.fate = Counter()
        self.watch_hp = Counter()
        self.watch_side = None
        self.pointblank = 0

    def _add(self, result):
        winner, rounds, left, down, took, fate, hp, rout, pointblank = result
        self.pointblank += pointblank
        self.rounds[rounds] += 1
        if winner is None:
            self.draws += 1
        else:
            self.wins[winner] += 1
            self.hp_left[winner][left] += 1
            self.routs[winner] += rout
        if self.watch is not None:
            for i in range(3):
                self.down_by[i] += down[i]
                self.round_damage[i][took[i]] += 1
            self.fate[fate] += 1
            if winner is not None and winner == self.watch_side:
                self.watch_hp[hp] += 1

    @staticmethod
    def _index(side):
        return side if side in (0, 1) else "AB".index(str(side).upper())

    def rate(self, side="A"):
        """Share of the fights that side won, 0 to 1."""
        return self.wins[self._index(side)] / self.trials

    def margin(self, side="A"):
        """Half-width of the 95% interval on that share: the answer is good to about this much."""
        p = self.rate(side)
        return 1.96 * math.sqrt(p * (1 - p) / self.trials)

    def down_rate(self, rnd):
        """Share of the fights in which the watched character was down by the end of round 1, 2 or 3."""
        return self.down_by[rnd - 1] / self.trials

    def to_dict(self):
        return {
            "trials": self.trials, "seed": self.seed, "wins": list(self.wins), "draws": self.draws,
            "routs": list(self.routs), "rounds": dict(sorted(self.rounds.items())),
            "hp_left": [dict(sorted(c.items())) for c in self.hp_left], "watch": self.watch,
            "down_by": list(self.down_by), "round_damage": [dict(sorted(c.items())) for c in self.round_damage],
            "fate": dict(self.fate), "watch_hp": dict(sorted(self.watch_hp.items())),
            "pointblank": self.pointblank,
        }

    def summary(self, title=None):
        n = self.trials
        out = [title] if title else []
        out.append(f"{n:,} fights, seed {self.seed}")
        for i, label in enumerate("AB"):
            line = f"  side {label} wins {100 * self.wins[i] / n:5.1f}%  (+/- {100 * self.margin(i):.1f})"
            if self.routs[i]:
                line += f"   [{100 * self.routs[i] / n:.1f}% after the other side broke and ran]"
            out.append(line)
        if self.draws:
            out.append(f"  no winner   {100 * self.draws / n:5.1f}%  (both down in the same exchange, "
                       f"or still fighting after {self.max_rounds} rounds)")
        out.append(f"  rounds: average {mean(self.rounds):.1f}, half are over by round {quantile(self.rounds, 0.5)}, "
                   f"nine in ten by round {quantile(self.rounds, 0.9)}, longest {max(self.rounds)}")
        for i, label in enumerate("AB"):
            left = self.hp_left[i]
            if left:
                out.append(f"  hit points side {label} has left when it wins: average {mean(left):.1f}, "
                           f"middle {quantile(left, 0.5)}, one win in ten with {quantile(left, 0.1)} or fewer, "
                           f"least {min(left)}")
        if self.watch is not None:
            out.append(f"  {self.watch}:")
            out.append("    down by the end of round 1: {:.1f}%   round 2: {:.1f}%   round 3: {:.1f}%".format(
                *(100 * d / n for d in self.down_by)))
            for i, taken in enumerate(self.round_damage):
                out.append(f"    damage taken in round {i + 1}: average {mean(taken):.1f}, "
                           f"one fight in ten {quantile(taken, 0.9)} or more, worst seen {max(taken)}")
            ends = ", ".join(f"{k} {100 * v / n:.1f}%" for k, v in self.fate.most_common())
            out.append(f"    at the end: {ends}")
        if self.pointblank:
            out.append(f"  NOTE: in {100 * self.pointblank / n:.0f}% of fights a shooter with a hand weapon kept "
                       "shooting into a melee on his own spot (README assumption 17). Run it again with "
                       "shooters_close=True: the two can differ by ten points.")
        return "\n".join(out)

    def __str__(self):
        return self.summary()


def simulate(side_a, side_b, trials=10000, seed=1, **options):
    """Fight side A against side B `trials` times and return a Report.

    Each side is a list of Combatant (or one Combatant). Options, with their defaults, are in
    _DEFAULTS above; README.md explains each. The result depends only on the arguments: the
    same seed gives the same Report.
    """
    opt = _options(options)
    a, b = _sides(side_a, side_b, opt)
    rng = random.Random(seed)
    report = Report(trials, seed, opt["watch"], opt["max_rounds"])
    if opt["watch"] is not None:
        report.watch_side = 0 if any(c.name == opt["watch"] for c in a) else 1
    for _ in range(trials):
        report._add(_Fight(a, b, rng, opt).run())
    return report


def play(side_a, side_b, seed=1, **options):
    """Play ONE fight and return it blow by blow, as a list of lines: for checking a set-up by
    eye before trusting ten thousand of them."""
    opt = _options(options)
    a, b = _sides(side_a, side_b, opt)
    log = []
    fight = _Fight(a, b, random.Random(seed), opt, log)
    winner = fight.run()[0]
    log.append("== " + ("no winner" if winner is None else f"side {'AB'[winner]} wins")
               + f" after {fight.round} round(s) ==")
    for x in fight.all:
        log.append(f"   {x.spec.name}: {x.status}, {x.hp} hp" + (f", {x.bruise} punching damage" if x.bruise else ""))
    return log


# =============================================================================================
# 6. The exact worst round
# =============================================================================================

def worst_round(defender, attackers, rnd=2, shield_per="attack"):
    """Exact arithmetic, no dice: the distribution of the damage `defender` takes in one round
    in which every attacker who can find room reaches him and uses his whole hand-to-hand
    routine. Returns {damage: probability} as Fractions.

    The attackers stand in the order given, first in front (DMG p.57); the shield, the flanks
    and the rear are reckoned as in a simulated fight. `rnd` picks the round for rates like
    3/2: round 2 is the heavy one. Punches, overbearing, missiles, specials and effects riding
    on a hit are left out -- add those by hand. The defender's `ac_check` is not counted (it
    is a round in which the check failed).

    Use it for the threat check's worst-plausible-round test:

        dist = worst_round(hero, foes)
        quantile(dist, 0.9)            # "average-bad dice": one round in ten is this bad or worse
        chance_at_least(dist, 33)      # chance that this one round takes 33 hit points or more
    """
    d = _side(defender)[0]
    seated, used = [], 0                                # (attacker, where he stands, his place in the ring)
    for a in _side(attackers):
        need = spaces_taken(a.size, d.size)
        if used + need <= d.spaces:
            seated.append((a, ZONES[min(used, 5)], len(seated)))
            used += need
    blows = []                                          # in the order they would fall
    for a, zone, place in seated:
        for atk in a.attacks:
            if atk.kind in ("weapon", "natural"):
                for turn in range(attacks_this_round(atk.frac, rnd)):
                    blows.extend([(turn, a, zone, place, atk)] * atk.count)
    blows.sort(key=lambda b: b[0])
    limit = SHIELDS[d.shield][1] if d.shield else None
    covers_flank = SHIELDS[d.shield][2] if d.shield else False
    blocks = 0
    dist = {0: Fraction(1)}
    for _, a, zone, place, atk in blows:
        shielded = True
        if limit is not None and (zone == "front" or (zone == "flank" and covers_flank)):
            if shield_per == "attacker":
                shielded = place < limit
            else:
                shielded = blocks < limit
                blocks += shielded
        ac = armor_class(d, zone, shielded)
        thac0 = a.thac0 if atk.thac0 is None else atk.thac0
        p = hit_chance(thac0, ac, atk.to_hit + a.to_hit_mod + (2 if zone == "rear" else 0))
        dice = atk.damage_large if (atk.damage_large and d.size in "LHG") else atk.damage
        new = {}
        for total, q in dist.items():
            new[total] = new.get(total, 0) + q * (1 - p)
            for dmg, pd in _dist(dice):
                key = total + max(1, dmg)
                new[key] = new.get(key, 0) + q * p * pd
        dist = new
    return dict(sorted(dist.items()))


# =============================================================================================
# 7. Command line
# =============================================================================================

def main(argv=None):
    """fightsim.py FIGHT.json [--trials N] [--seed S] [--show] [--json]

    FIGHT.json holds {"a": [combatants], "b": [combatants], "options": {...}}. A combatant is
    the Combatant fields as a JSON object, plus an optional "count": n for n copies.
    """
    ap = argparse.ArgumentParser(description="AD&D 2nd Edition fight simulator")
    ap.add_argument("fight", help="JSON file describing the two sides")
    ap.add_argument("--trials", type=int, default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--show", action="store_true", help="print one fight blow by blow instead")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    args = ap.parse_args(argv)
    with open(args.fight, encoding="utf-8") as fh:
        spec = json.load(fh)
    options = dict(spec.get("options", {}))
    trials = args.trials or options.pop("trials", 10000)
    seed = args.seed if args.seed is not None else options.pop("seed", 1)
    options.pop("trials", None)
    options.pop("seed", None)
    if args.show:
        print("\n".join(play(spec["a"], spec["b"], seed=seed, **options)))
        return 0
    report = simulate(spec["a"], spec["b"], trials=trials, seed=seed, **options)
    print(json.dumps(report.to_dict(), indent=1) if args.json else report.summary(spec.get("title")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
