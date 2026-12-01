"""Write data.c embedding the generator's data tables for the wasm build.

Usage: python3 embed.py <build-dir> <output.c>
"""
import glob
import os
import sys


def main(build_dir, out_path):
    lines = ['#include "wasm.h"', ""]
    entries = []
    for i, path in enumerate(sorted(glob.glob(os.path.join(build_dir, "kg-*.dat")))):
        data = open(path, "rb").read()
        body = ",".join(str(b) for b in data)
        lines.append(f"static const unsigned char blob{i}[] = {{{body}}};")
        entries.append(f'  {{"{os.path.basename(path)}", blob{i}, {len(data)}}},')
    lines += ["", "const struct wasm_blob wasm_blobs[] = {"] + entries
    lines += ["  {0, 0, 0}", "};", ""]
    with open(out_path, "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
