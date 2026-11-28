# SigmaBot - Deleted Commands

Source code of commands that were removed from SigmaBot. Each command lives in its own file, so you can copy only what you need into your own Discord bot.

> These files are written for [discord.py](https://github.com/Rapptz/discord.py) slash commands (`app_commands`). They are **not** a full bot on their own.

## Folder layout

```
Deleted commands/
├── _shared_helpers.py      # code used by more than one command
├── .env.example            # names of the keys the commands read
├── afk.py
├── anti-bots.py
├── beautify-image.py
└── ...                     # one file per command
```

## Commands

| Group | Commands |
|---|---|
| Moderation | `ban`, `kick`, `timeout`, `warn`, `slowmode`, `create-role`, `auto-role`, `anti-bots`, `anti-bots-toggle`, `alt-track` |
| Tickets and messages | `ticket-panel`, `edt-ticket-panel`, `stick-create`, `stick-remove`, `stick-list`, `trigger-create`, `trigger-remove`, `triggers-list` |
| Tools | `beautify-image`, `code-converter`, `mp4-to-gif`, `unzip`, `shorten-url`, `web-screenshot`, `translate`, `wikipedia-search` |
| Paste services | `pastebin`, `pastefy` |
| Roblox | `roblox-avatar`, `roblox-decal-create`, `browse-script` |
| Utility | `afk`, `avatar`, `invite`, `help`, `cctv-camera` |

## Requirements

- Python 3.10 or newer
- A Discord bot token and an application with the `applications.commands` scope

```bash
pip install discord.py aiohttp requests python-dotenv Pillow python-docx odfpy reportlab wikipedia zstandard curl_cffi
```

## Setup

1. Copy the command file(s) you want into your bot project.
2. If a file starts with `from _shared_helpers import *`, copy `_shared_helpers.py` too.
3. Copy `.env.example` to `.env` and fill in only the keys for the commands you use:

| Variable | Used by |
|---|---|
| `STABILITY_API_KEY` | `beautify-image` |
| `SCREENSHOT_API_KEY` | `web-screenshot` |
| `ROBLOX_OPEN_CLOUD_API_KEY` | `roblox-decal-create` |
| `ROBLOX_CREATOR_ID` | `roblox-decal-create` |
| `ROBLOX_CREATOR_TYPE` | `roblox-decal-create` (`user` or `group`) |

4. Make sure your bot defines the objects these commands expect, such as `client` (your bot) and `db` (your database, if the command stores data).
5. Sync your commands, then restart the bot.

> Never commit your `.env` file or put keys in the code. Add `.env` to your `.gitignore`.

## Custom emojis

Some files use custom emoji codes like `<:Clock:123456789012345678>`. These belong to the original bot's server and **will not show for you**. To fix it:

1. Upload your own emojis in your server (Server Settings, then Emoji).
2. Type `\:Clock:` in chat to get the full code of each emoji.
3. Replace the old code in the file with yours, or delete it.

The commands still run if you skip this, but the emoji spots show plain text.

## Getting API keys

- **Roblox Open Cloud:** [Creator Dashboard, API Keys](https://create.roblox.com/docs/cloud/auth/api-keys). Create a key with the Assets API and write access.
- **Stability AI:** [platform.stability.ai](https://platform.stability.ai/)
- **ScreenshotMachine:** [screenshotmachine.com](https://screenshotmachine.com/)

## Notes

- Comments were removed from the source.
- Some commands depend on helper functions from the original bot. If you get a `NameError`, that helper is missing from your project.
- Use these at your own risk. Test in a private server before using them in a public one.

## License

This project is licensed under the MIT License. You are free to use, copy and modify the code, as long as you keep the copyright notice.

## Credits

Made by **LLH Lua Land**. Feel free to open an issue if something doesn't work.

Discord Support: discord.gg/Zame2JAGDr
