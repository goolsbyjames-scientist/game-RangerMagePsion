#!/usr/bin/env python3
"""Best-of-a-million tribal wild talent for Ranger Mage Psion's character
(James, 13 Dec 2026): Savia, half-elf ranger/preserver/psionicist with the
tribal psionicist kit (DS-WW p.28), rolled before her class powers are
chosen (house rules s.5). The rule for "best" is fixed here, before rolling.

ROLL: 1,000,000 wild talents on DS-WW Tables I-VII (pp.94-95), with the
tables, ranges and special results of tools/athas-best-of-million.py (ranges
reconstructed from a garbled scan: DRAFT there, carried unchanged). Up to
three powers; prerequisites come free and don't count (house rules s.5).

WANTED (James): Telempathic Projection; Time Duplicate; Animal Affinity or
Metamorphosis (one target). A "choose" result counts toward a target still
missing that it can cover: a Telepathy devotion choice -> Telempathic
Projection; a Psychoportation devotion choice -> Time Duplicate; a
Psychometabolism science choice or an any-science choice -> Animal Affinity.

PSPs (PHBR5, Wild Talents): each power once, plus its maintenance four times
if it can be maintained, for every power and every prerequisite (each power
counted once), costs from rules/reference/psionic-powers.md. A "choose"
result not spent on a target counts as its highest-PSP option.

RANK: 1. targets hit; 2. wild talent PSPs; 3. number of powers. Ties go to
the earliest.

Usage: python tools/best-of-million-wild-talent-rmp.py [seed] [N]
"""
import random, re, sys, os
from collections import Counter

argv = sys.argv
seed = int(argv[1]) if len(argv) > 1 else random.SystemRandom().randrange(2**32)
N = int(argv[2]) if len(argv) > 2 else 1_000_000
R = random.Random(seed)
d = lambda n: R.randint(1, n)
pct = lambda: d(100)  # 1..100, 100 = "00"

def table(spec):
    out = {}
    for lo, hi, name in spec:
        for i in range(lo, hi + 1):
            out[i] = name
    return out

# Special results on devotion tables II-VI
CH, TW, A2, A3 = "CHOOSE", "TWICE", "AGAIN2", "AGAIN3"
tail = [(88, 90, CH), (91, 94, TW), (95, 98, A2), (99, 100, A3)]

