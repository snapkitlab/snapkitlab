// Reproducible Experiment 02:
// 1. 8-case adversarial correctness suite (including 1.0000000000000001 & -0.0000000000000001)
// 2. 100,000-row (11.61 MB) real benchmark of 4 JavaScript parsing approaches
// 3. Generates SheetJS .xlsx numeric vs string fixtures for XML inspection

import { createRequire } from 'node:module';
import { performance } from 'node:perf_hooks';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);

// Fixed JSON.parse reviver with context.source:
// Check context.source.length BEFORE Number.isSafeInteger(value) so high-precision decimals
// that already rounded to a safe integer (like 1.0000000000000001 -> 1) are NOT skipped!
export function parseWithReviverSource(rawJson) {
  return JSON.parse(rawJson, (_key, value, context) => {
    if (typeof value !== 'number') return value;
    const src = context?.source;
    if (typeof src !== 'string' || src.length < 16) return value;
    // Out-of-scope: scientific notation literals (e.g. 1.869e18) left untouched by design
    if (src.indexOf('e') !== -1 || src.indexOf('E') !== -1) return value;

    const dotIdx = src.indexOf('.');
    if (dotIdx === -1) {
      if (!Number.isSafeInteger(value)) return src;
      return value;
    }
    const sigDigits = src.replace(/^-/, '').replace('.', '').replace(/^0+|0+$/g, '').length;
    return sigDigits > 15 ? src : value;
  });
}

// Single-pass string-aware lexer + native JSON.parse:
// Preserves >2^53-1 plain decimal integers and >15-sig-digit plain decimals as strings.
export function quoteUnsafeNumbers(rawJson) {
  let out = '';
  let lastFlush = 0;
  let inString = false;
  let escaped = false;
  const len = rawJson.length;

  for (let i = 0; i < len; i++) {
    const ch = rawJson.charCodeAt(i);
    if (inString) {
      if (escaped) escaped = false;
      else if (ch === 92) escaped = true; // '\'
      else if (ch === 34) inString = false; // '"'
      continue;
    }
    if (ch === 34) {
      inString = true;
      continue;
    }
    if (ch === 45 || (ch >= 48 && ch <= 57)) {
      const start = i;
      let j = ch === 45 ? i + 1 : i;
      const intStart = j;
      while (j < len && rawJson.charCodeAt(j) >= 48 && rawJson.charCodeAt(j) <= 57) j++;
      const intLen = j - intStart;

      let hasDot = false;
      let hasExp = false;
      if (j < len && rawJson.charCodeAt(j) === 46) {
        hasDot = true;
        j++;
        while (j < len && rawJson.charCodeAt(j) >= 48 && rawJson.charCodeAt(j) <= 57) j++;
      }
      if (j < len && (rawJson.charCodeAt(j) === 101 || rawJson.charCodeAt(j) === 69)) {
        hasExp = true;
        j++;
        if (j < len && (rawJson.charCodeAt(j) === 43 || rawJson.charCodeAt(j) === 45)) j++;
        while (j < len && rawJson.charCodeAt(j) >= 48 && rawJson.charCodeAt(j) <= 57) j++;
      }

      let unsafe = false;
      if (!hasExp && !hasDot && intLen >= 16) {
        const bi = BigInt(rawJson.slice(start, j));
        if (bi > 9007199254740991n || bi < -9007199254740991n) unsafe = true;
      } else if (!hasExp && hasDot && j - start >= 17) {
        const sigDigits = rawJson.slice(start, j).replace(/^-/, '').replace('.', '').replace(/^0+|0+$/g, '').length;
        if (sigDigits > 15) unsafe = true;
      }

      if (unsafe) {
        out += rawJson.slice(lastFlush, start) + '"' + rawJson.slice(start, j) + '"';
        lastFlush = j;
      }
      i = j - 1;
    }
  }
  return lastFlush === 0 ? rawJson : out + rawJson.slice(lastFlush);
}

export function parseWithLexer(rawJson) {
  return JSON.parse(quoteUnsafeNumbers(rawJson));
}

function parseWithNaiveRegex(rawJson) {
  return JSON.parse(rawJson.replace(/:\s*(-?\d{16,})/g, ':"$1"'));
}

