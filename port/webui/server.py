"""Local web UI for the Rock-II Korean sentence generator.

Usage: python3 webui/server.py [--port 8765] [--host 127.0.0.1]
Requires the generator binary (run `make` in port/ first).
"""
import argparse
import glob
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WEBUI_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(WEBUI_DIR))
import rock  # noqa: E402

MAX_BODY = 64 * 1024


def natural_key(path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", path)]


def load_examples():
    paths = sorted(glob.glob(os.path.join(rock.REPO_DIR, "RESULT*.RCK")),
                   key=natural_key)
    examples = []
    for path in paths:
        name = os.path.basename(path)
        text = rock.read_original(name)
        match = re.search(r"\(POS\s+(\S+?)\)", text)
        label = match.group(1).replace("_", " ") if match else name
        examples.append({"name": name, "label": label, "text": text})
    return examples


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, obj):
        self._send(status, json.dumps(obj, ensure_ascii=False),
                   "application/json")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(WEBUI_DIR, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html")
        elif self.path == "/api/examples":
            self._json(200, load_examples())
        else:
            self._json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/generate":
            self._json(404, {"error": "Not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self._json(413, {"error": "입력이 너무 깁니다 (최대 64KB)."})
            return
        try:
            req = json.loads(self.rfile.read(length))
            text = req["input"]
        except (ValueError, KeyError, TypeError):
            self._json(400, {"error": "요청 형식이 잘못되었습니다."})
            return
        variant = req.get("variant", rock.DEFAULT_VARIANT)
        if variant not in rock.VARIANTS:
            self._json(400, {"error": f"알 수 없는 버전입니다: {variant}"})
            return
        try:
            sentence, trace = rock.generate(text, bool(req.get("verbose")),
                                            variant=variant)
        except UnicodeEncodeError as e:
            bad = e.object[e.start:e.end]
            self._json(200, {"error": "KS C 5601 완성형에 없는 글자"
                                      f"({bad})가 있어 생성기에 넣을 수 없습니다."})
        except rock.GenerationError as e:
            self._json(200, {"error": f"생성에 실패했습니다: {e}. "
                                      "속성구조의 괄호와 속성 이름을 확인하세요.",
                             "trace": e.output.strip()})
        else:
            self._json(200, {"sentence": sentence, "trace": trace})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    for variant in rock.VARIANTS:
        binary = os.path.join(rock.BUILD_ROOT, variant, "kg-rock")
        if not os.path.exists(binary):
            sys.exit(f"{binary} not found; run `make` in {rock.PORT_DIR}")
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Rock-II web UI: http://{args.host}:{args.port}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
