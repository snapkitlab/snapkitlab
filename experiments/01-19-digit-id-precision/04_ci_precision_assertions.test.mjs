// Standalone runnable CI precision assertions (zero external dependencies).
// Run with: node --test experiments/01-19-digit-id-precision/04_ci_precision_assertions.test.mjs

import test from 'node:test';
import assert from 'node:assert/strict';
import { parseWithLexer, parseWithReviverSource } from './02_js_parsers_benchmark.mjs';

const parsers = [
  ['Single-pass Lexer + JSON.parse', parseWithLexer],
  ['JSON.parse reviver (context.source)', parseWithReviverSource],
];

for (const [name, parse] of parsers) {
  test(`[${name}] preserves adjacent 19-digit IDs, arrays, negatives, and >15-sig-digit decimals`, () => {
    const raw = `{
      "order_a": 1869745231982731264,
      "order_b": 1869745231982731265,
      "ids": [1869745231982731264, 1869745231982731265],
      "negative": -1869745231982731265,
      "edge_2_53": 9007199254740992,
      "high_prec": 123456789012345.68,
      "near_one": 1.0000000000000001,
      "tiny_safe": -0.0000000000000001,
      "note": "customer ref: 1869745231982731265",
      "qty": 42,
      "price": 19.95
    }`;
    const out = parse(raw);
    assert.equal(out.order_a, '1869745231982731264');
    assert.equal(out.order_b, '1869745231982731265');
    assert.deepEqual(out.ids, ['1869745231982731264', '1869745231982731265']);
    assert.equal(out.negative, '-1869745231982731265');
    assert.equal(out.edge_2_53, '9007199254740992');
    assert.equal(out.high_prec, '123456789012345.68');
    assert.equal(out.near_one, '1.0000000000000001');
    assert.equal(typeof out.tiny_safe, 'number');
    assert.equal(out.note, 'customer ref: 1869745231982731265');
    assert.equal(out.qty, 42);
    assert.equal(out.price, 19.95);
  });

  test(`[${name}] catches 100%-corrupted offset-by-1 2^22 IDs (where uniqueness checks pass!)`, () => {
    const base = 1869745231982731264n;
    const step = 1n << 22n;
    const expected = Array.from({ length: 1000 }, (_, i) => (base + BigInt(i) * step + 1n).toString());
    const raw = '[' + expected.join(',') + ']';

    // Prove native JSON.parse passes uniqueness check while failing 100% of exact checks
    const nativeParsed = JSON.parse(raw);
    assert.equal(new Set(nativeParsed).size, 1000, 'Native parse still has 1,000 unique values');
    const nativeExact = nativeParsed.filter((v, i) => BigInt(v).toString() === expected[i]).length;
    assert.equal(nativeExact, 0, 'Native parse has 0/1,000 exact matches');

    // Prove safe parser preserves 100% exact string values
    const safeParsed = parse(raw);
    assert.deepEqual(safeParsed, expected);
  });
}
