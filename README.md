# 🦖 Paper Radar

**Get a daily Telegram message with new research papers** from authors you follow, journals you select, and topics you care about. Paper Radar uses OpenAlex (and optionally bioRxiv), removes duplicate papers, and links to the publications.

You can create your own copy and customize it **without installing Python or keeping your computer on**.

## Set up your own Paper Radar

### 1. Copy the project to your GitHub

1. Sign in to [GitHub](https://github.com).
2. Open this Paper Radar repository, give it a like! 
3. If you see **Use this template → Create a new repository**, click it. Otherwise, download **Code → Download ZIP**, create a new GitHub repository, and upload the extracted project files, including `.github/workflows/`.
4. Name your repository (for example, `my-paper-radar`) and create it. Keep the default branch named `main`.

> Each user needs their **own repository and credentials**. Do not copy someone else's API tokens or secrets.

### 2. Choose your papers

In your new repository, open **`config.yaml` → Edit (pencil icon)**. Customize:

- **`authors`**: names and [OpenAlex author IDs](https://openalex.org/authors) (e.g. `A5104045098`).
- **`journals`**: names and [OpenAlex source IDs](https://openalex.org/sources) (e.g. `S2764926557`).
- **`topics`**: a paper must contain **at least one primary AND one secondary keyword** in its title or abstract.
- **`biorxiv.enabled`**: `true` to include relevant preprints, or `false` to disable.
- **`weather.enabled`**: set to `false` unless you want weather in the Markdown report; if enabled, update the location, coordinates, and timezone.
- **`lookback_days`**: how many recent days to search when running locally.

Commit your changes. The example authors and topics are just starting points—replace them with your own.

### 3. Create a Telegram bot

1. In Telegram, open [@BotFather](https://t.me/BotFather), send `/newbot`, and follow the instructions.
2. Copy the **bot token** given by BotFather (keep it private).
3. Open your new bot and send `/start`.
4. To find your **chat ID**, open `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` in your own browser and look for `message → chat → id`. Replace `<YOUR_BOT_TOKEN>` with your real token **locally**, never in a public document. If no message appears, send another message to the bot and refresh. (If you have previously configured a webhook for this bot, `getUpdates` will not work until that webhook is removed.)

### 4. Add GitHub secrets

In **your new repository**, open **Settings → Secrets and variables → Actions → New repository secret**. Add:

| Secret name | Value |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Your bot token from BotFather |
| `TELEGRAM_CHAT_ID` | Your personal Telegram chat ID |
| `OPENALEX_API_KEY` | Your API key from [OpenAlex](https://openalex.org/) (account Settings → API key) |

**Never paste these values into `config.yaml`, Python files, or a commit.**

### 5. Set the daily delivery time

Open **`.github/workflows/paper-radar.yml`** and edit the `schedule` section:

```yaml
schedule:
  - cron: "30 08 * * *"
    timezone: "Europe/London"
```

This means **08:30 every day in London**. Change the time and timezone to suit you. Also change `TIMEZONE = ZoneInfo("Europe/London")` in **`src/telegram.py`** so the message date uses your local timezone. Commit both edits.

### 6. Run your first test

1. Open **Actions → Paper Radar** in your repository. Enable workflows if GitHub prompts you.
2. Click **Run workflow → Branch: main → Run workflow**.
3. Check the run logs and your Telegram chat for your first report. The manual-run form also lets you choose how many days to search.

✅ Your Paper Radar should now run daily automatically. GitHub scheduled runs can sometimes be delayed, so check the **Actions** tab if a message does not arrive.

## Optional: Run it from Telegram

The commands `/run` and `/run 7` require an **additional Cloudflare Worker**, GitHub fine-grained token, and Telegram webhook. They are **not included in the basic GitHub-only setup**. You can use **Actions → Run workflow** for manual runs without Cloudflare.

## Run locally (optional)

```bash
python -m pip install -r requirements.txt
python run.py --days 7
```

Local runs also need the relevant environment variables for API access and Telegram delivery. Reports are saved to `output/papers.csv` and `output/latest_papers.md`.

**Data sources:** [OpenAlex](https://openalex.org/), [bioRxiv](https://www.biorxiv.org/), [Europe PMC](https://europepmc.org/). Paper selection is based on explicit authors, journals, and keyword rules—not AI scoring.
