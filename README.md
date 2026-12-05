# ALEF TRADING BOT

## Files
- `bot.py`: Telegram bot source
- `requirements.txt`: Python dependencies

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Set environment variable `BOT_TOKEN` to the token from BotFather.
3. Keep the bot as an administrator in channel `@aleftr` so it can check membership.
4. Run: `python bot.py`

The bot checks channel membership before showing and using its features.
Never share your bot token publicly.

Risk and P/L calculators are educational utilities, not financial advice.
The P/L calculator currently illustrates a long (buy) position and excludes fees,
leverage, and position size.
