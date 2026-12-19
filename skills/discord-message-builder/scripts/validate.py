#!/usr/bin/env python3
"""Validate a Discord message against Discord's structure and size limits.

Usage:
    python validate.py message.json          # human-readable report, exit 1 on errors
    python validate.py message.json --json   # machine-readable report

Accepts either the skill's message.json ({"payload": {...}, ...}) or a bare payload
({"content": ..., "embeds": [...], "components": [...]}).
"""
import json
import re
import sys

TEXT_DISPLAY, SEPARATOR, SECTION, CONTAINER = 10, 14, 9, 17
ACTION_ROW, BUTTON, STRING_SELECT = 1, 2, 3
SELECT_TYPES = {3, 5, 6, 7, 8}
THUMBNAIL, MEDIA_GALLERY, FILE = 11, 12, 13
TOP_LEVEL_V2 = {ACTION_ROW, SECTION, TEXT_DISPLAY, MEDIA_GALLERY, FILE, SEPARATOR, CONTAINER}
CONTAINER_CHILDREN = {ACTION_ROW, TEXT_DISPLAY, SECTION, MEDIA_GALLERY, SEPARATOR, FILE}
KNOWN_KEYS = {"content", "embeds", "components"}

MAX_COMPONENTS = 40
MAX_V2_TEXT = 4000
MAX_CONTENT = 2000
MAX_EMBEDS = 10
MAX_EMBED_TOTAL = 6000


def get_payload(data):
    if isinstance(data, dict) and "payload" in data and isinstance(data["payload"], dict):
        return data["payload"]
    return data


def count_components(c):
    n = 1
    for child in c.get("components", []) or []:
        if isinstance(child, dict):
            n += count_components(child)
    if isinstance(c.get("accessory"), dict):
        n += count_components(c["accessory"])
    return n


def url_ok(u):
    return isinstance(u, str) and (u.startswith("https://") or u.startswith("http://") or u.startswith("attachment://"))


def clean_payload(payload):
    """Drop keys that only add noise, so what we send is minimal and valid.

    - null / empty content, embeds, components
    - the numeric 'id' Discord adds to every component when you fetch a message
      (custom-emoji ids are left alone: emoji objects have no 'type')
    Returns (cleaned_payload, notes).
    """
    notes = []
    if not isinstance(payload, dict):
        return payload, notes
    out = dict(payload)
    for k in ("content", "embeds", "components"):
        if k in out and out[k] in (None, "", []):
            del out[k]
            notes.append(f"removed empty '{k}'")
    removed = [0]

    def strip(o):
        if isinstance(o, dict):
            if "type" in o and "id" in o:
                del o["id"]
                removed[0] += 1
            for v in o.values():
                strip(v)
        elif isinstance(o, list):
            for v in o:
                strip(v)

    if "components" in out:
        out["components"] = json.loads(json.dumps(out["components"]))
        strip(out["components"])
    if removed[0]:
        notes.append(f"removed {removed[0]} component id(s) added by Discord")
    return out, notes


def validate(payload):
    """Never raises: a malformed structure becomes a normal error message."""
    try:
        return _validate(payload)
    except Exception as e:  # e.g. a string where an object belongs
        return {"errors": [f"Malformed structure ({type(e).__name__}: {e}). Check that every embed, field, component and option is a JSON object."],
                "warnings": [], "info": [],
                "stats": {"kind": "empty", "components": 0, "v2_text_chars": 0, "embed_chars": 0, "content_chars": 0, "embeds": 0}}


