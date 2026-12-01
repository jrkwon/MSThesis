# Rock-II on modern Unix

This directory builds and runs **Rock-II (돌-2)**, the Korean sentence generator
implemented for the 1993 master's thesis in this repository
(`PAPER-GR.HWP.pdf`), with a current C compiler. It also provides a small local
web UI.

The original 1993 sources in the repository root are not modified. The
Makefile copies them into a build directory, normalizes them, applies patches,
and compiles there. It builds two variants:

| Variant | Directory | Patches | Generation behavior |
|---|---|---|---|
| original | `build/original` | `patches/*.patch` | Unchanged from 1993; only portability and memory-safety fixes |
| fixed | `build/fixed` | also `patches/fixes/*.patch` | Corrects the dependent search and adds the adverbial ending -이 (see [Generation fixes](#generation-fixes)) |

Use the original variant to reproduce the thesis-era behavior.

## Quick start

```bash
cd port
make          # builds build/original/kg-rock and build/fixed/kg-rock
make test     # regression tests on the original RESULT*.RCK inputs
python3 webui/server.py   # then open http://127.0.0.1:8765/
```

Requirements: a C compiler (tested with gcc 11.4 on Ubuntu 22.04, x86-64),
`make`, `patch`, and Python 3.8 or later (standard library only).

Command line use, from the variant's build directory because the generator
loads `kg-*.dat` from the working directory:

```bash
cd build/original && ./kg-rock ../../../RESULT10.RCK   # add `v` to print intermediate steps
```

Input and output are in KS C 5601 (EUC-KR); pipe the output through
`iconv -f cp949 -t utf-8` on a UTF-8 terminal.

## Hangul encodings in the repository

| Encoding | Files |
|---|---|
| KS C 5601 (완성형) | Generator sources `KG-*.C/H`, data tables `KG-*.DAT`, inputs `RESULT*.RCK`, `SEN-2-3.TXT`, `SEN-6.TXT`, `CLIP.C` |
| Johab (상용조합형) | `BUSA-BOJ.C/.DAT/.TXT`, `MK-BOJO.C`, the other `SEN-*.TXT` |

As section 6 of the thesis states, the generator keeps all sources and data
tables in KS C 5601 for portability, and converts to Johab internally
(`KG-CODE.C`) only when it needs to split or combine jamo. The Johab files are
earlier standalone tools from June 1993 (particle combination tables) and
analysis notes; they are not part of the generator build. `CLIP.C` is pasted
analysis output, not C source.

The `SEN-*.TXT` files are hand-written analyses of test sentences, one per
type of complex sentence: 서술절 (`SEN-1-*`), 관형절 (`SEN-2-*`), 부사절
(`SEN-3`), 인용절 (`SEN-4`), 이어진 문장 (`SEN-5`), and 명사절 (`SEN-6`,
`SEN-7`). Each shows the sentence, its dependency tree, and a draft feature
structure (SYN, SEM, VAL, SUBCAT). `SEN-2-3` and `SEN-3` correspond to
`RESULT10.RCK` and `RESULT4.RCK`; the other sentences have no `.RCK` input in
the repository.

When converting the Johab files, note that `iconv -f johab` maps byte `0x5C`
to `₩` (U+20A9), so `\n` in `MK-BOJO.C` appears as `₩n`.

## What the port changes

Build settings (`Makefile`):

- CRLF line endings and DOS end-of-file bytes (`0x1A`) are removed.
- `-funsigned-char` is required. Hangul byte arithmetic such as
  `(pszChar[0] << 8) + pszChar[1]` in `kg-merge.c` assumes unsigned `char`,
  which Borland C provides with its `-K` option. Without it, `RESULT1.RCK`
  produces 다 instead of 먹는다.
- `-std=gnu89` accepts the K&R-style function definitions.
- `-D__LARGE__` satisfies the large memory model check in `kg-main.c`.
- `port.h` is force-included to declare functions the sources call without a
  prototype. On 64-bit targets an implicit declaration truncates returned
  pointers.

Source fixes applied to both variants
(`patches/0001-fix-latent-memory-bugs.patch`). Under MS-DOS these
bugs read address 0 or overran heap blocks without crashing, so they never
showed up there:

1. `kg-node.c`, `GetRelationNumber`: the loop tested the input string
   (`pszRelationStr[i]`) instead of the table (`pszRelation[i]`), so it passed
   the table's terminating NULL to `strcmp`.
2. `kg-korea.c`: each phrase buffer was allocated to the exact length of the
   stem, and particles and endings were then appended with `strcat`, which
   overflowed the heap block. The buffer is now `MAX_STR_LEN` bytes.
3. `kg-main.c`: running without the optional second argument dereferenced
   `argv[2]`, which is NULL.

## Tests

`make test` runs each input listed in `tests/cases.json` on both variants, in
normal and verbose mode, and compares the output with the expected sentence.

| Input | original | fixed |
|---|---|---|
| `RESULT1.RCK` | 먹는다 | same |
| `RESULT2.RCK` | 잤습니까 | same |
| `RESULT3.RCK` | 자게 됐습니까 | same |
| `RESULT4.RCK` | 산그림자가 소리도 없는다 다가온다 | 산그림자가 소리도 없이 다가온다 |
| `RESULT10.RCK` | 철수가 그린 풍경화가 전람회에서 특선으로 뽑혔다 | same |

The generator never reads the POS label; it generates from the HEAD features.
None of the differences below comes from the port.

**RESULT2 and RESULT3 (POS labels corrected).** Both inputs set
`EWFORM IRROM`. `kg-ftr.h` defines IRROM as 의문법 (interrogative), and
`KG-EEND.DAT` maps IRROM with `OHONOR HIGHR3` to 습니까. The POS labels said
잤습니다 and 자게_되었습니다, which disagreed with the features, so they were
corrected to 잤습니까 and 자게_되었습니까, with a comment in each file. The
generated output did not change. (The generator writes 됐 for 되었.)

**RESULT4 (없는다 instead of 없이).** Two causes:

1. `GetNextNode4PathStack` (`kg-korea.c`) finds the syntactic node for each
   phrase by descending one SUBCAT level per element of the SEM path. The path
   for 없 is ADVEW, PRED, but the ADVEW daughter sits two SUBCAT levels down
   (inside the HEADD 소리도_없이_다가온다). The search therefore stops at that
   HEADD and 없 takes its SYN (EWFORM DECLM, LOWER1, PRESNT), which yields 없는다.
   Instrumenting `GeneratePredPhrase` confirms 없 receives EWFORM DECLM.
2. Even when the ADVEW node is reached (tested by moving it to the top SUBCAT
   level), the adverbial ending is not implemented: `KG-NEND.DAT` has no ADVEW
   entry, so the output is 소리도 없. The only code path that appends 이 (the
   VMODI branch of `GeneratePredPhrase`) first overwrites the stem with the
   feature name, which yields VMO.

The fixed variant corrects both; see [Generation fixes](#generation-fixes).

**RESULT10 (the thesis shows a different result).** The run printed in the
thesis (`PAPER-GR.HWP.pdf`, pp. 44-45) uses the same input (PASSIV +, PAST,
DECLM, no BECOME) and shows 뽑히게 되었다. This version of the code cannot
produce that: `GetPrefixPhrase` adds only 히 for PASSIV, and 게 되 comes only
from the BECOME feature. The sources in this repository are probably not the
exact version used for that run.

The test cases record current behavior so that changes to the port are
detected; they are not claims about the intended output.

## Generation fixes

`patches/fixes/0002-fix-dependent-search-and-adverbial-ending.patch` changes
`kg-korea.c` and is applied only to the fixed variant. Each change is marked
`[port fix]` in the patched source.

1. **Dependent search.** When the SUBCAT at the current level has no daughter
   with the path feature, `GetNextNode4PathStack` now follows the HEADD chain
   down through nested SUBCATs and returns the first matching daughter. If
   none matches, it falls back to the original behavior (the HEADD at the
   current level). Inputs whose dependents sit at the expected level are
   unaffected; all five sample inputs except RESULT4 give the same output.
2. **Adverbial ending.** `GeneratePredPhrase` appends 이 with `MergeHangulStr`
   when EWFORM is ADVEW, and the VMODI branch no longer copies the feature
   name over the stem.

Limitation: only -이 is generated, and it is correct only for stems ending in
a final consonant (없이, 같이, 많이). Vowel-final stems produce no ending, so
조용하, 다르 and 깨끗하 come out unchanged instead of 조용히, 달리 and 깨끗이.
Choosing among -이, -히 and -리 would need a dictionary of adverb forms, which
the 1993 data does not have.

## Web UI

`webui/server.py` is a small HTTP server (Python standard library) bound to
`127.0.0.1` by default. It serves `webui/index.html`, lists the `RESULT*.RCK`
files as examples, and runs the generator through `rock.py`, which converts
between Unicode and KS C 5601. Input is limited to the 2350 KS C 5601
syllables the generator's code tables cover; other syllables (for example 똠)
are rejected with a message. A version selector chooses between the original
and fixed variants, defaulting to original.

## Known limitations

- If a data table cannot be opened, the generator prints a message and then
  crashes, because `OpenDataFile` continues with a NULL file pointer. This is
  original behavior; `rock.py` always runs the generator in its variant's
  build directory, where the tables are.
- `GetTenseMorph` (`kg-korea.c`) scans `Tense2Morph[]`, which has no
  terminating entry, so an unknown TENSE value reads past the array. Known
  tense values are found before the end.
- The generator frees none of the nodes it allocates. It is a short-lived
  process, so this has no effect in practice.