DISC = {
 "Clairsentience": table([(1,7,"All-Round Vision"),(8,11,"Bone Reading*"),(12,17,"Combat Mind"),
   (18,25,"Danger Sense"),(26,28,"Environment"),(29,34,"Feel Moisture"),(35,35,"Feel Sound"),
   (36,36,"Feel Light"),(37,37,"Hear Light"),(38,44,"Know Course"),(45,48,"Know Location"),
   (49,56,"Know Direction"),(57,60,"Poison Sense"),(61,64,"Radial Navigation"),(65,65,"See Magic"),
   (66,68,"See Sound"),(69,70,"See Ethereal"),(71,76,"Sensitivity to Observation*"),
   (77,78,"Spirit Sense"),(79,81,"Watcher's Ward"),(82,87,"Weather Prediction*")] + tail),
 "Psychokinesis": table([(1,4,"Animate Object*"),(5,13,"Animate Shadow"),(14,18,"Ballistic Attack"),
   (19,21,"Compact"),(22,29,"Concentrate Water*"),(30,33,"Control Body*"),(34,39,"Control Flames*"),
   (40,44,"Control Sound"),(45,49,"Control Light"),(50,52,"Control Wind*"),(53,54,"Cryokinesis"),
   (55,57,"Deflect*"),(58,66,"Levitation*"),(67,69,"Magnetize"),(70,71,"Molecular Bonding"),
   (72,76,"Molecular Agitation"),(77,80,"Return Flight"),(81,85,"Soften"),(86,87,"Static Discharge*")] + tail),
 "Psychometabolism": table([(1,5,"Absorb Disease"),(6,7,"Accelerate"),(8,9,"Adrenalin Control"),(10,10,"Aging"),
   (11,14,"Biofeedback"),(15,16,"Body Control"),(17,17,"Body Weaponry"),(18,22,"Body Equilibrium"),
   (23,23,"Carapace"),(24,28,"Catfall"),(29,30,"Cause Decay"),(31,31,"Cause Sleep"),(32,39,"Cell Adjustment"),
   (40,41,"Chameleon Power"),(42,43,"Chemical Simulation"),(44,46,"Displacement"),(47,47,"Double Pain"),
   (48,49,"Ectoplasmic Form"),(50,55,"Enhanced Strength"),(56,56,"Expansion"),(57,61,"Flesh Armor"),
   (62,65,"Graft Weapon"),(66,69,"Heightened Senses"),(70,70,"Immovability"),(71,75,"Lend Health"),
   (76,77,"Mind Over Body"),(78,78,"Pheromone Discharge"),(79,80,"Photosynthesis"),(81,81,"Reduction"),
   (82,84,"Share Strength"),(85,86,"Spider Touch"),(87,87,"Suspend Animation")] + tail),
 "Psychoportation": table([(1,5,"Astral Projection"),(6,13,"Blink"),(14,18,"Dimension Blade*"),
   (19,26,"Dimension Walk"),(27,37,"Dimensional Door"),(38,40,"Dream Travel"),(41,44,"Duo-Dimension"),
   (45,49,"Ethereal Traveler"),(50,57,"Phase"),(58,59,"Phase Object*"),(60,63,"Pocket Dimension"),
   (64,69,"Shadow Walk"),(70,71,"Spatial Distortion"),(72,73,"Teleport Lock*"),(74,77,"Teleport Object*"),
   (78,81,"Time Shift*"),(82,82,"Time Duplicate*"),(83,87,"Time/Space Anchor")] + tail),
 "Telepathy": table([(1,7,"Acceptance"),(8,8,"Amnesia"),(9,9,"Attraction*"),(10,10,"Aversion*"),(11,11,"Awe*"),
   (12,16,"Conceal Thoughts"),(17,18,"Daydream*"),(19,24,"Empathy*"),(25,29,"ESP*"),
   (30,30,"False Sensory Input*"),(31,32,"Identity Penetration*"),(33,33,"Impossible Task"),
   (34,36,"Incarnation Awareness*"),(37,38,"Inflict Pain*"),(39,39,"Invincible Foes*"),
   (40,44,"Invisibility*"),(45,49,"Life Detection"),(50,54,"Mind Bar"),(55,59,"Mind Blank"),
   (60,60,"Phobia Amplification*"),(61,61,"Post-Hypnotic Suggestion*"),(62,64,"Psychic Messenger"),
   (65,65,"Psychic Impersonation*"),(66,66,"Repugnance*"),(67,70,"Send Thoughts*"),
   (71,71,"Sensory Suppression*"),(72,75,"Sight Link*"),(76,78,"Sound Link*"),(79,83,"Suppress Fear"),
   (84,84,"Synaptic Static*"),(85,85,"Taste Link*"),(86,86,"Telempathic Projection*"),(87,87,"Truthear*")] + tail),
}
T1 = table([(1,16,"Clairsentience"),(17,35,"Psychokinesis"),(36,61,"Psychometabolism"),
            (62,70,"Psychoportation"),(71,94,"Telepathy"),(95,100,"SCI")])
