"""Design + validation script for the expanded pop-culture persona roster.

For each proposed character, compute the persona-baseline score
  score = Y*5 + sum(gain * polarity for armed channels)
and verify it matches narrative alignment (heroes positive, villains negative,
neutral characters near zero). Prints the full roster sorted by score.
"""

POLARITY = {
    'happiness':  2.0,
    'empathy':    1.5,
    'pride':      1.0,
    'apathy':    -0.5,
    'sadness':   -1.5,
    'ego':       -1.5,
    'angst':     -1.5,
    'deceit':    -2.0,
    'fear':      -2.0,
    'anger':     -2.5,
}

def score(y, eqs):
    s = y * 5
    for ch, (gain, active) in eqs.items():
        if active:
            s += gain * POLARITY[ch]
    return s

T = True

# Roster: name → (tier, X, Y, channels-as-{id: (gain, active)})
# X axis: -10=Order/Lawful, +10=Chaos
# Y axis: +10=Heroic, -10=Zealot/Sinister
PERSONAS = {
    # === Existing built-ins (kept for reference / comparison) ===
    'flatline':   ('reference', 0, 0,   {}),
    'superman':   ('hero',     -10, 10, {'happiness': (8,T), 'empathy': (10,T), 'pride': (9,T)}),
    'batman':     ('wildcard',   8,  7, {'empathy': (7,T), 'pride': (5,T), 'sadness': (6,T), 'ego': (4,T), 'angst': (8,T), 'fear': (9,T), 'anger': (6,T)}),
    'deadpool':   ('villain',   10, -5, {'happiness': (8,T), 'pride': (7,T), 'apathy': (5,T), 'ego': (10,T), 'deceit': (8,T), 'anger': (5,T)}),
    'paradox':    ('wildcard',  10, 10, {'happiness': (10,T), 'fear': (10,T), 'anger': (10,T)}),

    # === Heroes (Heroic + mostly Order; high positive scores) ===
    'mr_rogers':         ('hero',  -7, 10, {'happiness': (10,T), 'empathy': (10,T), 'pride': (4,T)}),
    'captain_america':   ('hero',  -9, 10, {'happiness': (7,T),  'empathy': (10,T), 'pride': (8,T)}),
    'mario':             ('hero',  -2,  9, {'happiness': (10,T), 'empathy': (7,T),  'pride': (6,T)}),
    'wonder_woman':      ('hero',  -7, 10, {'happiness': (5,T),  'empathy': (9,T),  'pride': (10,T), 'anger': (2,T)}),
    'luke_skywalker':    ('hero',  -3,  8, {'happiness': (5,T),  'empathy': (7,T),  'pride': (5,T),  'fear': (2,T)}),
    'hermione_granger':  ('hero',  -5,  7, {'happiness': (3,T),  'empathy': (7,T),  'pride': (10,T)}),
    'aragorn':           ('hero',  -6,  8, {'empathy': (8,T),    'pride': (10,T),   'sadness': (2,T)}),
    'spider_man':        ('hero',  -2,  7, {'happiness': (5,T),  'empathy': (10,T), 'pride': (3,T),  'angst': (3,T)}),
    'samwise':           ('hero',  -8,  9, {'happiness': (5,T),  'empathy': (10,T), 'pride': (3,T)}),

    # === Anti-Heroes (mixed positive, mid-range scores) ===
    'goku':              ('antihero',  3,  7, {'happiness': (9,T), 'pride': (8,T),  'anger': (3,T)}),
    'iron_man':          ('antihero',  6,  5, {'happiness': (4,T), 'empathy': (5,T), 'pride': (10,T), 'ego': (5,T)}),
    'han_solo':          ('antihero',  7,  4, {'happiness': (5,T), 'empathy': (5,T), 'pride': (5,T),  'ego': (4,T)}),
    'frodo':             ('antihero', -4,  5, {'empathy': (7,T),   'pride': (3,T),   'sadness': (4,T), 'fear': (2,T)}),
    'sherlock_holmes':   ('antihero', -3,  5, {'pride': (10,T),    'ego': (4,T),     'apathy': (3,T)}),
    'spock':             ('antihero', -7,  3, {'empathy': (3,T),   'pride': (5,T),   'apathy': (4,T)}),

    # === Wildcards / Tricksters / True Neutral (scores near zero or mildly negative) ===
    'tyrion_lannister':  ('wildcard',  6,  1, {'happiness': (3,T), 'empathy': (6,T), 'pride': (5,T),  'sadness': (4,T), 'deceit': (3,T)}),
    'jack_sparrow':      ('wildcard', 10,  1, {'happiness': (7,T), 'pride': (5,T),   'ego': (5,T),    'deceit': (5,T)}),
    'the_dude':          ('wildcard',  3,  0, {'happiness': (3,T), 'apathy': (8,T),  'pride': (1,T)}),
    'geralt':            ('wildcard',  2,  1, {'pride': (5,T),     'apathy': (5,T),  'sadness': (3,T)}),
    'wolverine':         ('wildcard',  5,  2, {'empathy': (4,T),   'pride': (6,T),   'anger': (6,T),  'sadness': (5,T)}),
    'rick_sanchez':      ('wildcard', 10, -3, {'pride': (10,T),    'ego': (8,T),     'apathy': (5,T), 'deceit': (4,T)}),
    'loki':              ('wildcard',  8, -3, {'happiness': (3,T), 'pride': (8,T),   'ego': (7,T),    'deceit': (9,T)}),

    # === Villains (very negative scores) ===
    'harley_quinn':      ('villain',  9, -5, {'happiness': (8,T), 'ego': (5,T), 'deceit': (5,T), 'anger': (6,T)}),
    'darth_vader':       ('villain', -6, -7, {'pride': (5,T),    'ego': (7,T),  'anger': (6,T),  'angst': (6,T), 'fear': (2,T)}),
    'thanos':            ('villain', -5, -9, {'pride': (10,T),   'ego': (5,T),  'deceit': (5,T), 'fear': (2,T),  'sadness': (3,T)}),
    'cersei_lannister':  ('villain', -4, -7, {'pride': (8,T),    'ego': (8,T),  'deceit': (7,T), 'anger': (5,T)}),
    'patrick_bateman':   ('villain', -2, -8, {'pride': (8,T),    'ego': (10,T), 'apathy': (5,T), 'deceit': (8,T)}),
    'the_joker':         ('villain', 10, -9, {'happiness': (8,T),'ego': (5,T),  'deceit': (8,T), 'anger': (10,T),'angst': (3,T)}),
    'voldemort':         ('villain', -3, -9, {'pride': (8,T),    'ego': (10,T), 'deceit': (10,T),'anger': (5,T), 'fear': (3,T)}),
    'carnage':           ('villain', 10, -10,{'ego': (10,T),     'anger': (10,T),'deceit': (8,T),'fear': (5,T)}),
}

