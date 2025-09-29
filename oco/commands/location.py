from typing import Optional
from discord.ext import commands
from oco.poi import pois
from state import user_data, Player

class LocationCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="location")
    async def location(self, ctx):
        """Show the player's current location and available exits."""
        uid = ctx.author.id
        player: Optional[Player] = user_data.get(uid)

        if player is None or not player.location_key:
            await ctx.send("You are nowhere right now. Use `!move <location>` to start.")
            return

        loc = pois.get(player.location_key)
        if not loc:
            await ctx.send("⚠️ Your location is invalid.")
            return

        msg = f"You are in **{loc.name}**.\n{loc.description}"
        if loc.exits:
            exit_names = [pois[exit].name for exit in loc.exits if exit in pois]
            msg += f"\n\n**Exits:** {', '.join(exit_names)}"
        else:
            msg += "\n\nThere are no exits from here."

        await ctx.send(msg)


async def setup(bot: commands.Bot):
    await bot.add_cog(LocationCog(bot))
