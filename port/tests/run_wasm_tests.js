// Regression tests for the WebAssembly build: run every case in cases.json
// through build/wasm/rock-<variant>.wasm with web/rock-core.js and compare
// with the same expectations as the native tests (tests/run_tests.py).
"use strict";
const fs = require("fs");
const path = require("path");
const RockCore = require("../web/rock-core.js");

const PORT_DIR = path.join(__dirname, "..");
const REPO_DIR = path.join(PORT_DIR, "..");
const VARIANTS = ["original", "fixed"];
const ERROR = "<error>";

function readOriginal(name) {
  const raw = fs.readFileSync(path.join(REPO_DIR, name));
  const text = new TextDecoder("euc-kr").decode(raw);
  return text.replace(/\r\n/g, "\n").replace(/\x1a+$/, "");
}

async function main() {
  const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "cases.json"), "utf8"));
  let total = 0;
  let failures = 0;
  for (const variant of VARIANTS) {
    const wasm = fs.readFileSync(path.join(PORT_DIR, "build", "wasm", `rock-${variant}.wasm`));
    const module = await WebAssembly.compile(wasm);
    console.log(`[${variant}]`);
    for (const c of cases) {
      total++;
      const want = variant === "fixed" && c.expected_fixed !== undefined ? c.expected_fixed : c.expected;
      const source = readOriginal(c.input);
      const plain = await RockCore.generate(module, source, false);
      const verbose = await RockCore.generate(module, source, true);
      const got = plain.ok ? plain.sentence : ERROR;
      const gotVerbose = verbose.ok ? verbose.sentence : ERROR;
      const ok = want === ERROR
        ? got === ERROR
        : got === want && gotVerbose === got && verbose.trace.length > 0;
      if (!ok) failures++;
      console.log(`${ok ? "PASS" : "FAIL"}  ${c.input.padEnd(13)} ${got}`);
      if (!ok) console.log(`      expected: ${want}`);
    }
    console.log();
  }
  console.log(`${total - failures}/${total} passed`);
  process.exitCode = failures ? 1 : 0;
}

main().catch((e) => { console.error(e); process.exitCode = 1; });
