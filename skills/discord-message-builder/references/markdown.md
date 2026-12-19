# Discord markdown

Works in `content`, embed `description` and field `value`, and Components V2 text displays. The preview renders everything in this list.

| Syntax | Result |
|---|---|
| `**bold**` | bold |
| `*italic*` or `_italic_` | italic |
| `__underline__` | underline |
| `~~strike~~` | strikethrough |
| `\|\|spoiler\|\|` | hidden until clicked |
| `` `code` `` | inline code |
| ```` ```js ... ``` ```` | code block (language tag optional) |
| `> quote` and `>>> multi-line quote` | block quote |
| `# H1`, `## H2`, `### H3` | headers (line start only) |
| `-# small text` | subtext (line start only) |
| `- item`, `* item`, `1. item` | lists (indent two spaces to nest) |
| `[label](https://url)` | masked link (embed description/field values and V2 text, not titles) |

## Mentions, emoji and time

| Syntax | Renders as |
|---|---|
| `<@USER_ID>` | user mention |
| `<@&ROLE_ID>` | role mention |
| `<#CHANNEL_ID>` | channel link |
| `<:name:EMOJI_ID>` / `<a:name:EMOJI_ID>` | custom / animated emoji |
| `<t:UNIX>` or `<t:UNIX:STYLE>` | local time. Styles: `t` short time, `T` long time, `d` short date, `D` long date, `f` short date+time (default), `F` long date+time, `R` relative |

Unicode emoji (🛡️, ⚔️) are typed directly. In the preview, mention IDs show as generic pills because the preview cannot resolve names; real Discord shows the actual name.

## Escaping

Use a backslash to show a literal marker: `\*not italic\*`. Inside JSON strings, newlines are `\n` and quotes are `\"`.
