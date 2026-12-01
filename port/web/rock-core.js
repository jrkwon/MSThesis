/*
 * Runs the Rock-II generator compiled to WebAssembly (port/wasm/).
 * Shared by the standalone page and the Node test (tests/run_wasm_tests.js).
 *
 * The generator reads and writes KS C 5601 (EUC-KR). Decoding uses the
 * platform's TextDecoder; encoding uses a table built from it, limited to
 * the 2350 KS C 5601 syllables and symbols (both bytes 0xA1-0xFE), which are
 * the only characters the generator's code tables cover.
 */
(function (root) {
  "use strict";

  const RESULT_MARKER = "♥ 한국어 생성결과입니다.";
  const decoder = new TextDecoder("euc-kr");
  let encodeTable = null;

  function buildEncodeTable() {
    const table = new Map();
    const bytes = new Uint8Array(2);
    for (let lead = 0xa1; lead <= 0xfe; lead++) {
      for (let trail = 0xa1; trail <= 0xfe; trail++) {
        bytes[0] = lead;
        bytes[1] = trail;
        const ch = decoder.decode(bytes);
        if (ch.length === 1 && ch !== "�" && !table.has(ch)) {
          table.set(ch, (lead << 8) | trail);
        }
      }
    }
    return table;
  }

  class UnsupportedCharError extends Error {
    constructor(ch) {
      super(`KS C 5601 완성형에 없는 글자(${ch})가 있어 생성기에 넣을 수 없습니다.`);
      this.char = ch;
    }
  }

  function encodeKS(text) {
    if (!encodeTable) encodeTable = buildEncodeTable();
    const out = [];
    for (const ch of text.replace(/\r\n/g, "\n")) {
      const code = ch.codePointAt(0);
      if (code < 0x80) {
        out.push(code);
      } else {
        const ks = encodeTable.get(ch);
        if (ks === undefined) throw new UnsupportedCharError(ch);
        out.push(ks >> 8, ks & 0xff);
      }
    }
    return new Uint8Array(out);
  }

  class ExitSignal extends Error {
    constructor(code) {
      super(`generator exited with status ${code}`);
      this.code = code;
    }
  }

  function readOutput(exports, ptrFn, lenFn) {
    const len = exports[lenFn]();
    const bytes = new Uint8Array(exports.memory.buffer, exports[ptrFn](), len);
    return decoder.decode(bytes);
  }

  /*
   * Generate a sentence from a feature structure (.RCK text).
   * Resolves to { ok, sentence, trace, output }. ok is false when the
   * generator exits with an error; output then holds what it printed.
   */
  async function generate(module, text, verbose) {
    const input = encodeKS(text);
    const instance = await WebAssembly.instantiate(module, {
      env: { js_exit(code) { throw new ExitSignal(code); } },
    });
    const ex = instance.exports;
    if (input.length > ex.rock_input_capacity()) {
      throw new Error("입력이 너무 깁니다 (최대 64KB).");
    }
    new Uint8Array(ex.memory.buffer).set(input, ex.rock_input_buffer());
    let exitCode = null;
    try {
      ex.rock_run(input.length, verbose ? 1 : 0);
    } catch (e) {
      if (!(e instanceof ExitSignal)) throw e;
      exitCode = e.code;
    }
    const stdout = readOutput(ex, "rock_stdout", "rock_stdout_len");
    const stderr = readOutput(ex, "rock_stderr", "rock_stderr_len");
    const at = stdout.indexOf(RESULT_MARKER);
    if (exitCode !== null || at < 0) {
      return { ok: false, sentence: "", trace: "", output: (stdout + stderr).trim() };
    }
    return {
      ok: true,
      sentence: stdout.slice(at + RESULT_MARKER.length).trim(),
      trace: stdout.slice(0, at).trim(),
      output: stdout,
    };
  }

  const api = { generate, encodeKS, UnsupportedCharError };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.RockCore = api;
})(typeof self !== "undefined" ? self : this);
