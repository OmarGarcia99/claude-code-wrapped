#!/usr/bin/env python3
"""Inject data.json into assets/template.html and write a self-contained wrapped.html.

Usage: python build.py data.json wrapped.html
"""
import json, os, sys

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: build.py data.json out.html")
    here = os.path.dirname(os.path.abspath(__file__))
    tpl_path = os.path.join(here, "..", "assets", "template.html")
    with open(tpl_path, encoding="utf-8") as fh:
        tpl = fh.read()
    with open(sys.argv[1], encoding="utf-8") as fh:
        data = json.load(fh)
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*WRAPPED_DATA*/", blob, 1)
    with open(sys.argv[2], "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"Wrote {sys.argv[2]}")

if __name__ == "__main__":
    main()
