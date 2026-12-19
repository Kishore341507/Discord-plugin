# Sending and editing through the Discord MCP

The Discord MCP exposes `send_message`. Its tools are usually deferred, so load their schemas first with ToolSearch, e.g. `select:mcp__Discord__send_message,mcp__Discord__get_message,mcp__Discord__get_channels,mcp__Discord__get_server_info`.

## send_message arguments

| Argument | Meaning |
|---|---|
| `channel` | Channel ID or name (required) |
| `guild_id` | Server ID. Required when the account is in more than one server |
| `content` | Simple text (not allowed with Components V2) |
| `embeds` | List of embed objects |
| `components` | List of component objects (Components V2 is detected automatically) |
| `message_id` | Set it to **edit** an existing message authored by the bot |
| `reply_to_message_id` | Reply to a message |
| `allow_mentions` | Default false, which suppresses all pings. Set true only if the user wants people notified |
| `username`, `avatar_url` | Webhook identity; needs bot `manage_webhooks` |
| `preview_only` | true validates the payload without posting |

The tool needs the user to have `manage_messages` in the channel, and the bot needs `send_messages`.

## Finding the right server

1. If the user gave a channel ID and `send_message` answers "Please specify 'guild_id'", call `get_server_info` with no arguments to list the servers.
2. Servers can share a name. Call `get_channels(channel=<id>, guild_id=<each server id>)` until one returns the channel; the others return "not found". Use that guild.
3. Tell the user the channel name and server you resolved, so a wrong guess is easy to catch.

## Send flow

1. Make sure `message.json` is up to date and `validate.py` passes with no errors.
2. Show the user the latest preview (see SKILL.md) and get a clear go-ahead if they have not already asked to send. A user who said "send it to <channel>" has already given it.
3. Resolve `guild_id` and the channel as above.
4. Call `send_message` with `channel`, `guild_id`, and the payload fields (`content`, `embeds`, `components`) exactly as in `message.json` under `payload`. Pass only the keys that are present.
5. On success the result includes `message_id`. Save it, plus `guild_id` and `channel`, into `message.json` under `target`, then rebuild the preview.
6. Reply with one line: where it was posted and the message ID. Do not paste the payload.

## Reading a message (get_message)

Arguments: `channel`, `message_id`, `guild_id`. It returns `author` (including `is_bot`), `content`, `embeds`, `components` and `edited_at`. The shape matches what you send, plus a numeric `id` on every component and an empty `content` on Components V2 messages; `build_preview.py` removes those. It needs view_channel and read_message_history.

## Editing a sent message

When `target.message_id` exists and the user asks for a change:
1. Edit `message.json`, validate, rebuild the preview.
2. Call `send_message` with the same `channel`, `guild_id`, the full updated payload, and `message_id`. An edit replaces the whole message, so always send the complete payload.
3. The bot can only edit messages it sent itself. If the edit is rejected, offer to post a new message instead.
4. If the user switched the message type (simple/embed to Components V2 or back), send a new message instead of editing.

## Errors you may meet

| Error | What to do |
|---|---|
| "Please specify 'guild_id'" | Resolve the server as above |
| "Channel ... not found in server" | Try the other server ID |
| Permission errors | Tell the user which permission is missing (`send_messages` for the bot, `manage_messages` for them) |
| Payload rejected | Run `validate.py`, fix what it reports, retry. Do not retry the identical payload |
