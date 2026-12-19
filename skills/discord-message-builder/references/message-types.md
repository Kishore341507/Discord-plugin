# Choosing a message type

Discord has three ways to build a message. Pick one per message; Components V2 cannot be combined with the other two.

| Type | Use it when | Payload keys | Notes |
|---|---|---|---|
| **Simple** | A short announcement, reply or plain text. No layout needed. | `content` | Max 2000 chars. Markdown works. |
| **Embed** | A classic "card": title, description, fields, thumbnail/image, footer, colour bar. Up to 10 per message. | `content` (optional) + `embeds` | Familiar look, rich metadata (author, footer, timestamp), inline field grids. |
| **Components V2** | Modern modular layouts: headed sections, dividers, galleries, buttons/selects placed inside the layout. Rules pages, role guides, dashboards, menus. | `components` only | Sets flag `1 << 15` (32768). No `content`, no `embeds`, no polls or stickers. |

## How to choose

- The user says "embed" → embeds. They say "component", "components v2", "container", "section", "modern" → Components V2. They say "message", "text", "announce" with no layout → simple.
- If the user doesn't say, and the content has several titled blocks (like a roles list, rules, FAQ), Components V2 is the better fit because each block gets its own container, separator and heading. If it is one titled card with a few fields, an embed is simpler. When in doubt, say which you chose and offer to switch.
- Switching a message between classic and V2 after it was sent is not reliable on Discord's side. When the user changes type, build a fresh message and, if needed, delete the old one rather than editing it in place.

## Payload shapes

Simple:
```json
{ "content": "Server maintenance at **18:00 UTC**." }
```

Embed:
```json
{ "embeds": [ { "title": "Rules", "description": "Be kind.", "color": 5793266 } ] }
```

Components V2:
```json
{ "components": [ { "type": 17, "components": [ { "type": 10, "content": "# Title" } ] } ] }
```
The Discord MCP detects V2 on its own and sets the flag. If you ever call the raw API yourself, add `"flags": 32768`.

## Colours

Do not add colours unless the user asks. Embeds look fine with no `color` (neutral bar), and Components V2 containers need no `accent_color`. When asked, colours are integers: `0x5865F2` = 5793266. Convert hex with `int("5865F2", 16)`.

## Mentions and safety

The MCP suppresses user, role and `@everyone` pings by default (`allow_mentions=false`). Mention syntax still renders as a pill in the preview. Only enable pings when the user explicitly wants to notify people.
