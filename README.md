<div align="center">

<img src="./assets/discord-logo.png" alt="Discord Plugin Logo" width="84" height="84" />

# Discord Plugin for AI Agents

**Manage Discord servers, channels, roles, permissions, and rich messages directly from ChatGPT, Claude, or Gemini — just by chatting.**

[![Version](https://img.shields.io/badge/version-0.1.3-5865F2?style=flat-square)](./plugin.json)
[![Transport](https://img.shields.io/badge/MCP-Streamable%20HTTP-5865F2?style=flat-square)](./mcp.json)
[![Auth](https://img.shields.io/badge/auth-OAuth%202.0-success?style=flat-square)](#authentication)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](./LICENSE)
[![Provider](https://img.shields.io/badge/by-TickAp-2b2d31?style=flat-square)](https://tickap.com)

</div>

---

Connect your favorite AI assistant to your Discord server in under a minute. Instead of clicking through server settings, role menus, and message builders, you can ask questions, check permissions, create channels, and draft polished announcements in plain English.

---

## Quick Setup Guide

### Before You Start

1. **[Invite the Discord bot to your server](https://discord.com/oauth2/authorize?client_id=1505967458266255400)** (you'll need permission to add bots to that server).
2. Make sure both the bot and your Discord account have the permissions needed for the actions you want to take (for example, `send_messages` / `manage_messages` for posting, and `view_channel` / `read_message_history` for reading).

### Connect Your AI Client

Copy this link and add it as a custom MCP server in your AI app:

```text
https://discordmcp.tickap.com
```

### ChatGPT

1. Open **Settings → Connectors / Plugins** *(menu labels may vary by plan)* and add a custom MCP server.
2. Paste `https://discordmcp.tickap.com` and choose **OAuth** for authentication.
3. Sign in when prompted and approve access.

> *Codex CLI:* Add `[mcp_servers.discord]` (`url = "https://discordmcp.tickap.com"`, `auth = "oauth"`) to `~/.codex/config.toml` and run `codex mcp login discord`.

### Claude

1. Open **Settings → Connectors → Add custom connector** *(menu labels may vary by plan)*.
2. Paste `https://discordmcp.tickap.com`, select **Streamable HTTP** and **OAuth**.
3. Click **Connect** and complete the sign-in prompt.

> *Claude Code CLI:* Run `claude mcp add --transport http discord https://discordmcp.tickap.com` and then `claude mcp login discord`.

### Gemini (CLI)

The steps below are for **Gemini CLI** (not the Gemini web or mobile app). Add the server to `~/.gemini/settings.json` (use `httpUrl`, not `url`):

```json
{
  "mcpServers": {
    "discord": {
      "httpUrl": "https://discordmcp.tickap.com",
      "oauth": { "scopes": ["identify", "guilds"] }
    }
  }
}
```

Then run `/mcp auth discord` inside Gemini CLI to sign in.

### Other MCP Clients

Use [`mcp.json`](./mcp.json) (`type: "streamable-http"`, `url: "https://discordmcp.tickap.com"`) with OAuth 2.0 Bearer authentication.

---

## What You Can Do

No bots to code, no JSON to write by hand. Once connected, you can handle everyday Discord tasks in conversation:

- **See the big picture fast:** List every server you manage along with member/channel counts, settings, and what permissions the bot has.
- **Keep channels organized:** Browse your full category and channel layout, inspect topics, slowmode, NSFW settings, or active threads, and create new channels in the right category.
- **Audit roles safely:** Review your server's role hierarchy and spot sensitive permissions on any role without accidentally changing anything.
- **Debug "Why can't they post here?" —** Check a role or member's exact permissions in a channel—clearly separating explicit overwrites from inherited rules.
- **Draft and send polished messages:** Write plain announcements, classic embed cards, or modern **Components V2** layouts (headed sections, dividers, galleries, and link buttons) — with safe defaults that keep accidental `@everyone` pings off. *(Connecting via MCP URL alone includes payload validation with `preview_only`; visual `preview.html` mockups come from the bundled [`discord-message-builder`](./skills/discord-message-builder/SKILL.md) skill when loaded as a plugin or run locally.)*
- **Update existing posts:** Fetch and edit messages previously sent by the bot without retyping everything.

### Try Asking

- *"Show me the Discord servers I can manage and the bot's permissions."*
- *"Show me the channel layout in My Server, then inspect `#general` and summarize its settings."*
- *"Check the Moderator role in My Server — does it have any sensitive permissions?"*
- *"Can members with the Reviewer role send messages in `#review-general`? Explain why."*
- *"Create a text channel named `announcements-draft` under the Info category."*
- *"Draft a clean welcome guide with three sections and a link button to our docs, and show me how it looks before sending."*
- *"Fetch message `<MESSAGE_ID>` from `#rules`, shorten the intro, and update it in place."*

### What's Not Supported

- Searching or reading **Direct Messages (DMs)** (`get_message` needs an accessible channel and exact message ID).
- Creating or scheduling **Discord Scheduled Events**.
- Creating **Discord invite links** (use Discord's built-in invite menu).

---

## Technical Details

### What's Included

| Component | Path | Purpose |
| --- | --- | --- |
| Agent Plugins Manifest | [`plugin.json`](./plugin.json) | Standard Agent Plugins 1.0.0 manifest with OpenAI metadata & review cases |
| Codex Plugin Manifest | [`.codex-plugin/plugin.json`](./.codex-plugin/plugin.json) | OpenAI Codex manifest referencing `./skills/` and `./.mcp.json` |
| MCP Config | [`mcp.json`](./mcp.json), [`.mcp.json`](./.mcp.json) | Remote `streamable-http` MCP endpoint pointing to `https://discordmcp.tickap.com` |
| Message Builder Skill | [`skills/discord-message-builder/`](./skills/discord-message-builder/SKILL.md) | Skill, references, validator, and HTML preview builder for simple, embed, and Components V2 messages |
| Assets | [`assets/discord-logo.png`](./assets/discord-logo.png) | Plugin icon |

### Authentication

The MCP server uses **OAuth 2.0 Bearer authentication** over HTTPS (`streamable-http`):

- **MCP Endpoint:** `https://discordmcp.tickap.com`
- **Transport:** `streamable-http`
- **Authorization Server:** `https://discordmcp.tickap.com/`
- **Protected Resource Metadata:** `https://discordmcp.tickap.com/.well-known/oauth-protected-resource`
- **Supported Scopes:** `identify`, `guilds`
- **Token Method:** `Authorization: Bearer <token>` header

> **Note:** The table below documents the 7 MCP tools referenced in this repository. Additional tools or available actions may vary depending on the live MCP server version and the Discord permissions granted to your account and bot.

### Documented MCP Tools

The tables below list the **7 tools documented in this repository** ([`plugin.json`](./plugin.json) and [`sending.md`](./skills/discord-message-builder/references/sending.md)).

#### Server, Channels, Roles & Permissions

| Tool | Description | Key Parameters | Permissions / Notes |
| --- | --- | --- | --- |
| `get_server_info` | Lists accessible Discord servers and summarizes server health, counts, settings, gateway/bot standing, and bot permissions. | `guild_id` *(optional — omit to list all accessible servers)* | Useful first call to resolve the right `guild_id`. |
| `get_channels` | Retrieves a server's category/channel tree, or inspects one channel's settings (type, topic, slowmode, NSFW state, active threads). | `guild_id`, `channel` *(optional — omit to list tree)* | Accepts channel ID or name. |
| `get_roles` | Displays the role hierarchy, or inspects a specific role's position, member count, bot-manageable status, enabled permissions, and sensitive permissions. | `guild_id`, `role` *(optional — omit to list hierarchy)* | Read-only inspection. |
| `get_channel_permissions` | Checks explicit permission overwrites and effective calculated permissions (`allow`, `deny`, inherited) for a target in a channel. | `guild_id`, `channel`, `target` | Distinguishes explicit overwrites from effective result. |
| `create_channel` | Creates a new channel (for example, a text channel) in a server, optionally inside a category with a topic. | `name`, `channel_type`, `category`, `guild_id`, `topic` | Requires bot and user permission to create channels. |

#### Messages

| Tool | Description | Key Parameters | Permissions / Notes |
| --- | --- | --- | --- |
| `get_message` | Fetches a specific message by channel and exact message ID. Returns `author` (including `is_bot`), `content`, `embeds`, `components`, and `edited_at`. | `channel`, `message_id`, `guild_id` | Requires `view_channel` and `read_message_history`. |
| `send_message` | Posts a new message or edits an existing bot-authored message. Supports simple text, embeds, and Components V2 (auto-detected). | `channel` *(required)*, `guild_id` *(required if in multiple servers)*, `content`, `embeds`, `components`, `message_id`, `reply_to_message_id`, `allow_mentions`, `username`, `avatar_url`, `preview_only` | User needs `manage_messages`; bot needs `send_messages`. Webhook overrides (`username`/`avatar_url`) require `manage_webhooks`. |

#### `send_message` Parameters Detail

| Argument | Description |
| --- | --- |
| `channel` | Target channel ID or name *(required)*. |
| `guild_id` | Server ID. Required when your account can manage more than one server. |
| `content` | Plain/Markdown text (max 2,000 chars). **Not allowed with Components V2.** |
| `embeds` | Array of up to 10 Discord embed objects. |
| `components` | Array of Discord component objects. Components V2 (`IS_COMPONENTS_V2`, flag `32768`) is detected automatically. |
| `message_id` | When provided, **edits** that existing message in place (must be authored by the bot; full payload replacement). |
| `reply_to_message_id` | Replies to a specific message ID. |
| `allow_mentions` | Defaults to `false` (suppresses user, role, and `@everyone` pings). Set `true` only when you intentionally want to notify people. |
| `username`, `avatar_url` | Optional webhook identity overrides *(requires bot `manage_webhooks`)*. |
| `preview_only` | When `true`, validates the payload without posting to Discord. |

### Bundled Skill: `discord-message-builder`

This repository also includes the [`discord-message-builder`](./skills/discord-message-builder/SKILL.md) skill for designing, validating, visually previewing (`preview.html`), revising, and sending rich Discord messages.

> **URL-only MCP vs. bundled skill:** Connecting only via `https://discordmcp.tickap.com` gives you direct Discord MCP tools (including `send_message` with `preview_only: true` to validate without posting). To get the HTML preview workflow and local Python scripts below, load this repository's skill/plugin files or run the scripts locally.

#### Supported Message Types

| Type | Best For | Payload Key(s) | Key Limits |
| --- | --- | --- | --- |
| **Simple** | Short announcements or replies | `content` | 2,000 chars |
| **Embed** | Classic titled card with fields, thumbnail, image, footer | `embeds` (+ optional `content`) | Up to 10 embeds, 25 fields/embed, 6,000 total chars across all embeds |
| **Components V2** | Modern modular layouts: containers, sections, dividers, galleries, buttons | `components` **only** | 40 total nested components, 4,000 total chars across Text Displays |

> Components V2 cannot be combined with `content` or `embeds`. If you switch an already-sent message between classic (simple/embed) and Components V2, post a new message instead of editing it in place.

#### Workflow

Every designed message uses `message.json` as its single source of truth:

```mermaid
flowchart LR
    A["Write or edit<br/>discord-messages/&lt;slug&gt;/message.json"] --> B["Run build_preview.py<br/>(validate + clean)"]
    B --> C["Open preview.html<br/>(Message / JSON / Checks tabs)"]
    C -->|Revise| A
    C -->|Approved| D["Call send_message<br/>(save returned message_id)"]
```

#### Local Preview & Validation Scripts

Both scripts use Python 3's standard library (Playwright is only needed for optional `--png` screenshots):

```bash
# Validate message.json and generate preview.html next to it
python skills/discord-message-builder/scripts/build_preview.py discord-messages/<slug>/message.json

# Write preview to a custom path
python skills/discord-message-builder/scripts/build_preview.py discord-messages/<slug>/message.json -o out.html

# Also capture a PNG screenshot (optional; requires playwright + chromium)
python skills/discord-message-builder/scripts/build_preview.py discord-messages/<slug>/message.json --png shot.png --width 900

# Run validation checks only (supports --json for machine-readable output)
python skills/discord-message-builder/scripts/validate.py discord-messages/<slug>/message.json --json
```

`build_preview.py` also strips empty keys and Discord-returned numeric component `id`s in place so `message.json` stays clean and ready to send.

#### `message.json` Structure

```json
{
  "preview": { "username": "Server Bot", "avatar_url": null, "timestamp": null },
  "target":  { "guild_id": null, "channel": null, "message_id": null },
  "payload": { "components": [] }
}
```

- `preview`: Display-only bot name, avatar, and timestamp for `preview.html` (never sent to Discord).
- `target`: Populated after sending so follow-up edits update the same Discord message.
- `payload`: Exact JSON passed to `send_message`.

#### Safe Defaults

- **Neutral styling by default:** Omits `color` / `accent_color` unless requested.
- **No silent broken buttons:** Prefers **link buttons** (style `5`) over interactive buttons/selects, since MCP-sent messages do not include an interaction handler.
- **Pings suppressed:** `allow_mentions` stays `false` unless you explicitly ask to ping users or roles.
- **Hosted images only:** Image URLs must be hosted `https://` links (the MCP does not send file attachments).

#### Skill Reference Docs

- [`SKILL.md`](./skills/discord-message-builder/SKILL.md) — full skill workflow
- [`references/message-types.md`](./skills/discord-message-builder/references/message-types.md) — choosing simple vs. embed vs. Components V2
- [`references/embeds.md`](./skills/discord-message-builder/references/embeds.md) — embed schema and character limits
- [`references/components-v2.md`](./skills/discord-message-builder/references/components-v2.md) — component types, budgeting, buttons, and layout patterns
- [`references/markdown.md`](./skills/discord-message-builder/references/markdown.md) — Discord Markdown, mentions, custom emoji, and timestamps
- [`references/sending.md`](./skills/discord-message-builder/references/sending.md) — `send_message` / `get_message` flow, guild resolution, and error handling

### Troubleshooting

| Issue | What to Do |
| --- | --- |
| `401 Unauthorized` / OAuth prompt fails | Re-run your client's OAuth login (`codex mcp login discord`, `claude mcp login discord`, or `/mcp auth discord` in Gemini CLI) and verify your account has access to the server. |
| `"Please specify 'guild_id'"` | Your account can access multiple servers. Ask the assistant to run `get_server_info` with no `guild_id` to list them. |
| `"Channel ... not found in server"` | The channel belongs to a different `guild_id`. Call `get_channels` against the right server ID (or pass the exact channel ID). |
| Permission denied sending or editing | Confirm **your Discord account** has `manage_messages`, the **bot** has `send_messages`, and (for edits) that the target message was originally authored by the bot. |
| Payload rejected | Run `validate.py` on `message.json`, fix every reported error (component count, character limits, or mixing `content`/`embeds` with Components V2), and retry. |
| Gemini CLI `AbortError: SSE stream disconnected` | Make sure `~/.gemini/settings.json` uses `"httpUrl"` (Streamable HTTP) instead of `"url"` (SSE). |

---

## Links & Support

- **Developer:** [TickAp](https://tickap.com) (`admin@tickap.com`)
- **Support:** [tickap.com/event/aboutus](https://tickap.com/event/aboutus)
- **Privacy Policy:** [tickap.com/event/privacy-policy](https://tickap.com/event/privacy-policy)
- **Terms of Service:** [tickap.com/event/terms-and-conditions](https://tickap.com/event/terms-and-conditions)

---

## License

This repository's plugin manifests, skill files, and scripts are released under the [MIT License](./LICENSE). This license does not cover third-party trademarks (such as Discord's name or logo) or the hosted MCP server backend at `discordmcp.tickap.com`.
