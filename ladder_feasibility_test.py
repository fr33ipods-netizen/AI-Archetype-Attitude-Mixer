"""Validate that every integer score from +101 to +225 is reachable via the
attitude-channel construction, given matrix Y=+10 and Friendly posture (+20)."""

# Same priority order we'll use in JS — positive polarities by descending magnitude first,
# then sign-flipped negative polarities by descending magnitude.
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

# Priority order for greedy allocation: positives biggest-first, then negatives biggest-first.
def allocation_order():
    pos = [(id_, pol) for id_, pol in POLARITIES if pol > 0]
    neg = [(id_, pol) for id_, pol in POLARITIES if pol < 0]
    pos.sort(key=lambda x: -abs(x[1]))
    neg.sort(key=lambda x: -abs(x[1]))
    return pos + neg

def construct(target_attitude):
    """Returns dict of channel_id -> gain (integer in [-10, 10])."""
    gains = {ch_id: 0 for ch_id, _ in POLARITIES}
    remaining = target_attitude
    for id_, pol in allocation_order():
        if abs(remaining) < 1e-9:
            break
        max_contrib = abs(pol) * 10           # max positive contribution we can extract from this channel
        contrib_want = min(remaining, max_contrib) if remaining > 0 else max(remaining, -max_contrib)
        # Compute integer gain that doesn't overshoot.
        # For positive polarity wanting positive contribution: gain = trunc(contrib_want / pol), positive.
        # For negative polarity wanting positive contribution: gain = trunc(contrib_want / pol), negative.
        raw_gain = contrib_want / pol
        gain = int(raw_gain)                  # int() truncates toward zero (same as Math.trunc in JS)
        contrib = gain * pol
        gains[id_] = gain
        remaining -= contrib
    return gains, remaining

def attitude_sum(gains):
    s = 0
    for id_, pol in POLARITIES:
        s += gains[id_] * pol
    return s

def construct_preset(target_score):
    """Returns (gains_dict, achieved_score, residual_error)."""
    # baseTemperament = Y*5 = 50 (Y=10), actionMod = +20 (Friendly), no threat/trespass.
    needed_attitude = target_score - 50 - 20
    gains, remaining = construct(needed_attitude)
    achieved_attitude = attitude_sum(gains)
    achieved_score = 50 + 20 + achieved_attitude
    return gains, achieved_score, remaining

# --- Test ---
miss = []
for tgt in range(101, 226):
    gains, achieved, residual = construct_preset(tgt)
    rounded = round(achieved)
    if rounded != tgt:
        miss.append((tgt, achieved, residual, gains))

print(f"Tested {225 - 101 + 1} targets in [+101, +225].")
print(f"  Hits:   {225 - 101 + 1 - len(miss)}")
print(f"  Misses: {len(miss)}")
if miss:
    print("\nFailed targets:")
    for tgt, ach, res, g in miss[:10]:
        nonzero = {k: v for k, v in g.items() if v != 0}
        print(f"  target={tgt:+}  achieved={ach:+g}  residual={res:+g}  gains={nonzero}")
    raise SystemExit(1)

# Sample a few for inspection
print("\nSample configurations:")
for tgt in [101, 125, 150, 175, 200, 225]:
    gains, achieved, _ = construct_preset(tgt)
    armed = {k: v for k, v in gains.items() if v != 0}
    armed_str = ", ".join(f"{k}={v:+d}" for k, v in armed.items())
    print(f"  +{tgt}: Y=10, Friendly, attitude={tgt - 70:+g}, armed={{{armed_str}}}")
