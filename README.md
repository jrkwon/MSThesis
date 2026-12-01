# Rock-II: Korean Sentence Generator Using Feature Structure

Master's thesis and source code, 1993.

**속성구조를 이용한 한국어 생성기의 설계와 구현**
*The Design and Implementation of Korean Generator Using Feature Structure*

Jaerock Kwon (권재락), M.S. thesis, Department of Electronic Communication
Engineering, Hanyang University, December 1993.

**Try it in the browser:** https://jrkwon.github.io/MSThesis/port/web/rock-ii.html
(no installation; the 1993 C generator compiled to WebAssembly)

## What it is

Rock-II (돌-2) is the Korean generation component for a transfer-based
machine translation system. It takes a Korean dependency structure written as
a feature structure and produces a sentence: it orders the constituents,
chooses particles (조사), and builds predicate phrases from stems,
pre-final endings, auxiliary predicates and final endings (어미). Particles,
endings and auxiliaries are kept in separate table files so the generator can
be adapted to another language with a similar structure.

Example input (`RESULT1.RCK`, reformatted) and output:

```
((POS   먹는다)
 (CAT   VERBP)
 (HEAD  (SYN    (EWFORM  DECLM)
                (OHONOR  LOWER1)
                (TENSE   PRESNT))
        (SEM    (PRED    먹))))
```

→ 먹는다

## Repository contents

| Path | Contents |
|---|---|
| `PAPER-GR.HWP`, `PAPER-GR.HWP.pdf` | Thesis body (49 pages; HWP and PDF) |
| `PAPER-G0.HWP`, `PAPER-G0.HWP.pdf` | Title and approval pages |
| `KG-*.C`, `KG-*.H` | Generator source (C, Borland C++ 3.1, MS-DOS large model) |
| `KG-ROCK.PRJ` | Borland C++ project file |
| `KG-*.DAT` | Tables: final endings, non-final endings, particles, auxiliaries |
| `RESULT*.RCK` | Input feature structures (see below) |
| `SEN-*.TXT` | 1993 analysis notes for the test sentences |
| `BUSA-BOJ.*`, `MK-BOJO.C` | June 1993 tools that build particle-combination tables |
| `CLIP.C`, `HEADER.C`, `UNIX2DOS.C`, `KG-FTR2.H`, `KG-RESLT.PRO` | Pasted analysis output, a file header template and other helpers |
| `port/` | 2026 port to modern systems: build, tests, web UI, WebAssembly |

Text files use two Hangul encodings. The generator's sources, tables and
inputs are KS C 5601 (완성형, EUC-KR); the June 1993 tools and most `SEN-*.TXT`
notes are Johab (상용조합형). Files keep their original CRLF line endings.
[port/README.md](port/README.md#hangul-encodings-in-the-repository) lists
each file.

`RESULT1`-`RESULT4` and `RESULT10` are the 1993 inputs; the POS labels of
`RESULT2` and `RESULT3` were corrected in 2026 (each file has a comment).
`RESULT5`-`RESULT9` and `RESULT11`-`RESULT14` were written in 2026 from the
`SEN-*.TXT` notes and say so in a header comment.

## Running it today

`port/` builds the unmodified 1993 sources on a current Unix system. The
originals in the repository root are copied, normalized and patched in
`port/build/`, never changed in place.

```bash
cd port
make           # native build of both variants
make test      # regression tests on all RESULT*.RCK inputs
python3 webui/server.py   # local web UI at http://127.0.0.1:8765/
make web       # rebuild the standalone page port/web/rock-ii.html
```

There are two variants:

- **original**: 1993 generation behavior, with only portability and
  memory-safety fixes. Use it to reproduce the thesis-era output.
- **fixed**: also corrects three generation bugs found during the port
  (dependent search, ending attachment, adverbial -이).

[port/README.md](port/README.md) has the details: build requirements, every
change and why it was made, test results, and the generator's known limits.

## Branches

The default branch is `master`.

`port-linux-webui` is the branch on which the 2026 port was developed. It
added everything under `port/`, the generated `RESULT*.RCK` inputs and the
POS corrections, in small commits:

1. Native build with gcc, and fixes for three latent memory bugs that MS-DOS
   never exposed.
2. Local web UI (`port/webui/`).
3. Investigation of output differences, and optional patches for the
   generation bugs (the fixed variant).
4. Inputs for the `SEN-*.TXT` sentences, and documentation of the limits they
   expose.
5. WebAssembly build without Emscripten, and the standalone page.

It was fast-forwarded into `master` on 2026-12-01 at commit `3942adc`, so its
history is part of `master` with no merge commit. This README was added to
`master` afterwards. The branch is kept for reference; new work goes to
`master` or to a new branch.

## Web page hosting

GitHub Pages serves the root of `master`. To update the browser version, run
`make web` in `port/` and push the regenerated `port/web/rock-ii.html` to
`master`.
