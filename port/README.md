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
| fixed | `build/fixed` | also `patches/fixes/*.patch` | Corrects the dependent search and ending attachment, and adds the adverbial ending -이 (see [Generation fixes](#generation-fixes)) |

Use the original variant to reproduce the thesis-era behavior.

## Quick start

```bash
cd port
make          # builds build/original/kg-rock and build/fixed/kg-rock
make test     # regression tests on the original RESULT*.RCK inputs
python3 webui/server.py   # then open http://127.0.0.1:8765/
```

For a page that needs no server or installation, open `web/rock-ii.html` in a
browser; see [Standalone web page](#standalone-web-page).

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
structure (SYN, SEM, VAL, SUBCAT). `SEN-2-3` and `SEN-3` correspond to the
1993 inputs `RESULT10.RCK` and `RESULT4.RCK`. Inputs for the other sentences
were added in 2026; see [Inputs made from SEN-*.TXT](#inputs-made-from-sen-txt).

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
(`patches/0001-fix-latent-memory-bugs.patch`; see also
`patches/0004-fix-call-signature.patch` under
[Standalone web page](#standalone-web-page)). Under MS-DOS these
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

These five are the 1993 inputs. The inputs added from the `SEN-*.TXT` notes
are covered in [Inputs made from SEN-*.TXT](#inputs-made-from-sen-txt).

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

The patches in `patches/fixes/` are applied only to the fixed variant. Each
change is marked `[port fix]` in the patched source.

`0002-fix-dependent-search-and-adverbial-ending.patch` (`kg-korea.c`):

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

`0003-fix-ending-attachment.patch` (`kg-merge.c`, `kg-nend.c`):

3. **Change flag for non-final endings.** `GetNEowPhrase` merges the ending
   with `MergeHangulStr` only when the 어미변경 column of `KG-NEND.DAT` is 1,
   and appends it otherwise. The original check was commented out, so every
   ending was merged.
4. **Final-consonant merge.** The last step of `MergeHangulStr`
   (`MergeHangulChar`) moves the final consonant of the ending's first
   syllable onto a vowel-final stem and drops the rest of that syllable. It
   now runs only for the cases it was written for: endings starting with 습
   or 는다 (자+습니다 gives 잡니다, 다가오+는다 gives 다가온다), endings starting
   with a vowel or a single jamo (그리+ㄴ gives 그린, 자+었 gives 잤), and
   after an inserted 으.

Effect of 0003, checked by calling `MergeHangulStr` directly:

| Stem + ending | original | fixed |
|---|---|---|
| 되 + 면 | 된 | 되면 |
| 피 + 고 | (empty) | 피고 |
| 하 + 는 | 한 | 하는 |
| 하 + 겠 | (empty) | 하겠 |
| 하 + 십시요 | 합시요 | 하십시요 |
| 가 + 는가 | 간가 | 가는가 |

Cases it does not change: vowel contraction still loses the ending in some
pairs (오+아 gives an empty string), and 으 is not inserted before full-syllable
endings (먹+면 gives 먹면).

## Inputs made from SEN-*.TXT

`RESULT5`-`RESULT9` and `RESULT11`-`RESULT14` were written in 2026 from the
1993 analysis notes, using the free numbers. They are KS C 5601 with CRLF line
endings like the 1993 inputs, and each starts with a comment naming its source
and target sentence. They are generated by `tools/make_rck.py` from the specs
in `tools/sen_specs.py`; run `python3 tools/sen_specs.py ..` to rebuild them.

| Input | Source | Construction | Target sentence |
|---|---|---|---|
| `RESULT5.RCK` | `SEN-1-0.TXT` | 서술절 | 이 책들은 글씨가 너무 작습니다 |
| `RESULT6.RCK` | `SEN-1-1.TXT` | 서술절 | 저 사람들은 웃옷이 소매가 짧군요 |
| `RESULT7.RCK` | `SEN-1-2.TXT` | 관형절 + 서술절 | 저기 서 있는 사람들은 웃옷의 소매가 짧군요 |
| `RESULT8.RCK` | `SEN-2-1.TXT` | 관형절 | 그 분이 노벨상을 타게 되었다는 소문이 있다 |
| `RESULT9.RCK` | `SEN-2-2.TXT` | 관계관형절 | 앞발이 짧은 토끼가 뜀박질을 잘 하는 이유를 알겠지? |
| `RESULT11.RCK` | `SEN-4.TXT` | 인용절 | 어떤 청년이 "이 근처에 혹시 절이 있습니까?"라고 물었다 |
| `RESULT12.RCK` | `SEN-5.TXT` | 이어진 문장 | 봄이 되면, 꽃이 피고 새가 운다 |
| `RESULT13.RCK` | `SEN-6.TXT` | 명사절 | 나는 아직도 그를 사랑하고 있음을 이제야 알았습니다 |
| `RESULT14.RCK` | `SEN-7.TXT` | 명사절 | 나는 그가 학생임을 몰랐어요 |

The notes use an earlier notation (VFORM DECL, OHONOR 6(합니다), ADVB, NMOD,
VP), which was mapped to the feature names in `kg-ftr.h`. Where the notes
used a feature the generator does not have, the closest existing one was
chosen:

- Plain adverbs (너무, 잘, 혹시, 아직도, 이제야, 저기): `(ADVEW (REF ...))`. ADVEW
  is the only adverbial feature in the generator's word-order list, it sits
  right before the predicate, and the particle table has no ADVEW entry, so
  the word is printed as is.
- Determiners (이, 저, 그, 어떤): `(PRENEW (REF ...))`, for the same reasons.
- Relative clauses and genitive nouns: `PREN`, as in `RESULT10.RCK`.
- Adjectives and 있다: `(ADJNAT +)`, which selects the adjective rows of
  `KG-EEND.DAT` (있다 rather than 있는다).
- Connected clauses (`SEN-5`): `ADVEW` clauses, following the note in
  `SEN-5.TXT` that the other verbs modify the main verb as adverbial forms.
  The 되면 clause is nested in the 피고 clause.
- Noun clauses (`SEN-6`, `SEN-7`): the notes split 음/ㅁ off as a noun. It is a
  REF with the clause attached as `PREN`, whose EWFORM is `GENCON` ("일반접속
  (명사형 전성어미 분리 후)" in `kg-ftr.h`). The notes attached the clause with
  STATE, but STATE is also the auxiliary 아 있다, so PREN is used instead.
- Quotation (`SEN-4`): the quoted clause is a `QUADIR` dependent.
- Endings with no table entry are approximated: -다는 (`RESULT8`) as PRENPR
  with PAST, and -지 (`RESULT9`) as IRROM with LOWER2.
- `IRRGLA` values (DIRGL, RFALL, RUEIRGL) record the irregular class. The
  generator does not use them.

Results (`make test` checks these):

| Input | original | fixed |
|---|---|---|
| `RESULT5.RCK` | 글씨가 이 책들은 너무 작습니다 | same |
| `RESULT6.RCK` | 소매가 웃옷이 저 사람들은 짧군요 | same |
| `RESULT7.RCK` | 웃옷의 소매가 저기 서아 있는 사람들은 짧군요 | same |
| `RESULT8.RCK` | 그 분이 노벨상을 타게 된 소문이 있다 | 그 분이 노벨상을 타게 되는 소문이 있다 |
| `RESULT9.RCK` | 앞발이 짧ㄴ 토끼가 뜀박질을 잘 한 이유를 알겠어 | 앞발이 짧ㄴ 토끼가 뜀박질을 잘 하는 이유를 알겠어 |
| `RESULT11.RCK` | exits with an error | 어떤 청년이 절이 이 근처에서 혹시 있습니까 묻었다 |
| `RESULT12.RCK` | 새가 꽃이 봄이 된  운다 | 새가 꽃이 봄이 되면 피고 운다 |
| `RESULT13.RCK` | 나는 그를 아직도 사랑하고 있+ 음을 이제야 알었습니다 | same |
| `RESULT14.RCK` | exits with an error | 나는 그가 학생+ ㅁ을 모어요 |

None of these matches its target sentence. The differences come from these
limits of the 1993 generator:

1. **Fixed word order.** `GetSentenceOrder` (`kg-korea.c`) sorts dependents
   by one list in which SUBJ precedes SUBJ2, TOPIC, SPLOC and ADVEW. Topics,
   locatives and fronted clauses therefore come after the subject (RESULT5, 6,
   7, 11, 12).
2. **Ending attachment after a vowel.** `MergeHangulStr` applies the 는다 to
   ㄴ다 rule to every ending after a vowel-final stem: 되+면 gives 된, 하+는
   gives 한, and 피+고 gives an empty string. `GetNEowPhrase` calls it for
   every non-final ending because the check of the table's 어미변경 flag is
   commented out. The fixed variant corrects this (patch 0003).
3. **Missing phonology.** No 으 insertion (짧+ㄴ gives 짧ㄴ), no vowel
   harmony after a consonant-final stem (알+었 gives 알었), no contraction for
   auxiliaries (`GetAuxlPhrase` appends 아_있 with `strcat`, giving 서아 있는),
   and no irregular conjugation (묻었다, 모어요).
4. **Missing endings and particles.** No -다는 or -지 ending. 라고 is in the
   particle table but is attached only after a noun (REF), not after a quoted
   clause. SPLOC always gives 에서, never 에.
5. **Noun clauses.** GENCON's ending in `KG-NEND.DAT` is a literal `+`, and
   음/ㅁ stays a separate word.
6. **Dependent search (original variant).** In RESULT11 and RESULT14 the
   search described under RESULT4 reaches a node without SUBCAT, and the
   generator exits with an error. The fixed variant finds the dependents.

The thesis conclusion lists coordinated sentences (병렬 복합문) as future
work, which is consistent with RESULT12.

## Web UI

`webui/server.py` is a small HTTP server (Python standard library) bound to
`127.0.0.1` by default. It serves `webui/index.html`, lists the `RESULT*.RCK`
files as examples, and runs the generator through `rock.py`, which converts
between Unicode and KS C 5601. Input is limited to the 2350 KS C 5601
syllables the generator's code tables cover; other syllables (for example 똠)
are rejected with a message. A version selector chooses between the original
and fixed variants, defaulting to original.

## Standalone web page

`web/rock-ii.html` is a single HTML file that runs the generator in the
browser. It contains both variants compiled to WebAssembly, the
`RESULT*.RCK` examples, and the same interface as the local web UI. It needs
no server, network access or installation: open the file, or serve it from
any static host. Input never leaves the browser.

How it is built (`make web`, which runs `make wasm` first):

- `make wasm` compiles each variant's patched sources to
  `build/wasm/rock-<variant>.wasm` with clang's wasm32 target and `wasm-ld`
  (tested with LLVM 10). Emscripten and the WASI SDK are not needed:
  `wasm/libc.c` implements the C library functions the generator uses
  (allocation, strings, a printf subset, qsort/bsearch, read-only in-memory
  files), and `wasm/embed.py` compiles the `kg-*.dat` tables into the module.
  The only import is `js_exit`, which the page uses to stop a run when the
  generator calls `exit()`.
- `web/rock-core.js` converts between Unicode and KS C 5601 with the
  browser's EUC-KR decoder, accepts only the KS C 5601 range, and runs each
  generation in a fresh WebAssembly instance.
- `web/build_page.py` embeds the JavaScript, the base64 modules and the
  examples into `web/template.html` and writes `web/rock-ii.html`. The
  generated file is committed so it can be opened or hosted directly.

WebAssembly checks function signatures, so `port.h` declares the `void`
functions that the 1993 sources call without a prototype, and
`patches/0004-fix-call-signature.patch` removes an extra argument that
`kg-main.c` passes to `GenerateKoreanSentence`. Neither changes the native
behavior.

`make wasm-test` runs every case in `tests/cases.json` through both wasm
modules in Node.js (`tests/run_wasm_tests.js`); the results are identical to
the native build.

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
