// Reproducible Experiment 01:
// 1. IEEE-754 double rounding vs console display (toString vs toFixed(0) / BigInt)
// 2. Exact consecutive collision windows at 19-digit scale
// 3. Four 100,000-ID distributions proving uniqueness checks cannot detect 64-bit ID corruption

const baseId = 1869745231982731264n; // 19-digit Snowflake-scale integer (aligned to 256)
const nextId = baseId + 1n;

console.log('=== ENVIRONMENT ===');
console.log(`Node: ${process.version} | V8: ${process.versions.v8} | Platform: ${process.platform} ${process.arch}`);

console.log('\n=== 1. DISPLAY STRING VS ACTUAL STORED INTEGER ===');
const n = Number(nextId.toString());
console.log('Original integer:          ', nextId.toString());
console.log('n.toString() (shortest):   ', n.toString());
console.log('n.toFixed(0) (exact int):  ', n.toFixed(0));
console.log('BigInt(n) (exact stored):  ', BigInt(n).toString() + 'n');
console.log('JSON.parse strict equal?:  ', JSON.parse(`{"id":${baseId}}`).id === JSON.parse(`{"id":${nextId}}`).id);

console.log('\n=== 2. EXACT CONSECUTIVE COLLISION WINDOWS ===');
for (const probe of [1869745231982731264n, 1234567890123456789n]) {
  const num = Number(probe.toString());
  let lo = probe;
  while (Number((lo - 1n).toString()) === num) lo--;
  let hi = probe;
  while (Number((hi + 1n).toString()) === num) hi++;
  console.log(
    `Around ${probe}: ${hi - lo + 1n} consecutive distinct IDs (${lo} .. ${hi}) -> display=${num}, stored=${BigInt(num)}n`
  );
}

console.log('\n=== 3. FOUR 100,000-ID DISTRIBUTION EXPERIMENTS ===');
const N = 100_000;
const STEP_2_22 = 1n << 22n; // 4,194,304 (Snowflake 1ms timestamp shift)

const distributions = [
  {
    name: '1. Sequential (+1)',
    gen: (i) => baseId + BigInt(i),
  },
  {
    name: '2. Bursts of 100 (1,000 bursts spaced by 2^22)',
    gen: (i) => baseId + BigInt(Math.floor(i / 100)) * STEP_2_22 + BigInt(i % 100),
  },
  {
    name: '3. Spaced by 2^22 (aligned to 256)',
    gen: (i) => baseId + BigInt(i) * STEP_2_22,
  },
  {
    name: '4. Spaced by 2^22 (offset +1)',
    gen: (i) => baseId + BigInt(i) * STEP_2_22 + 1n,
  },
];

for (const dist of distributions) {
  const originals = new Array(N);
  for (let i = 0; i < N; i++) {
    originals[i] = dist.gen(i);
  }
  const rawJson = '[' + originals.map((id) => id.toString()).join(',') + ']';
  const parsed = JSON.parse(rawJson);

  const uniqueParsed = new Set(parsed).size;
  let exactMatches = 0;
  for (let i = 0; i < N; i++) {
    if (BigInt(parsed[i]) === originals[i]) exactMatches++;
  }
  const duplicates = N - uniqueParsed;
  console.log(
    `${dist.name.padEnd(48)} | input: ${N.toLocaleString()} | unique: ${uniqueParsed.toLocaleString().padStart(7)} | duplicates: ${duplicates.toLocaleString().padStart(6)} | exact matches: ${exactMatches.toLocaleString().padStart(7)}`
  );
}
