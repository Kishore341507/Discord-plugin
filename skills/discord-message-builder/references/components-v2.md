# Components V2

A Components V2 message is a tree of components in `payload.components`. It replaces `content` and `embeds` entirely: those fields must be absent. Discord sets message flag `IS_COMPONENTS_V2 = 1 << 15` (32768); the Discord MCP does this automatically.

## Limits (validate.py enforces these)

- **40 components total per message**, counting every nested component (a container with 3 children counts as 4; a section counts itself, its text displays and its accessory).
- **4000 characters total** across all text display `content` in the message.
- Top level may hold: Action Row, Section, Text Display, Media Gallery, File, Separator, Container.

## Component reference

| Type id | Name | Purpose | Key fields |
|---|---|---|---|
| 17 | Container | Card that groups children, optional coloured left bar | `components`, `accent_color` (int, optional), `spoiler` |
| 10 | Text Display | Markdown text | `content` |
| 14 | Separator | Spacing and optional divider line | `divider` (default true), `spacing` (1 small, 2 large) |
| 9 | Section | 1 to 3 text displays beside one accessory | `components` (text displays), `accessory` (button or thumbnail, required) |
| 11 | Thumbnail | Small image; only valid as a Section accessory | `media: {url}`, `description`, `spoiler` |
| 12 | Media Gallery | 1 to 10 images/videos in a grid | `items: [{media:{url}, description, spoiler}]` |
| 13 | File | Attached file | `file: {url: "attachment://name"}`, `spoiler` |
| 1 | Action Row | Holds up to 5 buttons, or exactly 1 select | `components` |
| 2 | Button | Clickable | `style`, `label`, `custom_id` or `url`, `emoji`, `disabled` |
| 3 | String Select | Dropdown | `custom_id`, `options`, `placeholder`, `min_values`, `max_values` |

Container children may be: Action Row, Text Display, Section, Media Gallery, Separator, File. Containers cannot nest inside containers.

## Buttons

Styles: 1 primary (blurple), 2 secondary (grey), 3 success (green), 4 danger (red), 5 link (grey with an arrow icon, needs `url`).

Interactive buttons and selects (styles 1 to 4, any select) need a `custom_id` and a bot that handles the interaction. A message sent through the MCP has no handler, so clicking will show "This interaction failed". Therefore:

- Prefer **link buttons** (style 5) when the user wants something clickable.
- Use interactive components only if the user says their bot handles them, and tell them the `custom_id` values so they can wire them up.
- For a purely informational layout (roles list, rules), use no buttons at all.

## Layout patterns

Titled block with divider:
```json
{ "type": 17, "components": [
  { "type": 10, "content": "## Admin\n-# Server owner level" },
  { "type": 14, "divider": true, "spacing": 1 },
  { "type": 10, "content": "- Final decisions\n- Manage roles and bots" }
] }
```

Text with an image accessory:
```json
{ "type": 9,
  "components": [ { "type": 10, "content": "**Event night**\nFriday 8 PM" } ],
  "accessory": { "type": 11, "media": { "url": "https://example.com/pic.png" } } }
```

Text with a link button accessory:
```json
{ "type": 9,
  "components": [ { "type": 10, "content": "Read the full guide" } ],
  "accessory": { "type": 2, "style": 5, "label": "Open", "url": "https://example.com" } }
```

Row of link buttons:
```json
{ "type": 1, "components": [
  { "type": 2, "style": 5, "label": "Docs", "url": "https://example.com/docs" },
  { "type": 2, "style": 5, "label": "Support", "url": "https://example.com/help" }
] }
```

## Budgeting the 40 components

A container with a heading, separator and body costs 4. So a message with a header container (3 to 4) plus one container per item fits about 8 to 9 items. For longer lists, put several items in one Text Display, or split into two messages. validate.py reports the count so you can see the headroom.

## Colours

`accent_color` is optional and should be left out unless the user asks for colour. Without it, containers are neutral.