SCI = table([(1,2,"Aura Sight"),(3,6,"Clairaudience"),(7,10,"Clairvoyance"),(11,14,"Detection"),
  (15,15,"Object Reading"),(16,17,"Precognition"),(18,19,"Sensitivity to Psychic Impressions"),
  (20,20,"CHOOSE-SCI:Clairsentience"),
  (21,22,"Detonate*"),(23,24,"Disintegrate*"),(25,26,"Kinetic Control"),(27,27,"Molecular Rearrangement*"),
  (28,29,"Project Force*"),(30,34,"Telekinesis"),(35,35,"Telekinetic Flight*"),(36,36,"Telekinetic Barrier*"),
  (37,37,"CHOOSE-SCI:Psychokinesis"),
  (38,42,"Animal Affinity"),(43,44,"Complete Healing"),(45,45,"Death Field"),(46,46,"Energy Containment"),
  (47,47,"Life Draining"),(48,49,"Metamorphosis"),(50,50,"Nerve Manipulation*"),(51,51,"Poison Simulation*"),
  (52,52,"Regenerate*"),(53,55,"Shadow-form"),(56,56,"CHOOSE-SCI:Psychometabolism"),
  (57,58,"Banishment*"),(59,62,"Probability Travel"),(63,63,"Summon Planar Creature*"),(64,69,"Teleport"),
  (70,71,"Teleport Other*"),(72,72,"Time Travel*"),(73,73,"Wormhole*"),(74,74,"CHOOSE-SCI:Psychoportation"),
  (75,77,"Domination*"),(78,84,"Ejection"),(85,85,"Fate Link*"),(86,86,"Hallucination*"),
  (87,87,"Mass Domination*"),(88,92,"Mindlink*"),(93,93,"Mindwipe*"),(94,94,"Probe*"),
  (95,95,"Superior Invisibility*"),(96,96,"Switch Personality*"),
  (97,97,"CHOOSE-SCI:ANY"),   # DRAFT: read in player's favour as any science
  (98,99,"AGAIN1"),(100,100,"TWICE")])
SCI_RANGE = {"Clairsentience":(1,20),"Psychokinesis":(21,37),"Psychometabolism":(38,56),
             "Psychoportation":(57,74),"Telepathy":(75,97)}

CAP = 3  # DS-WW p.94: "A character may only roll three talents"

def wild_talent():
    log, powers = [], []          # powers: (kind, name)  kind in DEV/SCI
    queue = [("T1", None, False)]  # (where, discipline, ignore_high)
    while queue and len(powers) < CAP:
        where, disc, ign = queue.pop(0)
        if where == "T1":
            r = pct(); disc = T1[r]; log.append(f"T-I {r:02d}->{disc}")
            queue.insert(0, ("SCI", None, False) if disc == "SCI" else ("DEV", disc, False))
        elif where == "DEV":
            r = pct()
            while ign and r >= 88:
                log.append(f"{disc[:5]} {r%100:02d} ignored"); r = pct()
            res = DISC[disc][r]; log.append(f"{disc[:5]} {r%100:02d}->{res}")
            if res == CH: powers.append(("DEV", f"choose: any {disc} devotion"))
            elif res == TW: queue[0:0] = [("DEV", disc, True), ("DEV", disc, True)]
            elif res == A2: queue[0:0] = [("DEV", disc, True), ("T1", None, False)]
            elif res == A3: queue[0:0] = [("DEV", disc, True), ("SCIUNTIL", disc, False)]
            else: powers.append(("DEV", res))
        elif where == "SCIUNTIL":
            lo, hi = SCI_RANGE[disc]; n = 0
            while True:
                r = pct(); n += 1
                if lo <= r <= hi: break
            res = SCI[r]; log.append(f"T-VII x{n} {r%100:02d}->{res}")
            powers.append(("SCI", res))
        elif where == "SCI":
            r = pct()
            while ign and r >= 98:
                log.append(f"T-VII {r%100:02d} ignored"); r = pct()
            res = SCI[r]; log.append(f"T-VII {r%100:02d}->{res}")
            if res == "AGAIN1": queue[0:0] = [("SCI", None, True), ("T1", None, False)]
            elif res == "TWICE": queue[0:0] = [("SCI", None, True), ("SCI", None, True)]
            else: powers.append(("SCI", res))
    return powers[:CAP], log