// Execute when run directly
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  console.log('=== ENVIRONMENT ===');
  console.log(`Node: ${process.version} | V8: ${process.versions.v8} | Platform: ${process.platform} ${process.arch}`);

  console.log('\n=== 1. 8-CASE ADVERSARIAL CORRECTNESS SUITE ===');
  const adversarial = `{
    "order_id": 1869745231982731265,
    "ids": [1869745231982731264, 1869745231982731265],
    "note": "customer ref: 1869745231982731265",
    "delta": -1869745231982731265,
    "high_prec_amount": 123456789012345.68,
    "near_one": 1.0000000000000001,
    "tiny_safe": -0.0000000000000001,
    "edge_2_53": 9007199254740992,
    "qty": 42,
    "price": 19.95
  }`;

  for (const [name, fn] of [
    ['Native JSON.parse', (s) => JSON.parse(s)],
    ['Naive Regex', parseWithNaiveRegex],
    ['JSON.parse reviver (context.source)', parseWithReviverSource],
    ['Single-pass Lexer + JSON.parse', parseWithLexer],
  ]) {
    try {
      const r = fn(adversarial);
      console.log(`${name}:`, {
        order_id: r.order_id === '1869745231982731265',
        array_ids: r.ids[0] === '1869745231982731264' && r.ids[1] === '1869745231982731265',
        string_untouched: r.note === 'customer ref: 1869745231982731265',
        negative: r.delta === '-1869745231982731265',
        high_prec_dec: r.high_prec_amount === '123456789012345.68',
        near_one_1_0000000000000001: r.near_one === '1.0000000000000001',
        tiny_safe_kept_number: typeof r.tiny_safe === 'number',
        edge_2_53: r.edge_2_53 === '9007199254740992',
        safe_qty_price: typeof r.qty === 'number' && typeof r.price === 'number',
      });
    } catch (e) {
      console.log(`${name}: THREW ${e.name}: ${e.message}`);
    }
  }

  console.log('\n=== 2. 100,000-ROW REAL BENCHMARK (2 warmup + 7 timed runs) ===');
  const N = 100_000;
  const baseId = 1869745231982731264n;
  const parts = new Array(N);
  for (let i = 0; i < N; i++) {
    const oid = (baseId + BigInt(i)).toString();
    const sku = (1869745231989000000n + BigInt(i)).toString();
    parts[i] = `{"order_id":${oid},"sku_ids":[${sku}],"qty":${(i % 9) + 1},"amount":${((i % 500) + 0.99).toFixed(2)},"note":"ref ${oid}"}`;
  }
  const bigJson = '[' + parts.join(',') + ']';
  const sizeMb = (Buffer.byteLength(bigJson, 'utf8') / (1024 * 1024)).toFixed(2);
  console.log(`Dataset: ${N.toLocaleString()} rows, ${sizeMb} MB UTF-8 JSON`);

  const benchSummary = [];
  for (const [name, fn] of [
    ['Native JSON.parse', (s) => JSON.parse(s)],
    ['Naive Regex (no colon note)', parseWithNaiveRegex],
    ['JSON.parse reviver (context.source)', parseWithReviverSource],
    ['Single-pass Lexer + JSON.parse', parseWithLexer],
  ]) {
    let sample = fn(bigJson);
    sample = fn(bigJson);
    const uniqueOrders = new Set(sample.map((r) => String(r.order_id))).size;
    const uniqueSkus = new Set(sample.map((r) => String(r.sku_ids[0]))).size;
    sample = null;

    const times = [];
    for (let run = 0; run < 7; run++) {
      const t0 = performance.now();
      const res = fn(bigJson);
      const t1 = performance.now();
      times.push(Number((t1 - t0).toFixed(1)));
      if (res.length !== N) throw new Error('Length mismatch');
    }
    const sorted = [...times].sort((a, b) => a - b);
    const median = sorted[3];
    benchSummary.push({ name, median, min: sorted[0], max: sorted[6], runs: times, uniqueOrders, uniqueSkus });
    console.log(
      `${name.padEnd(36)} | median: ${median.toFixed(1).padStart(6)} ms (min ${sorted[0].toFixed(1)}, max ${sorted[6].toFixed(1)}) | runs: [${times.join(', ')}] | unique order_id: ${uniqueOrders.toLocaleString()}/${N.toLocaleString()} | array sku_id: ${uniqueSkus.toLocaleString()}/${N.toLocaleString()}`
    );
  }

  // Generate SheetJS .xlsx fixtures if xlsx is installed in parent workspace
  try {
    const XLSX = require('xlsx');
    const fixtureDir = path.join(__dirname, 'fixtures');
    fs.mkdirSync(fixtureDir, { recursive: true });

    const wbNum = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(
      wbNum,
      XLSX.utils.json_to_sheet([
        { order_id: Number('1869745231982731264'), amount: 129.99 },
        { order_id: Number('1869745231982731265'), amount: 249.50 },
      ]),
      'Orders'
    );
    XLSX.writeFile(wbNum, path.join(fixtureDir, 'orders_numeric.xlsx'));

    const wbStr = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(
      wbStr,
      XLSX.utils.json_to_sheet([
        { order_id: '1869745231982731264', amount: 129.99 },
        { order_id: '1869745231982731265', amount: 249.50 },
      ]),
      'Orders'
    );
    XLSX.writeFile(wbStr, path.join(fixtureDir, 'orders_string.xlsx'));

    fs.writeFileSync(
      path.join(fixtureDir, 'orders_raw.csv'),
      '\uFEFForder_id,amount\r\n1869745231982731264,129.99\r\n1869745231982731265,249.50\r\n',
      'utf8'
    );
    console.log(`\nGenerated SheetJS (${XLSX.version}) fixtures in fixtures/`);
  } catch {
    console.log('\nSkipped SheetJS fixture generation (xlsx not installed).');
  }
}
