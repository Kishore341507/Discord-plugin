# Embeds

An embed is an object inside `payload.embeds` (array, max 10 per message). Every field is optional, but an embed needs at least one of title, description, fields, image, thumbnail, author or footer to show anything.

```json
{
  "author":      { "name": "Role Bot", "icon_url": "https://...", "url": "https://..." },
  "title":       "Roles & Responsibilities",
  "url":         "https://example.com",
  "description": "Markdown text, up to 4096 chars",
  "color":       5793266,
  "fields": [
    { "name": "Admin", "value": "Owns the server", "inline": true }
  ],
  "thumbnail":   { "url": "https://..." },
  "image":       { "url": "https://..." },
  "footer":      { "text": "Footer text", "icon_url": "https://..." },
  "timestamp":   "2026-10-25T10:30:00.000Z"
}
```

## Limits (validate.py enforces these)

| Part | Limit |
|---|---|
| Embeds per message | 10 |
| Title | 256 chars |
| Description | 4096 chars |
| Fields | 25 per embed |
| Field name | 256 chars |
| Field value | 1024 chars |
| Footer text | 2048 chars |
| Author name | 256 chars |
| Total text across all embeds in a message | 6000 chars |
| `content` alongside embeds | 2000 chars |

## Layout behaviour worth knowing

- Fields with `"inline": true` sit side by side, up to 3 per row. Non-inline fields take a full row. Mixing them in a sensible order avoids ragged rows.
- `thumbnail` is a small image at the top right; `image` is a large image under the body.
- `color` draws the left bar. No colour = neutral grey bar.
- Markdown works in `description` and field `value` (including masked links). In `title`, `name` and footer text only plain text works (no bold, no links, no masked links).
- `timestamp` must be ISO 8601. Discord shows it in each viewer's local time next to the footer.
- Image URLs must be `https://` or `attachment://filename` (when a file is attached). The MCP sends no attachments, so use hosted URLs.

## Good practice

- One idea per embed. Several related blocks (e.g. one per role) can be separate embeds, but a single embed with fields is lighter and loads as one card.
- Keep field values short; long text belongs in the description.
