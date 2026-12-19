---
name: discord-message-builder
description: Design, preview, revise and send Discord messages - simple text, embeds, and Components V2 (containers, sections, text displays, separators, galleries, buttons). Builds a message.json, renders a Discord-style HTML preview from it, keeps both in sync on every edit, validates Discord limits, and posts or edits the message through the Discord MCP. Use this skill whenever the user wants to create, draft, mock up, preview, explain, update or send a Discord message, embed, announcement, rules/roles/welcome post, bot message or "components v2" layout, or asks what an embed or component is, even if they never say "skill" or "preview". Also use it for follow-ups like "change the title", "add a field", "remove the colours" or "send it to this channel id" on a message built earlier in the conversation.
---

# Discord message builder

Builds Discord messages as data, previews them as a Discord-looking HTML page, and sends them with the Discord MCP. Three message types are supported: **simple** (`content`), **embeds**, and **Components V2**.

## The one rule that keeps everything consistent

Every message lives in a single file, `message.json`. The HTML preview and the JSON sent to Discord are both generated from it. To change anything, edit `message.json` and rebuild; never hand-edit `preview.html` and never type a payload straight into `send_message` from memory. This is what lets a request like "make the title shorter" update the preview, the JSON and the eventual Discord message together.

```
discord-messages/<slug>/
├── message.json     # source of truth
└── preview.html     # generated, disposable
```

`message.json` layout:

```json
{
  "preview": { "username": "Role Bot", "avatar_url": null, "timestamp": null },
  "target":  { "guild_id": null, "channel": null, "message_id": null },
  "payload": { "components": [ ] }
}
```

- `payload` is exactly what Discord receives. Include only the one type you use (`content`, `embeds` or `components`); the build script removes any empty keys.
- `preview` only affects how the mock looks (bot name, avatar). It is never sent.
- `target` stays empty until the message is sent; then it stores where it went, so later edits update that same Discord message.

Use a short kebab-case slug for the folder (`roles-guide`, `welcome-embed`). Reuse the folder when the user is iterating on the same message.

## Quick path for tiny messages

If the user just wants a short plain-text message posted ("send hi in this channel") and hasn't asked for a preview, embed or components, skip the files: resolve the channel (see `references/sending.md`) and call `send_message` with `content`. The workflow below is for messages worth designing.

## Workflow

1. **Pick the type.** Read `references/message-types.md`. In short: plain text → simple; one titled card with fields → embed; several titled blocks, dividers, buttons or "modern/components v2" → Components V2. Say which you chose in one line and offer to switch. Components V2 cannot be mixed with `content` or `embeds`.
2. **Load only the reference you need** before writing JSON: `references/embeds.md`, `references/components-v2.md`, `references/markdown.md`. They hold the schemas and limits, so you don't have to guess field names.
3. **Write `message.json`** with real content from the user's request. If the user gave no wording, write sensible placeholder text and tell them it is placeholder.
4. **Build and check:**
   ```bash
   python <skill>/scripts/build_preview.py discord-messages/<slug>/message.json
   ```
   This validates (Discord limits, structure) and writes `preview.html` beside the JSON. Fix every error it prints before showing the user. Add `--png shot.png` to screenshot the preview if you want to check the look yourself.
5. **Show the preview.** Deliver `preview.html` with the file-delivery tool you have (`SendUserFile` with display `render`, or `present_files`). Add one or two sentences about what it shows. Do not paste the JSON into chat unless asked; the preview has a JSON tab and a Checks tab.
6. **Iterate.** For each change request, edit `message.json` (use Edit for small changes), rebuild, redeliver the preview. Rebuilding after every change is the whole point; a stale preview is worse than none.
7. **Send** only when the user asks (see below).

## Updating a message already on Discord

Use this when the message isn't in this conversation's `message.json` (for example "update the message I sent yesterday"), or when the user asks you to fetch or read a message.

1. Ask for the message ID, and the channel if you don't have it.
2. Call `get_message` (a deferred tool; load it with ToolSearch) with `channel`, `message_id` and `guild_id`.
3. Create `message.json` from the result: `payload` takes its `content`, `embeds` and `components`; `preview.username` and `avatar_url` come from `author`; `target` gets the guild, channel and message ID. The build script strips the empty `content` and the component `id`s that Discord adds.
4. Build and show the preview so the user sees the current message, then apply their changes with the normal edit loop.
5. Send with `message_id` to edit in place. Only the bot's own messages can be edited; if the author is someone else or the edit is rejected, say so and offer to post a new message.

If the user only wants to read or summarise a message, `get_message` alone is enough.

## Explaining components or embeds

When the user asks what a component, embed, container, section etc. is, answer in plain language first (what it is, when to use it, its limits), using the tables in the references. Then offer, or just build, a small demo message so they can see it rendered. Keep explanations short; the preview does the teaching.

## Handling common edits

| User says | Do |
|---|---|
| change title / text / wording | edit that string in `payload`, rebuild |
| add or remove a field, role, section | add or remove the object; check the Checks tab for the 40-component or 25-field budget |
| "remove the colours" | delete `color` from embeds and `accent_color` from containers |
| make it an embed / components v2 | build a new payload of the other type from the same content; if the old one was already sent, plan to send a new message |
| add a button | use a link button (style 5, needs a URL); see the button notes in `references/components-v2.md` |

Defaults that serve the user well: no colours unless asked (neutral looks clean and avoids surprises), no interactive buttons or selects unless the user's bot handles them (they would fail when clicked), pings stay suppressed, and image URLs must be hosted `https://` links.

## Sending to Discord

Read `references/sending.md` first: it covers loading the tools, finding the right server, editing, and errors. Validate before sending (the build script does it), pass `message_id` to edit a message that was already sent, and save the returned message ID into `target` afterwards so later changes edit the same message.

Posting is visible to other people, so send only when the user has asked to (for example "send it in this channel id"). When they asked only to draft or preview, stop at the preview and offer to send.

## Files in this skill

- `references/message-types.md`: choosing a type, payload shapes
- `references/embeds.md`: embed fields and limits
- `references/components-v2.md`: component tree, limits, buttons, layout patterns
- `references/markdown.md`: Discord markdown, mentions, emoji, timestamps
- `references/sending.md`: MCP arguments, server resolution, editing, errors
- `scripts/validate.py`: structure and limit checks (`--json` for machine output)
- `scripts/build_preview.py`: validates and renders `preview.html`
- `assets/preview-template.html`: the Discord-style renderer used by the build script
