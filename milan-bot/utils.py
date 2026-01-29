import logging

import discord

logger = logging.getLogger(__name__)


async def get_or_fetch_server(bot: discord.Client, server_id: int) -> discord.Guild | None:
    """Get server from cache, or fetch if not found."""
    server = bot.get_guild(server_id)
    if not server:
        try:
            server = await bot.fetch_guild(server_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException) as e:
            logger.error("Failed to fetch server {}: {}".format(server_id, e))
            return None
    return server


async def get_or_fetch_channel(server: discord.Guild, chan_id: int) -> discord.abc.GuildChannel | discord.Thread | None:
    """Get channel from cache, or fetch if not found."""
    channel = server.get_channel(chan_id)
    if not channel:
        try:
            channel = await server.fetch_channel(chan_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException) as e:
            logger.error("Failed to fetch channel {}: {}".format(chan_id, e))
            return None
    return channel
