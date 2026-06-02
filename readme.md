# Discord Application and Leaderboard Bot

A simple Discord server bot that supports application submissions and point tracking.

## What the project does
- Posts a button in the welcome channel to open an application modal.
- Sends the completed application to the `📗анкети` channel and mentions the `Адмінка` role.
- Keeps a point table in a JSON file and allows pinning the leaderboard in a channel.

## Main commands
- `/setup-вступ` — post the guide with a button in the `📗вступ` channel.
- `/setup_leaderboard` — create a pinned message with the point table.
- `/leaderboard` — show the current leaderboard.
- `/points` — add points to a faction.

## Structure
- `discordbot.py` — main bot logic.
- `points.json` — stores faction points.
- `leaderboard_config.json` — stores the channel and message IDs for leaderboard updates.

## Setup
1. Install dependencies:
   - `discord.py`
   - `python-dotenv`
2. Create a `.env` file with the key:
   - `DISCORD_TOKEN=your_bot_token`
3. Run the bot:
   - `python discordbot.py`

## Notes
- Channels should be named `📗вступ` and `📗анкети`.
- The role for admin notifications should be named `Адмінка`.
- The bot uses a persistent `View` for the button, so the button remains active after restart.
