#!/usr/bin/env python3
"""Build a Discord-style HTML preview from message.json.

Usage:
    python build_preview.py message.json                 # writes preview.html next to message.json
    python build_preview.py message.json -o out.html
    python build_preview.py message.json --png shot.png  # also screenshot it (needs playwright + chromium)

message.json layout (a bare payload without the wrapper also works):
{
  "preview": {"username": "Role Bot", "avatar_url": null, "timestamp": null},   # preview only, never sent
  "target":  {"guild_id": null, "channel": null, "message_id": null},           # filled after sending
  "payload": {"content": "...", "embeds": [...], "components": [...]}           # exactly what gets sent
}

The preview is always generated from the JSON, so editing message.json and rebuilding is the only
way to change it. The script also runs validate.py and shows the results in the Checks tab.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from validate import validate, get_payload, clean_payload  # noqa: E402

TEMPLATE = os.path.join(HERE, "..", "assets", "preview-template.html")


def safe_json(obj):
    s = json.dumps(obj, ensure_ascii=False)
    return (s.replace("</", "<\\/").replace("<!--", "<\\!--")
             .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("message")
    ap.add_argument("-o", "--out")
    ap.add_argument("--png", help="also save a screenshot of the preview to this path")
    ap.add_argument("--width", type=int, default=900, help="screenshot viewport width")
    args = ap.parse_args()

    with open(args.message, encoding="utf-8") as f:
        data = json.load(f)
    payload, notes = clean_payload(get_payload(data))
    if notes:  # keep message.json minimal: empty keys and Discord-added ids are removed in place
        if isinstance(data, dict) and "payload" in data:
            data["payload"] = payload
        else:
            data = payload
        with open(args.message, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("Cleaned message.json: " + "; ".join(notes))
    report = validate(payload)
    wrapper = {
        "preview": data.get("preview", {}) if isinstance(data, dict) and "payload" in data else {},
        "target": data.get("target", {}) if isinstance(data, dict) and "payload" in data else {},
        "payload": payload,
        "report": report,
    }

    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    html = html.replace("__DATA__", safe_json(wrapper))

    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.message)), "preview.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)

    s = report["stats"]
    print(f"Wrote {out}")
    print(f"Type: {s['kind']} | {len(report['errors'])} errors, {len(report['warnings'])} warnings | components {s['components']}/40")
    for m in report["errors"]:
        print(f"  [ERROR] {m}")

    if args.png:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                b = p.chromium.launch()
                pg = b.new_page(viewport={"width": args.width, "height": 900})
                pg.goto("file://" + os.path.abspath(out))
                pg.wait_for_timeout(300)
                pg.screenshot(path=args.png, full_page=True)
                b.close()
            print(f"Screenshot: {args.png}")
        except Exception as e:  # screenshots are a convenience, never fatal
            print(f"Screenshot skipped: {e}")

    sys.exit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
