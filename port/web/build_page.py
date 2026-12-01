"""Build the standalone page web/rock-ii.html.

Embeds web/rock-core.js, both WebAssembly builds (build/wasm/rock-*.wasm,
base64) and the RESULT*.RCK examples into web/template.html, so the page
runs from a single file with no server or installation.

Usage: python3 web/build_page.py   (run `make wasm` first; `make web` does both)
"""
import base64
import datetime
import glob
import json
import os
import re
import subprocess

WEB_DIR = os.path.dirname(os.path.abspath(__file__))
PORT_DIR = os.path.dirname(WEB_DIR)
REPO_DIR = os.path.dirname(PORT_DIR)
VARIANTS = ("original", "fixed")


def natural_key(path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", path)]


def load_examples():
    examples = []
    for path in sorted(glob.glob(os.path.join(REPO_DIR, "RESULT*.RCK")), key=natural_key):
        raw = open(path, "rb").read().replace(b"\r\n", b"\n").rstrip(b"\x1a")
        text = raw.decode("cp949")
        match = re.search(r"\(POS\s+(\S+?)\)", text)
        label = match.group(1).replace("_", " ") if match else os.path.basename(path)
        examples.append({"name": os.path.basename(path), "label": label, "text": text})
    return examples


def script_json(obj):
    # Keep "</script>" and similar sequences from closing the script element.
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def toolchain():
    try:
        out = subprocess.run(["clang", "--version"], capture_output=True, text=True).stdout
        return out.splitlines()[0]
    except OSError:
        return "clang"


def main():
    page = open(os.path.join(WEB_DIR, "template.html"), encoding="utf-8").read()
    core = open(os.path.join(WEB_DIR, "rock-core.js"), encoding="utf-8").read()
    wasm = {}
    for variant in VARIANTS:
        with open(os.path.join(PORT_DIR, "build", "wasm", f"rock-{variant}.wasm"), "rb") as f:
            wasm[variant] = base64.b64encode(f.read()).decode("ascii")
    info = f"{datetime.date.today().isoformat()}, {toolchain()} (wasm32)"
    replacements = {
        "/*@ROCK_CORE@*/": core,
        "/*@WASM@*/null": script_json(wasm),
        "/*@EXAMPLES@*/[]": script_json(load_examples()),
        "@BUILD_INFO@": info,
    }
    for key, value in replacements.items():
        assert page.count(key) == 1, key
        page = page.replace(key, value)
    out = os.path.join(WEB_DIR, "rock-ii.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"wrote {out} ({len(page.encode('utf-8')) // 1024} KB)")


if __name__ == "__main__":
    main()
