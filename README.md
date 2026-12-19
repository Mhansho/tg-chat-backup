# Telegram Chat Backup

A small service that backs up your private Telegram chats into **topics of a forum
supergroup** — one topic per person, so the archive reads like a chat list.

It uses Telegram's official **Business bot** feature (no userbot, no phone login):
you connect the bot to your account from Telegram's Automation menu and the bot
receives your private messages as `business_message` updates, then copies them
into the archive group.

## What it does

- Creates one topic per chat, named after the person
- First message of every topic: an identity card (name, @username, numeric id, bio, photo when available)
- After that: a copy of every message (text + media) with a direction label
- Edits are marked ✏️, deletions get a 🗑 note
- Duplicate display names are disambiguated with @username, then numeric id
- Never stores message content locally — only the chat/topic/message ids in SQLite

## Requirements

- A Telegram bot created in **@BotFather**, with **Secretary Mode** (formerly
  Business Mode) enabled: `/mybots` → your bot → *Bot Settings* → *Secretary Mode*
- The bot connected to your account: Telegram → Settings → Telegram Business →
  Chatbots (or *Automation*) → add your bot
- An archive **supergroup with Topics turned on**, and the bot added as **admin**
  with permission to create topics and post messages

## Setup

```bash
git clone https://github.com/Mhansho/tg-chat-backup
cd tg-chat-backup
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python setup.py
```

`setup.py` asks for the bot token, the archive group id and (optionally) your numeric
id, writes them to `.env`, and then verifies the token and the group with the Telegram
API — including whether Topics are on and whether the bot is an admin there.

Change any value later at any time:

```bash
python setup.py            # ask everything again (Enter keeps the current value)
python setup.py --show     # print the current values (token hidden)
python setup.py --check    # only re-test the token + group
```

## Run

```bash
python -m src.main --check   # verify config + bot + group, then exit
python -m src.main           # run the poller
```

Or with Docker:

```bash
docker compose up -d --build
```

On a PaaS (Railway, Fly, …) set `BOT_TOKEN` and `ARCHIVE_GROUP` as environment
variables instead of `.env`. Note that free tiers usually sleep; a permanent run
needs an always-on plan.

## Configuration

| Variable | Meaning |
|---|---|
| `BOT_TOKEN` | bot token from @BotFather |
| `ARCHIVE_GROUP` | numeric id of the forum supergroup, e.g. `-1001234567890` |
| `OWNER_ID` | your numeric Telegram id; `0` = accept all connected chats |
| `POLL_TIMEOUT` | long-poll timeout in seconds (default 50) |

`.env`, `backup.db` and any `*.session` files are ignored by git — keep them that way.

## Notes

- Media is re-sent by `file_id`, so the archive does not download and re-upload files.
- If the bot is removed from the archive group, messages keep polling but archiving
  fails until it is added back as admin.
- Everything runs as a single process; state lives in `backup.db` (SQLite).

## License

MIT