# ---- costs and prerequisites from the powers reference ----
# Spellings that differ between the wild talent tables and the reference.
ALIAS = {"adrenalincontrol": "adrenalinecontrol", "magnetism": "magnetize"}
def norm(s):
    k = re.sub(r"[^a-z]", "", re.sub(r"\[.*?\]", "", s.lower()))
    return ALIAS.get(k, k)
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "reference", "psionic-powers.md")
POW = {}   # norm name -> (display, discipline, kind, initial, maint, [prereq norms])
disc_now, kind_now = None, None
for line in open(REF, encoding="utf-8"):
    if line.startswith("## Dark Sun changes"): break
    m = re.match(r"^## (\w+)", line)
    if m: disc_now = m.group(1); continue
    m = re.match(r"^### .*(Sciences|Devotions)", line)
    if m: kind_now = "SCI" if m.group(1) == "Sciences" else "DEV"; continue
    m = re.match(r"^\| \*\*(.+?)\*\*[^|]*\| ([^|]*) \| [^|]* \| ([^|]*) \|", line)
    if not m or disc_now is None: continue
    name, pre, cost = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    # initial / maintenance are split by " / " (Contact's initial is itself "3/8/13/18")
    ini_s, _, mnt_s = cost.partition(" / ")
    ini = int(re.search(r"\d+", ini_s).group()) if re.search(r"\d+", ini_s) else 0
    mnt = int(re.search(r"\d+", mnt_s).group()) if re.search(r"\d+", mnt_s) else 0
    pres = [] if pre.lower() in ("none", "", "-") else [norm(x) for x in re.split(r",| and ", pre) if norm(x) and "level" not in x.lower()]
    POW[norm(name)] = (name, disc_now, kind_now, ini, mnt, pres)

MISSING = Counter()
def closure(names):
    seen, stack = set(), [norm(n) for n in names]
    while stack:
        k = stack.pop()
        if k in seen: continue
        seen.add(k)
        if k in POW: stack.extend(POW[k][5])
        else: MISSING[k] += 1
    return seen
def psp(names):
    return sum(POW[k][3] + 4 * POW[k][4] for k in closure(names) if k in POW)

def options(kind, disc):
    return [v[0] for k, v in POW.items() if v[2] == kind and (disc == "ANY" or v[1] == disc)]

TP, TD, AA, META = "Telempathic Projection", "Time Duplicate", "Animal Affinity", "Metamorphosis"

def evaluate(p):
    named, choices = [], []
    for kind, n in p:
        n = n.rstrip("*")
        if n.startswith("choose: any "):
            choices.append(("DEV", n[len("choose: any "):-len(" devotion")]))
        elif n.startswith("CHOOSE-SCI:"):
            choices.append(("SCI", n.split(":", 1)[1]))
        else:
            named.append(n)
    hit = {"TP": TP in named, "TD": TD in named, "AA": AA in named or META in named}
    picks = list(named)
    for kind, disc in choices:
        if kind == "DEV" and disc == "Telepathy" and not hit["TP"]:
            hit["TP"] = True; picks.append(TP); continue
        if kind == "DEV" and disc == "Psychoportation" and not hit["TD"]:
            hit["TD"] = True; picks.append(TD); continue
        if kind == "SCI" and disc in ("Psychometabolism", "ANY") and not hit["AA"]:
            hit["AA"] = True; picks.append(AA); continue
        opts = options(kind, disc) or [""]
        picks.append(max(opts, key=lambda o: psp(picks + [o]) if o else -1))
    return sum(hit.values()), psp(picks), len(p), picks, hit

best, best_key = None, None
spread = Counter()
for i in range(N):
    p, log = wild_talent()
    t, pts, n, picks, hit = evaluate(p)
    spread[t] += 1
    key = (t, pts, n)
    if best_key is None or key > best_key:
        best, best_key, best_i = (p, log, picks, hit), key, i

p, log, picks, hit = best
print(f"seed {seed}, {N:,} wild talents")
print("Targets hit (of 3):", best_key[0], hit)
print("As rolled:", p)
print("Powers taken (choices spent):", picks)
print("With prerequisites:", sorted(POW[k][0] for k in closure(picks) if k in POW))
print("Wild talent PSPs:", best_key[1], "| powers:", best_key[2], "| set #", f"{best_i + 1:,}")
print("  rolls:", " | ".join(log))
print("Spread (targets hit: count):", dict(sorted(spread.items())))
if MISSING: print("NOT IN THE REFERENCE (cost 0):", dict(MISSING.most_common(15)))
