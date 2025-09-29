# oco/commands/move.py
from discord.ext import commands
from discord import PermissionOverwrite
from oco.poi import pois, LOCATION_ALIASES
from state import user_data, save_data, Player

class MoveCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command()
    async def move(self, ctx, destination: str):
        """Move the player to a new location using full key or alias (case-insensitive)."""
        uid = ctx.author.id
        member = ctx.author  # discord.Member

        # Must have a character already
        if uid not in user_data:
            await ctx.send("❌ You don’t have a character yet! Please create one first.")
            return

        player: Player = user_data[uid]

        # Validate current location
        if not player.location_key or player.location_key not in pois:
            await ctx.send("⚠️ Your current location is not recognized. Contact an admin.")
            return

        current_poi = pois[player.location_key]

        # Convert user input to lowercase for alias matching
        dest_key = LOCATION_ALIASES.get(destination.lower(), destination.lower())

        # Destination must exist
        if dest_key not in pois:
            await ctx.send(f"⚠️ That location does not exist.")
            return

        # Destination must be an exit from current location
        if dest_key not in current_poi.exits:
            await ctx.send(f"❌ You cannot move to **{dest_key}** from **{current_poi.name}**.")
            return

        # Avoid moving to the same location
        if dest_key == player.location_key:
            await ctx.send("⚠️ You're already here.")
            return

        dest_poi = pois[dest_key]

        # --- Remove old channel permissions ---
        old_channel = ctx.guild.get_channel(current_poi.channel_id)
        if old_channel:
            await old_channel.set_permissions(member, overwrite=None)

        # --- Grant permissions to the new channel ---
        new_channel = ctx.guild.get_channel(dest_poi.channel_id)
        if new_channel is None:
            # Rollback old permissions if new channel missing
            if old_channel:
                await old_channel.set_permissions(member, overwrite=PermissionOverwrite(view_channel=True, send_messages=True))
            await ctx.send("⚠️ Destination channel not found on this server. Move cancelled.")
            return

        await new_channel.set_permissions(member, overwrite=PermissionOverwrite(view_channel=True, send_messages=True))

        # --- Update player state ---
        player.location_key = dest_key
        save_data()

#        await ctx.send(f"✅ You moved to **{dest_poi.name}**.")

async def setup(bot: commands.Bot):
    await bot.add_cog(MoveCog(bot))
