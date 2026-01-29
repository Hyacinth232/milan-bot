Discord bot automatically rotates channel visibility based on a daily schedule.

Feel free to adjust the 6 hour task loop to be shorter (you can check every minute for example).

### Prereqs

- Python
- Discord bot token
- Discord server ID
- Channel IDs for channels to rotate

### Local Development

1. Clone the repo and install dependencies
  - Clone repo:
    ```bash
    git clone <repo-url>
    cd <repo>
    ```

  - Run `which python` to make sure you're happy with the version
  - Make `.venv` and install dependencies
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

2. Configure the bot
  - Copy `env.example` to `.env`:
    ```bash
    cp env.example .env
    ```
  - Add your Discord bot token to `.env` (from [Discord Developer Portal](https://discord.com/developers/applications)):
    ```
    BOT_TOKEN=your_bot_token_here
    ```
  - Update `setup.json` with your server and channel IDs:
    ```json
    {
        "server_id": 1234567890123456789,
        "channels_to_rotate": ["Channel1", "Channel2", "Channel3", etc],
        "channel_names_to_ids": {
            "Channel1": 9876543210987654321,
            "Channel2": 1111111111111111111,
            "Channel3": 1234567890123456789
            etc
        }
    }
    ```

3. Run the bot
    ```bash
    python main.py
    ```

### Heroku Deployment

1. Create a Heroku app
  - Go to [Heroku Dashboard](https://dashboard.heroku.com/)
  - Click "New" -> "Create new app"
  - In the app's "Deploy" tab, connect your GitHub repo

2. Add environment variables
  - Go to the app -> Settings tab
  - Click Reveal Config Vars
  - Add a new config var:
    - Key: `BOT_TOKEN`
    - Value: your-bot-token-here

3. Enable the worker dyno
  - Go to the Resources tab
  - Find the `worker` process type
  - Click the pencil icon -> toggle it on

4. Deploy your app
