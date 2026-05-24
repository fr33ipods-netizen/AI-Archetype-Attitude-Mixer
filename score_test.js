// Replicates the score math from updateNetwork() in the HTML file,
// then sweeps every input to find the actual achievable score range.

const polarities = {
  happiness:  2,
  empathy:    1.5,
  pride:      1,
  apathy:    -0.5,
  sadness:   -1.5,
  ego:       -1.5,
  angst:     -1.5,
  deceit:    -2,
  fear:      -2,
  anger:     -2.5,
};

// Replicates updateNetwork() score block exactly.
function score({matrixY, channels, threat, actionMod, isTrespassing, isEquilibriumActive}) {
  const baseTemperament = matrixY * 5;

  let rawAttitudeMixScore = 0;
  for (const [id, {gain, active}] of Object.entries(channels)) {
    if (active) rawAttitudeMixScore += gain * polarities[id];
  }
  const attitudeMixScore = isEquilibriumActive ? rawAttitudeMixScore * 0.2 : rawAttitudeMixScore;

  const threatPenalty   = threat * -0.5;
  const trespassPenalty = isTrespassing ? -40 : 0;

  const raw = baseTemperament + attitudeMixScore + threatPenalty + actionMod + trespassPenalty;
  return {
    raw,
    clamped: Math.max(-100, Math.min(1000, raw)),
    components: {baseTemperament, attitudeMixScore, threatPenalty, actionMod, trespassPenalty},
  };
}

// --- Build the configurations that should hit the extremes ---

// MAX positive: matrixY=+10, Friendly posture, no threat, no trespass.
// For attitudeMixScore: arm every channel and choose gain sign to push contribution positive.
// (gain × polarity is maximized when sign(gain) == sign(polarity), giving +10 × |polarity|.)
const maxPosChannels = {};
for (const id of Object.keys(polarities)) {
  maxPosChannels[id] = { gain: polarities[id] >= 0 ? 10 : -10, active: true };
}
const maxPos = score({
  matrixY: 10, channels: maxPosChannels, threat: 0,
  actionMod: 20, isTrespassing: false, isEquilibriumActive: false,
});

// MAX negative: matrixY=-10, Hostile posture, max threat, trespassing.
// Flip the sign trick to drive every channel contribution negative.
const maxNegChannels = {};
for (const id of Object.keys(polarities)) {
  maxNegChannels[id] = { gain: polarities[id] >= 0 ? -10 : 10, active: true };
}
const maxNeg = score({
  matrixY: -10, channels: maxNegChannels, threat: 100,
  actionMod: -60, isTrespassing: true, isEquilibriumActive: false,
});

// "Naive max" — what most users would try: max all positive channels only, leave negative ones muted.
const naiveChannels = {};
for (const id of Object.keys(polarities)) {
  naiveChannels[id] = { gain: 10, active: polarities[id] > 0 };
}
const naivePos = score({
  matrixY: 10, channels: naiveChannels, threat: 0,
  actionMod: 20, isTrespassing: false, isEquilibriumActive: false,
});

// Default / startup state.
const defaultChannels = {};
for (const id of Object.keys(polarities)) defaultChannels[id] = { gain: 0, active: false };
const startup = score({
  matrixY: 0, channels: defaultChannels, threat: 0,
  actionMod: 0, isTrespassing: false, isEquilibriumActive: false,
});

function show(label, r, target) {
  const hit = r.clamped === target ? '  ✅ HIT' : '  ❌ MISS';
  console.log(`\n${label}${target !== undefined ? ` (target ${target})` + hit : ''}`);
  console.log(`  components: base=${r.components.baseTemperament}  attitude=${r.components.attitudeMixScore}  threat=${r.components.threatPenalty}  posture=${r.components.actionMod}  trespass=${r.components.trespassPenalty}`);
  console.log(`  raw sum:   ${r.raw}`);
  console.log(`  clamped:   ${r.clamped}`);
}

console.log('=== Score-system reachability test ===');
console.log('Clamp range in code: [-100, +1000].  Starting value: 0.');
show('Startup (all defaults)',                 startup,   0);
show('Naive optimist (only positive armed)',   naivePos);
show('MAX POSITIVE (every dial set to push up)', maxPos,  1000);
show('MAX NEGATIVE (every dial set to push down)', maxNeg, -100);

console.log('\n--- Verdict ---');
console.log(`Floor reachable?   ${maxNeg.clamped === -100 ? 'YES' : 'NO'}  (raw sum was ${maxNeg.raw}, clamped to ${maxNeg.clamped})`);
console.log(`Ceiling reachable? ${maxPos.clamped === 1000 ? 'YES' : 'NO'}  (raw sum was ${maxPos.raw}, clamped to ${maxPos.clamped})`);
console.log(`Headroom to ceiling from theoretical max: ${1000 - maxPos.raw}`);