def _validate(payload):
    errors, warnings, info = [], [], []
    stats = {"kind": "empty", "components": 0, "v2_text_chars": 0, "embed_chars": 0, "content_chars": 0, "embeds": 0}

    if not isinstance(payload, dict):
        return {"errors": ["Payload must be a JSON object."], "warnings": [], "info": [], "stats": stats}

    for k in payload:
        if k not in KNOWN_KEYS:
            warnings.append(f"Unknown payload key '{k}' will be ignored or rejected by Discord.")

    content = payload.get("content")
    embeds = payload.get("embeds") or []
    components = payload.get("components") or []

    if components:
        stats["kind"] = "components_v2"
    elif embeds:
        stats["kind"] = "embed"
    elif content:
        stats["kind"] = "simple"
    else:
        errors.append("Message is empty: add content, embeds or components.")

    if content is not None:
        if not isinstance(content, str):
            errors.append("content must be a string.")
        else:
            stats["content_chars"] = len(content)
            if len(content) > MAX_CONTENT:
                errors.append(f"content is {len(content)} chars; the limit is {MAX_CONTENT}.")

    # ---------------- embeds ----------------
    if embeds:
        if not isinstance(embeds, list):
            errors.append("embeds must be a list.")
            embeds = []
        stats["embeds"] = len(embeds)
        if len(embeds) > MAX_EMBEDS:
            errors.append(f"{len(embeds)} embeds; the limit is {MAX_EMBEDS}.")
        total = 0
        for i, e in enumerate(embeds, 1):
            p = f"embed {i}"
            if not isinstance(e, dict):
                errors.append(f"{p} must be an object.")
                continue
            title = e.get("title", "") or ""
            desc = e.get("description", "") or ""
            if len(title) > 256:
                errors.append(f"{p}: title is {len(title)} chars (max 256).")
            if len(desc) > 4096:
                errors.append(f"{p}: description is {len(desc)} chars (max 4096).")
            total += len(title) + len(desc)
            fields = e.get("fields") or []
            if len(fields) > 25:
                errors.append(f"{p}: {len(fields)} fields (max 25).")
            for j, f in enumerate(fields, 1):
                if not isinstance(f, dict):
                    errors.append(f"{p} field {j}: must be an object with name and value.")
                    continue
                n, v = f.get("name", ""), f.get("value", "")
                if not n or not v:
                    errors.append(f"{p} field {j}: name and value are both required and non-empty.")
                if len(n) > 256:
                    errors.append(f"{p} field {j}: name is {len(n)} chars (max 256).")
                if len(v) > 1024:
                    errors.append(f"{p} field {j}: value is {len(v)} chars (max 1024).")
                total += len(n) + len(v)
            ft = (e.get("footer") or {}).get("text", "") or ""
            if e.get("footer") and not ft:
                errors.append(f"{p}: footer needs a 'text' (Discord rejects a footer with only an icon).")
            if len(ft) > 2048:
                errors.append(f"{p}: footer text is {len(ft)} chars (max 2048).")
            total += len(ft)
            an = (e.get("author") or {}).get("name", "") or ""
            if e.get("author") and not an:
                errors.append(f"{p}: author needs a 'name'.")
            if len(an) > 256:
                errors.append(f"{p}: author name is {len(an)} chars (max 256).")
            total += len(an)
            col = e.get("color")
            if col is not None and (not isinstance(col, int) or not 0 <= col <= 0xFFFFFF):
                errors.append(f"{p}: color must be an integer between 0 and 16777215.")
            for key in ("image", "thumbnail"):
                if key in e and not url_ok((e[key] or {}).get("url")):
                    errors.append(f"{p}: {key}.url must start with https:// or attachment://.")
            if not any(e.get(k) for k in ("title", "description", "fields", "image", "thumbnail", "author", "footer")):
                warnings.append(f"{p} has nothing visible (no title, description, fields, image, author or footer).")
        stats["embed_chars"] = total
        if total > MAX_EMBED_TOTAL:
            errors.append(f"Embeds contain {total} chars of text in total; the limit is {MAX_EMBED_TOTAL}.")

    # ---------------- components v2 ----------------
    if components:
        if not isinstance(components, list):
            errors.append("components must be a list.")
            components = []
        if content:
            errors.append("Components V2 messages cannot include content. Move the text into a Text Display (type 10).")
        if embeds:
            errors.append("Components V2 messages cannot include embeds. Use containers or send a separate message.")
        total_components = sum(count_components(c) for c in components if isinstance(c, dict))
        stats["components"] = total_components
        if total_components > MAX_COMPONENTS:
            errors.append(f"{total_components} components; the limit is {MAX_COMPONENTS} (nested ones count).")
        text_chars = [0]

        def check(c, path, parent):
            if not isinstance(c, dict):
                errors.append(f"{path}: component must be an object.")
                return
            t = c.get("type")
            if t is None:
                errors.append(f"{path}: missing 'type'.")
                return
            if parent is None and t not in TOP_LEVEL_V2:
                errors.append(f"{path}: type {t} is not allowed at the top level.")
            if t == CONTAINER:
                if parent == CONTAINER:
                    errors.append(f"{path}: containers cannot be nested.")
                col = c.get("accent_color")
                if col is not None and (not isinstance(col, int) or not 0 <= col <= 0xFFFFFF):
                    errors.append(f"{path}: accent_color must be an integer between 0 and 16777215.")
                kids = c.get("components") or []
                if not kids:
                    errors.append(f"{path}: container has no children.")
                for i, k in enumerate(kids):
                    if isinstance(k, dict) and k.get("type") not in CONTAINER_CHILDREN:
                        errors.append(f"{path}.components[{i}]: type {k.get('type')} is not allowed inside a container.")
                    check(k, f"{path}.components[{i}]", CONTAINER)
            elif t == TEXT_DISPLAY:
                txt = c.get("content")
                if not isinstance(txt, str) or not txt.strip():
                    errors.append(f"{path}: text display needs non-empty content.")
                else:
                    text_chars[0] += len(txt)
            elif t == SEPARATOR:
                if c.get("spacing", 1) not in (1, 2):
                    errors.append(f"{path}: separator spacing must be 1 (small) or 2 (large).")
            elif t == SECTION:
                kids = c.get("components") or []
                if not 1 <= len(kids) <= 3:
                    errors.append(f"{path}: section needs 1 to 3 text displays (has {len(kids)}).")
                for i, k in enumerate(kids):
                    if isinstance(k, dict) and k.get("type") != TEXT_DISPLAY:
                        errors.append(f"{path}.components[{i}]: sections can only hold text displays.")
                    check(k, f"{path}.components[{i}]", SECTION)
                acc = c.get("accessory")
                if not isinstance(acc, dict):
                    errors.append(f"{path}: section requires an accessory (button or thumbnail).")
                elif acc.get("type") not in (BUTTON, THUMBNAIL):
                    errors.append(f"{path}.accessory: must be a button (2) or thumbnail (11).")
                else:
                    check(acc, f"{path}.accessory", SECTION)
            elif t == THUMBNAIL:
                if parent != SECTION:
                    errors.append(f"{path}: thumbnails are only valid as a section accessory.")
                if not url_ok((c.get("media") or {}).get("url")):
                    errors.append(f"{path}: thumbnail media.url must start with https:// or attachment://.")
                if len(c.get("description") or "") > 1024:
                    errors.append(f"{path}: thumbnail description is over 1024 chars.")
            elif t == MEDIA_GALLERY:
                items = c.get("items") or []
                if not 1 <= len(items) <= 10:
                    errors.append(f"{path}: media gallery needs 1 to 10 items (has {len(items)}).")
                for i, it in enumerate(items):
                    if not url_ok(((it or {}).get("media") or {}).get("url")):
                        errors.append(f"{path}.items[{i}]: media.url must start with https:// or attachment://.")
            elif t == FILE:
                u = ((c.get("file") or {}).get("url")) or ""
                if not u.startswith("attachment://"):
                    errors.append(f"{path}: file.url must be attachment://<filename>. The MCP does not upload attachments, so avoid File components.")
            elif t == ACTION_ROW:
                kids = c.get("components") or []
                btns = [k for k in kids if isinstance(k, dict) and k.get("type") == BUTTON]
                sels = [k for k in kids if isinstance(k, dict) and k.get("type") in SELECT_TYPES]
                if not kids:
                    errors.append(f"{path}: action row is empty.")
                if sels and (len(sels) > 1 or btns):
                    errors.append(f"{path}: an action row holds either one select or up to 5 buttons, not both.")
                if len(btns) > 5:
                    errors.append(f"{path}: {len(btns)} buttons in one row (max 5).")
                for i, k in enumerate(kids):
                    check(k, f"{path}.components[{i}]", ACTION_ROW)
            elif t == BUTTON:
                style = c.get("style")
                if style not in (1, 2, 3, 4, 5):
                    errors.append(f"{path}: button style must be 1 to 5.")
                if not c.get("label") and not c.get("emoji"):
                    errors.append(f"{path}: button needs a label or an emoji.")
                if len(c.get("label") or "") > 80:
                    errors.append(f"{path}: button label is over 80 chars.")
                if style == 5:
                    if not str(c.get("url", "")).startswith(("http://", "https://")):
                        errors.append(f"{path}: link button needs an http(s) url.")
                    if c.get("custom_id"):
                        errors.append(f"{path}: link buttons cannot have a custom_id.")
                else:
                    if not c.get("custom_id"):
                        errors.append(f"{path}: non-link button needs a custom_id.")
                    else:
                        warnings.append(f"{path}: interactive button '{c.get('custom_id')}' does nothing unless the bot handles that custom_id; clicking will show 'interaction failed'. Prefer a link button (style 5).")
            elif t in SELECT_TYPES:
                if not c.get("custom_id"):
                    errors.append(f"{path}: select needs a custom_id.")
                else:
                    warnings.append(f"{path}: select '{c.get('custom_id')}' does nothing unless the bot handles that custom_id.")
                if t == STRING_SELECT:
                    opts = c.get("options") or []
                    if not 1 <= len(opts) <= 25:
                        errors.append(f"{path}: string select needs 1 to 25 options (has {len(opts)}).")
                    for i, o in enumerate(opts):
                        if not isinstance(o, dict):
                            errors.append(f"{path}.options[{i}]: must be an object with label and value.")
                            continue
                        for key in ("label", "value"):
                            if not o.get(key) or len(o[key]) > 100:
                                errors.append(f"{path}.options[{i}]: {key} is required and max 100 chars.")
                if len(c.get("placeholder") or "") > 150:
                    errors.append(f"{path}: placeholder is over 150 chars.")
            else:
                errors.append(f"{path}: unknown component type {t}.")

        for i, c in enumerate(components):
            check(c, f"components[{i}]", None)
        stats["v2_text_chars"] = text_chars[0]
        if text_chars[0] > MAX_V2_TEXT:
            errors.append(f"Text displays hold {text_chars[0]} chars in total; the limit is {MAX_V2_TEXT}.")

    # ---------------- mentions ----------------
    blob = json.dumps(payload, ensure_ascii=False)
    if re.search(r"@everyone|@here|<@&\d+>|<@!?\d+>", blob):
        info.append("The message contains mentions. The MCP suppresses pings by default (allow_mentions=false), so nobody is notified unless you enable it.")

    return {"errors": errors, "warnings": warnings, "info": info, "stats": stats}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    report = validate(get_payload(data))
    if "--json" in sys.argv:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        s = report["stats"]
        print(f"Type: {s['kind']}  |  components {s['components']}/{MAX_COMPONENTS}  |  "
              f"V2 text {s['v2_text_chars']}/{MAX_V2_TEXT}  |  embed text {s['embed_chars']}/{MAX_EMBED_TOTAL}")
        for label, items in (("ERROR", report["errors"]), ("WARN", report["warnings"]), ("INFO", report["info"])):
            for m in items:
                print(f"[{label}] {m}")
        if not report["errors"]:
            print("OK: no blocking errors.")
    sys.exit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
