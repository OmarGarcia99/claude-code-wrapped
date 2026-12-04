#!/usr/bin/env python3
"""Export every Wrapped card as a 1080x1920 PNG (TikTok / Reels / Stories size).

Uses a local Chrome, Edge or Chromium in headless mode; nothing is uploaded.
Usage: python export_png.py wrapped.html out_dir [--browser PATH] [--slides 12]
"""
import argparse, os, pathlib, shutil, subprocess, sys

CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def find_browser():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    sys.exit("No Chrome/Edge/Chromium found. Pass --browser PATH.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("out_dir")
    ap.add_argument("--browser"); ap.add_argument("--slides", type=int, default=12)
    a = ap.parse_args()
    browser = a.browser or find_browser()
    out = pathlib.Path(a.out_dir).resolve(); out.mkdir(parents=True, exist_ok=True)
    url = pathlib.Path(a.html).resolve().as_uri()
    profile = out / ".chrome-profile"
    for i in range(1, a.slides + 1):
        png = out / f"wrapped_{i:02d}.png"
        cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               f"--user-data-dir={profile}", "--window-size=540,960", "--force-device-scale-factor=2",
               "--virtual-time-budget=6000", "--run-all-compositor-stages-before-draw",
               f"--screenshot={png}", f"{url}?slide={i}"]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        print(("ok   " if png.exists() else "FAIL ") + png.name)
    shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
