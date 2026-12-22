# 🤖 Twitch Multilang Bot

An asynchronous, customizable Twitch chat bot built with Python and `twitchio`. Features real-time language switching (`RU` / `EN`), smart anti-slur auto-moderation, bilingual social commands, stream category management, and activity-based chat reminders.

## ✨ Features
- **Multi-language Support**: Switch bot responses on the fly between Russian and English via `!lang ru` or `!lang en`.
- **Smart Auto-Moderation**: Automatically deletes messages containing banned words (including leetspeak/character substitution bypasses).
- **Stream Control**: Change the Twitch stream game/category directly from chat (`!game <name>` / `!игра <название>`).
- **Bilingual Social Commands**: Supports both English and Russian command aliases with moderator multiplier support (e.g., `!discord 3`).
- **Activity Reminders**: Sends periodic reminders only when the chat is active.

## 🚀 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/steveoffz/PyTwitchManager
   cd PyTwitchManager
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the bot:**
   Rename `config.example.json` to `config.json` and fill in your Twitch OAuth tokens, channel name, and social links.

4. **Run:**
   Launch `start.bat` on Windows or run via terminal:
   ```bash
   python bot.py
   ```

## 🛠 Commands

| Command (EN / RU) | Access | Description |
| :--- | :--- | :--- |
| `!lang <ru/en>` | Mods / Streamer | Switch bot language and save to config |
| `!game` / `!игра` `<name>` | Mods / Streamer | Change current Twitch game category |
| `!discord` / `!дс` | Everyone | Display Discord invite link |
| `!steam` / `!стим` | Everyone | Display Steam profile link |
| `!youtube` / `!ютуб` | Everyone | Display YouTube channel link |
| `!roblox` / `!роблокс` | Everyone | Display Roblox profile link |
