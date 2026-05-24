"""Regression test for the Score Ladder feature.

Replicates EXACTLY the JS pipeline:
  1. _allocateAttitudeGains(needed)  — greedy gain allocator
  2. constructLadderPreset(targetScore)  — packages into full snapshot
  3. updateNetwork() score block  — sums baseTemperament + attitudeMix + threat + posture + trespass
  4. Clamp to [-100, +250]
and verifies the resulting score == the target for every ladder preset.

Run after any change to the channel polarities, the allocator, or the score formula.
"""
import math

POLARITIES = [
    ("happiness",  2.0),
    ("empathy",    1.5),
    ("pride",      1.0),
    ("apathy",    -0.5),
    ("sadness",   -1.5),
    ("ego",       -1.5),
    ("angst",     -1.5),
    ("deceit",    -2.0),
    ("fear",      -2.0),
    ("anger",     -2.5),
]
POL_MAP = dict(POLARITIES)

def js_trunc(x):
    """Replicates Math.trunc — truncates toward zero."""
    return int(x) if x >= 0 else -int(-x)

def allocate_attitude_gains(target_attitude):
    """Mirrors _allocateAttitudeGains() in the HTML."""
    channels = {cid: {"gain": 0, "active": False} for cid, _ in POLARITIES}
    # Priority: positives first by desc |polarity|, then negatives by desc |polarity|.
    order = list(POLARITIES)
    order.sort(key=lambda x: (0 if x[1] > 0 else 1, -abs(x[1])))
    remaining = target_attitude
    for cid, pol in order:
        if abs(remaining) < 1e-9:
            break
        max_contrib = abs(pol) * 10
        if remaining > 0:
            contrib_want = min(remaining, max_contrib)
        else:
            contrib_want = max(remaining, -max_contrib)
        gain = js_trunc(contrib_want / pol)
        if gain == 0:
            continue
        channels[cid]["gain"] = gain
        channels[cid]["active"] = True
        remaining -= gain * pol
    return channels

def construct_ladder_preset(target_score):
    needed = target_score - 50 - 20  # base (+50 from Y=10) + Friendly posture (+20)
    return {
        "matrix": {"x": 0, "y": 10},
        "channels": allocate_attitude_gains(needed),
        "situational": {"threat": 0, "actionMod": 20, "isTrespassing": False, "isEquilibriumActive": False},
    }

def update_network_score(preset):
    """Mirrors the score expression in updateNetwork()."""
    base = preset["matrix"]["y"] * 5
    attitude = 0.0
    for cid, c in preset["channels"].items():
        if c["active"]:
            attitude += c["gain"] * POL_MAP[cid]
    s = preset["situational"]
    threat_penalty   = s["threat"] * -0.5
    trespass_penalty = -40 if s["isTrespassing"] else 0
    raw = base + attitude + threat_penalty + s["actionMod"] + trespass_penalty
    return max(-100, min(250, round(raw)))

# Run the test
failures = []
for tgt in range(101, 226):
    preset = construct_ladder_preset(tgt)
    achieved = update_network_score(preset)
    if achieved != tgt:
        nonzero = {cid: c["gain"] for cid, c in preset["channels"].items() if c["active"]}
        failures.append((tgt, achieved, nonzero))

total = 225 - 101 + 1
print(f"=== Score Ladder regression test ===")
print(f"Targets tested:  +{101} .. +{225}  ({total} presets)")
print(f"Exact matches:   {total - len(failures)}")
print(f"Misses:          {len(failures)}")

if failures:
    print("\nFailures:")
    for tgt, ach, gains in failures[:10]:
        print(f"  target=+{tgt}  achieved={ach:+}  gains={gains}")
    raise SystemExit(1)

# Sanity: report the highest gain count and most "interesting" presets
gain_counts = []
for tgt in range(101, 226):
    preset = construct_ladder_preset(tgt)
    n_armed = sum(1 for c in preset["channels"].values() if c["active"])
    gain_counts.append((tgt, n_armed))

print(f"\nArmed-channel count:")
print(f"  min: {min(c for _, c in gain_counts)}  max: {max(c for _, c in gain_counts)}")
print(f"  +101 arms {gain_counts[0][1]} channels, +225 arms {gain_counts[-1][1]} channels.")
print(f"\nAll 125 ladder presets verified to produce their target score exactly. [PASS]")
