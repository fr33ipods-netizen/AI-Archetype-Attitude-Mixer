"""Replicates the score math from updateNetwork() in the HTML file
and sweeps every input to find the actual achievable score range."""

POLARITIES = {
    "happiness":  2,
    "empathy":    1.5,
    "pride":      1,
    "apathy":    -0.5,
    "sadness":   -1.5,
    "ego":       -1.5,
    "angst":     -1.5,
    "deceit":    -2,
    "fear":      -2,
    "anger":     -2.5,
}

def score(matrix_y, channels, threat, action_mod, is_trespassing, is_equilibrium_active):
    """Exact replica of the score block in updateNetwork()."""
    base_temperament = matrix_y * 5

    raw_attitude_mix = 0
    for cid, (gain, active) in channels.items():
        if active:
            raw_attitude_mix += gain * POLARITIES[cid]

    attitude_mix = raw_attitude_mix * 0.2 if is_equilibrium_active else raw_attitude_mix
    threat_penalty   = threat * -0.5
    trespass_penalty = -40 if is_trespassing else 0

    raw = base_temperament + attitude_mix + threat_penalty + action_mod + trespass_penalty
    clamped = max(-100, min(250, raw))

    return {
        "raw": raw,
        "clamped": clamped,
        "components": {
            "base":     base_temperament,
            "attitude": attitude_mix,
            "threat":   threat_penalty,
            "posture":  action_mod,
            "trespass": trespass_penalty,
        },
    }

# Configurations

# Max positive: matrixY=+10, Friendly, no threat, no trespass.
# Push every channel positive by flipping gain sign to match polarity sign.
max_pos_channels = {cid: (10 if pol >= 0 else -10, True) for cid, pol in POLARITIES.items()}
max_pos = score(10, max_pos_channels, 0, 20, False, False)

# Max negative: matrixY=-10, Hostile, max threat, trespassing.
max_neg_channels = {cid: (-10 if pol >= 0 else 10, True) for cid, pol in POLARITIES.items()}
max_neg = score(-10, max_neg_channels, 100, -60, True, False)

# Naive optimist: only arm positive-polarity channels at +10.
naive_channels = {cid: (10, pol > 0) for cid, pol in POLARITIES.items()}
naive_pos = score(10, naive_channels, 0, 20, False, False)

# Startup defaults.
default_channels = {cid: (0, False) for cid in POLARITIES}
startup = score(0, default_channels, 0, 0, False, False)

def show(label, r, target=None):
    hit = ""
    if target is not None:
        hit = "  [HIT]" if r["clamped"] == target else "  [MISS]"
        label = f"{label} (target {target}){hit}"
    print(f"\n{label}")
    c = r["components"]
    print(f"  components: base={c['base']:+}  attitude={c['attitude']:+}  threat={c['threat']:+}  posture={c['posture']:+}  trespass={c['trespass']:+}")
    print(f"  raw sum:   {r['raw']:+}")
    print(f"  clamped:   {r['clamped']:+}")

CEILING = 250
print("=== Score-system reachability test ===")
print(f"Clamp range in code: [-100, +{CEILING}].  Starting value: 0.")
show("Startup (all defaults)",                       startup,   0)
show("Naive optimist (only positive channels armed)", naive_pos)
show("MAX POSITIVE (every dial pushed up)",          max_pos,  CEILING)
show("MAX NEGATIVE (every dial pushed down)",        max_neg, -100)

print("\n--- Verdict ---")
print(f"Floor reachable?   {'YES' if max_neg['clamped'] == -100 else 'NO'}  "
      f"(raw sum was {max_neg['raw']}, clamped to {max_neg['clamped']})")
print(f"Ceiling reachable? {'YES' if max_pos['clamped'] == CEILING else 'NO'}  "
      f"(raw sum was {max_pos['raw']}, clamped to {max_pos['clamped']})")
gap = CEILING - max_pos['raw']
pct = 100.0 * max_pos['raw'] / CEILING
print(f"Highest visible score is {max_pos['clamped']:+} ({pct:.1f}% of the way to the ceiling).")
print(f"Headroom from theoretical max raw to ceiling: {gap:+}")