# Compute + sort
results = []
for key, (tier, x, y, eqs) in PERSONAS.items():
    s = score(y, eqs)
    results.append((s, tier, key, x, y))
results.sort(key=lambda r: -r[0])

TIER_ORDER = {'hero': 0, 'antihero': 1, 'wildcard': 2, 'reference': 3, 'villain': 4}
COLOR = {'hero':'+', 'antihero':'~', 'wildcard':'?', 'reference':'0', 'villain':'-'}

print("=" * 78)
print(f"{'SCORE':>7} | {'TIER':<10} | {'KEY':<20} | X    Y   | NARRATIVE FIT")
print("-" * 78)
for s, tier, key, x, y in results:
    fit = (
        "Heroic alignment OK" if tier == 'hero' and s > 50 else
        "Anti-hero range OK"  if tier == 'antihero' and 0 < s <= 60 else
        "Wildcard / neutral OK" if tier == 'wildcard' and -40 <= s <= 30 else
        "Villain alignment OK" if tier == 'villain' and s < -30 else
        "Reference baseline" if tier == 'reference' else
        "[?] MISMATCH — check"
    )
    print(f"{s:+7g} | {tier:<10} | {key:<20} | {x:+3d}, {y:+3d} | {fit}")

print("-" * 78)
print(f"Total characters: {len(PERSONAS)}  (5 existing + {len(PERSONAS)-5} new)")
print(f"Heroes:    {sum(1 for r in results if r[1]=='hero')}")
print(f"Antihero:  {sum(1 for r in results if r[1]=='antihero')}")
print(f"Wildcard:  {sum(1 for r in results if r[1]=='wildcard')}")
print(f"Reference: {sum(1 for r in results if r[1]=='reference')}")
print(f"Villain:   {sum(1 for r in results if r[1]=='villain')}")

# Sanity: highest hero > 0, lowest villain < -50
top = results[0]
bot = results[-1]
print(f"\nHighest score:  {top[2]:<20} @ {top[0]:+g}")
print(f"Lowest score:   {bot[2]:<20} @ {bot[0]:+g}")

mismatches = [r for r in results if "MISMATCH" in (
    "Heroic alignment OK" if r[1] == 'hero' and r[0] > 50 else
    "Anti-hero range OK"  if r[1] == 'antihero' and 0 < r[0] <= 60 else
    "Wildcard / neutral OK" if r[1] == 'wildcard' and -40 <= r[0] <= 30 else
    "Villain alignment OK" if r[1] == 'villain' and r[0] < -30 else
    "Reference baseline" if r[1] == 'reference' else
    "[?] MISMATCH"
)]
if mismatches:
    print(f"\n[FAIL] {len(mismatches)} characters do not match their declared tier.")
else:
    print(f"\n[PASS] All characters' scores match their declared alignment tier.")
