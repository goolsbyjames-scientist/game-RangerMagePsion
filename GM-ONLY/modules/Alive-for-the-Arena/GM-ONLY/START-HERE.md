# GM start here — Alive for the Arena v1.0
**GM ONLY.** Do not reveal any contents or hidden mechanics unless the PCs discover them or a roll requires disclosure. Keep this scenario independent until the campaign actually accepts the hook.

## 1. Import
Read the active campaign hub and GM protocol (`Brutal/CLAUDE.md`), `rules/house-rules.md`, and (if enabled) `rules/house-rules-wastes.md`. Establish date/era, location, party, gear, races, actual movement, death rule, psionic system, optional rules, wild talents and monster saves. Default is pre-Kalak Tyr, Sun Ascending; if current Tyr is post-Kalak, use an authorized secular official with no granted spells, or relocate to another city with a plausible route to the Forest Ridge. Do not pretend a dead sorcerer-king still grants spells. Exact regional hex is not verified. Pick a compatible regional pin before the briefing, recalculate miles and time if moved, and do not retcon a played location. Fix actual NPC racial saves and quarry saves before they are needed; provisional monster row in living-world.md.

Copy `../state/initial-state.json` to a separate campaign GM-only state file; assign PC identifiers, contract terms and actual date. It is an initialization template, not the campaign's authoritative save schema. Keep campaign character sheets, clock, NPCs, and standing ledger authoritative; reconcile once at import and after each turn. Do not give NPCs convenient new wild talents in play. The 13-person baseline assumes human-equivalent water needs; recompute for unusual party sizes/races before the PCs agree to depart.

## 2. Briefing (read only what is appropriate)
The arena's provisioning yard smells of hot timber, old hides and the musk of the pack animals. A templar stands beside a heavy, slatted transport crate, her foreman inspecting its fittings. She looks up from a wax tablet. “My people know cages and spears. They do not know the country. I need someone who can find the beast and bring us to it. Alive, if you mean to help with the capture. Tell me your terms.”

Serevra can disclose the requested kirre and trader's recent report (E1); do not reveal its true location, mood or circuit. Offer the written contract, allow questions and scope negotiation, and accept refusal. Allow inspection of all issued equipment and supplies. If guidance-only, no forced participation in a capture. Give the rough route sketch when supplied. No automatic acceptance, random forced fight, betrayal or reward.

## 3. Running the expedition
| Need | Current reference |
|---|---|
| Routes, terrain, clocks, stores and transport | `geography-logistics.md`, `../maps/GM-route-map.md` |
| NPC roster, quarry, evidence, random encounters | `living-world.md` |
| Capture, object HP, legal powers, loading | `capture.md`, `../maps/GM-tactical-sites.md` |
| Contract, ownership, costs, XP and standing | `economy.md`, `../handouts/arena-contract.md` |
| Analytical risk estimates and worked outcomes | `balance-audit.md` (historical comparisons, not runtime values) |

At each watch: advance actual date/time and all relevant groups, update weather only at dawn, check exposure, travel MP, stocks, clue freshness and quarry clock. Reveal only what is perceived. Roll only meaningful checks; declare odds/modifiers when rolling. Do not fabricate clues to force a specific route. NPCs pursue their own credible aims and may decline reckless orders. Update HP/PSP, fatigue and alarm, and each actual component during a capture; normal initiative, reach and legal actions apply. The quarry's attacks and powers remain canonical. Never turn a watch into an unresolvable sequence of attacks; use rounds while active threats persist. Only advance time once; no double-booking food or encounter checks.

### Decision gates
- Before leaving T or R: verify crew, supplies, load, actual route and contract. Kank/cart stay at R.
- Before leaving B: confirm source yield and sufficient water/fodder for the next dry leg; do not depart with an expected deficit.
- Before capture: verify fit, enclosure, crew, retreat and loading. No arbitrary mandatory dice or immunity to clever lawful powers.
- Before loaded travel: intact closures, alarm <=1, actual available food/water, four-person transfer crew and safe rig, viable return route. Release/withdraw rather than knowingly kill a team by dehydration.
- At deadline or failure: record partial work, custody/escape, casualties, earned pay, expenses, XP already issued and standing; accept legitimate withdrawal and actual outcomes.

## 4. At-a-glance baseline
- Ten expedition NPCs + three PCs; two inix (2,000 lb each), one kank, 800-lb cart; no riders assumed. R leaves two personnel with kank/cart, C normally leaves three with pack animals.
- Crate 400 lb, interior 9 x 5 x 5 ft, exterior 9.5 x 6 x 6 ft, live rating 700 lb. Door AC8/45 structural HP; major wall/roof 60 HP; two independent external closures. Full capture procedure in capture.md.
- R forward stock 110 gal / 1,500 lb fodder / 198 lb rations / 108 lb quarry feed / 250 lb shared gear + crate. Baseline weight 3,336 lb. Humans and inix forward use 27 gal/day; loaded 30. B departure minimum two-day loaded 60 gal / 600 lb fodder; target 90/900 if feasible. No guaranteed spare source.
- Quarry 34 HP, 100 PSP, AC7, MV15, THAC0 13, 6+6 HD, 7 attacks. Never make direct combat mandatory. Exact save rule fixed at import.
- Expected return day12; deadline end day14; base 18 cp collective, meaningful capture +12, fit delivery +12; 6 advance included. Expenses max6 actual. No personal claim to office property. NPC-only capture does not earn PC bonuses or defeat XP. Settlement once, based on signed terms.

## 5. Persistence and safety of disclosure
State template and `../state/ledger-guide.md` provide a compact save/resume structure. At session end credit XP only for the PCs' own earned results and log observable standing changes immediately. Keep character sheet amounts unchanged until paid. Log receipts and scene IDs; resume from last committed actual state rather than this initialization. Use the campaign's normal map tools if available; tactical layouts are keyed coordinate descriptions, not prevalidated viewer scene JSON. Draw revealed terrain only. The player-facing status line follows active Brutal rules and never shows quarry hidden HP/PSP, unseen NPC movements, secret rolls or institutional stock not disclosed.

## 6. Reference and verification limits
`https://github.com/goolsbyjames-scientist/Brutal` is the source repository. DS-RULES pp.31–34 (templars), 49–53 (economics), 82–89 (wilderness and transport); DS-MC1 Kirre sheet; PHB pp.121,134; PHBR5 named power entries; DS-WW; DS-JOURNAL (Forest Ridge); DS-TYR p.4 (macro geography); rules/house-rules.md, house-rules-wastes.md, psionic-powers.md; maps/README-GM.md. Module-specific names, terrain, costs, object durability, encounter odds, animal logistics and commission are authored. No regional binary image was inspected and no live playtest has been run. The balance audit is analytical. Do not claim measured capture odds or canonical local map coordinates.
