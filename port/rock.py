"""Python interface to the Rock-II generator binary built by the Makefile.

The generator reads and writes KS C 5601 (cp949) text. This module accepts
and returns Unicode strings and handles the conversion.
"""
import os
import subprocess
import tempfile

PORT_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_ROOT = os.path.join(PORT_DIR, "build")
REPO_DIR = os.path.dirname(PORT_DIR)

# Printed by kg-main.c right before the generated sentence.
RESULT_MARKER = "♥ 한국어 생성결과입니다."
ENCODING = "cp949"

# Build variants produced by the Makefile:
#   original  generation behavior unchanged from 1993
#   fixed     with the generation-logic patches in patches/fixes/
VARIANTS = ("original", "fixed")
DEFAULT_VARIANT = "original"


class GenerationError(Exception):
    def __init__(self, message, output=""):
        super().__init__(message)
        self.output = output


def encode_ks(text):
    """Encode text as KS C 5601 (EUC-KR), rejecting cp949 extensions.

    The generator's code tables cover only the 2350 KS C 5601 syllables,
    whose bytes both lie in 0xA1-0xFE. cp949 also encodes the other 8822
    syllables (e.g. 똠) with lower byte values, which the generator cannot
    process, so those are rejected here.
    """
    out = bytearray()
    for i, ch in enumerate(text):
        b = ch.encode(ENCODING)
        if len(b) == 2 and not (b[0] >= 0xA1 and b[1] >= 0xA1):
            raise UnicodeEncodeError("ks_c_5601", text, i, i + 1,
                                     "not in KS C 5601")
        out += b
    return bytes(out)


def generate(feature_structure, verbose=False, variant=DEFAULT_VARIANT,
             timeout=5):
    """Run the generator on a feature structure (the .RCK file format).

    variant selects the build in VARIANTS.

    Returns (sentence, trace). The trace holds the intermediate steps the
    generator prints in verbose mode, and is empty otherwise.
    Raises UnicodeEncodeError for characters outside KS C 5601 and
    GenerationError when the generator fails.
    """
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}; choose from {VARIANTS}")
    build_dir = os.path.join(BUILD_ROOT, variant)
    binary = os.path.join(build_dir, "kg-rock")
    if not os.path.exists(binary):
        raise GenerationError(f"{binary} not found; run `make` in {PORT_DIR}")
    data = encode_ks(feature_structure.replace("\r\n", "\n"))
    fd, path = tempfile.mkstemp(suffix=".rck")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        args = [binary, path] + (["v"] if verbose else [])
        # The generator loads kg-*.dat from the working directory.
        proc = subprocess.run(args, cwd=build_dir, capture_output=True,
                              timeout=timeout)
    finally:
        os.unlink(path)
    out = proc.stdout.decode(ENCODING, errors="replace")
    err = proc.stderr.decode(ENCODING, errors="replace")
    if proc.returncode < 0 or RESULT_MARKER not in out:
        raise GenerationError(
            f"generator failed (exit status {proc.returncode})", out + err)
    trace, _, result = out.partition(RESULT_MARKER)
    return result.strip(), trace.strip()


def read_original(name):
    """Read a KS C 5601 file from the repository root as Unicode text."""
    with open(os.path.join(REPO_DIR, name), "rb") as f:
        raw = f.read()
    return raw.replace(b"\r\n", b"\n").rstrip(b"\x1a").decode(ENCODING)
