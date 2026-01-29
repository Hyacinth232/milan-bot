"""Discord bot for rotating channel visibility based on a schedule."""
import logging
from datetime import datetime, timezone

import discord
from discord.ext import commands, tasks

from config import settings
from utils import get_or_fetch_channel, get_or_fetch_server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
bot.remove_command("help")


@bot.event
async def on_ready():
    """Initialize bot on startup."""
    logger.info("Bot {} (ID: {}) started".format(bot.user, bot.user.id))
    logger.info("Connected to {} server(s)".format(len(bot.guilds)))
    
    guild = discord.Object(id=settings.server_id)

    try:
        bot.tree.clear_commands(guild=guild)
        await bot.tree.sync(guild=guild)
    except Exception as e:
        logger.error(f"Failed to sync commands: {e}")

    if not rotate_channels.is_running():
        rotate_channels.start()
        logger.info("Channel rotation task started")


@tasks.loop(hours=6)
async def rotate_channels():
    """Periodic task to rotate channel permissions based on elapsed days."""
    server = await get_or_fetch_server(bot, settings.server_id)
    if server is None:
        logger.error("Server {} not found".format(settings.server_id))
        return

    elapsed_days = (datetime.now(timezone.utc) - settings.start_date).days
    
    count = len(settings.channels_to_rotate)
    if count == 0:
        logger.error("No channels configured to rotate")
        return

    
    today_chan_name = settings.channels_to_rotate[elapsed_days % count]
    tomorrow_chan_name = settings.channels_to_rotate[(elapsed_days + 1) % count]
    
    logger.info(
        "Rotating channels: today={}, tomorrow={} ".format(today_chan_name, tomorrow_chan_name) +
        "(day {} of {})".format(elapsed_days % count + 1, count)
    )
    
    for chan_name in settings.channels_to_rotate:
        chan_id = settings.channel_names_to_ids.get(chan_name)
        if chan_id is None:
            logger.warning("No channel ID found for {}".format(chan_name))
            continue
            
        chan = await get_or_fetch_channel(server, chan_id)
        if chan is None:
            logger.warning("Channel {} (ID: {}) not found".format(chan_name, chan_id))
            continue
        
        try:
            overwrite = discord.PermissionOverwrite()
            overwrite.create_public_threads = False
            overwrite.create_private_threads = False
            
            is_visible = chan_name in (today_chan_name, tomorrow_chan_name)
            overwrite.view_channel = is_visible
                
            await chan.set_permissions(server.default_role, overwrite=overwrite)
            logger.debug("Updated permissions for {}".format(chan_name))
            
        except (discord.Forbidden, discord.HTTPException, discord.NotFound) as e:
            logger.error("Failed to update {}: {}".format(chan_name, e))
        except Exception as e:
            logger.exception("Unexpected error updating {}: {}".format(chan_name, e))


@rotate_channels.before_loop
async def before_rotate_channels():
    """Wait until bot is ready before starting task."""
    await bot.wait_until_ready()


@rotate_channels.error
async def rotate_channels_error(error: Exception):
    """Handle errors in the rotation task."""
    logger.exception("Error in rotate_channels task: {}".format(error))
            
            
bot.run(settings.bot_token)