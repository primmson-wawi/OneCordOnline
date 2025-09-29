from typing import Optional
import asyncio
import discord
from discord.ext import commands
from discord import ui, Interaction, PermissionOverwrite
from state import user_data, save_data, Player
from oco.poi import pois, LOCATION_ALIASES

CREATION_CHANNEL_ID = 1421697027745517578  # channel for main "Join" button

class ConfirmView(ui.View):
    def __init__(self, name: str, uid: int, temp_channel: discord.TextChannel):
        super().__init__(timeout=None)  # persistent
        self.name = name
        self.uid = uid
        self.temp_channel = temp_channel

    @ui.button(label="Confirm", style=discord.ButtonStyle.green, custom_id="confirm_button")
    async def confirm(self, interaction: Interaction, button: ui.Button):
        if interaction.user.id != self.uid:
            await interaction.response.send_message("This is not for you.", ephemeral=True)
            return

        if self.uid in user_data:
            await interaction.response.send_message("You already have a character!", ephemeral=True)
            return

        # ✅ Create the player only after confirmation
        start_location_key = LOCATION_ALIASES.get("foosha".lower(), "foosha_village")
        user_data[self.uid] = Player(
            discord_id=self.uid,           # store actual Discord ID
            name=self.name,
            location_key=start_location_key
        )
        save_data()

        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("Guild not found.", ephemeral=True)
            return

        start_channel_id = pois[start_location_key].channel_id
        start_channel = guild.get_channel(start_channel_id)
        member: Optional[discord.Member] = guild.get_member(interaction.user.id)

        if isinstance(start_channel, discord.TextChannel) and member:
            await start_channel.set_permissions(
                member, read_messages=True, send_messages=True
            )

        await interaction.response.send_message(
            f"✅ Character **{self.name}** created! You now have access to {pois[start_location_key].name}.",
            ephemeral=True
        )

        # Wait 5 seconds so player can read the final message
        await asyncio.sleep(5)
        await self.temp_channel.delete()

    @ui.button(label="Cancel", style=discord.ButtonStyle.red, custom_id="cancel_button")
    async def cancel(self, interaction: Interaction, button: ui.Button):
        if interaction.user.id != self.uid:
            await interaction.response.send_message("This is not for you.", ephemeral=True)
            return

        await interaction.response.send_message("❌ Character creation cancelled.", ephemeral=True)
        await self.temp_channel.delete()


class CreateButton(ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # persistent

    @ui.button(label="Join One Cord", style=discord.ButtonStyle.blurple, custom_id="create_character_button")
    async def create_character(self, interaction: Interaction, button: ui.Button):
        uid = interaction.user.id
        if uid in user_data:
            await interaction.response.send_message("You already have a character!", ephemeral=True)
            return

        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("Guild not found.", ephemeral=True)
            return

        overwrites = {
            guild.default_role: PermissionOverwrite(view_channel=False),
            guild.me: PermissionOverwrite(view_channel=True, send_messages=True),
            interaction.user: PermissionOverwrite(view_channel=True, send_messages=True),
        }

        temp_channel = await guild.create_text_channel(
            name=f"character-creation-{interaction.user.name}",
            overwrites=overwrites,
        )

        await interaction.response.send_message(
            f"A private channel {temp_channel.mention} has been created for character creation.",
            ephemeral=True
        )

        await temp_channel.send(
            f"Hello {interaction.user.mention}! Please type the name of your character here:"
        )

        def check(m):
            return m.author.id == uid and m.channel == temp_channel

        try:
            msg = await interaction.client.wait_for("message", check=check, timeout=120)
            name = msg.content.strip()
        except:
            await temp_channel.send("You took too long. Deleting channel...")
            await temp_channel.delete()
            return

        view = ConfirmView(name=name, uid=uid, temp_channel=temp_channel)
        await temp_channel.send(
            f"You entered the name: **{name}**. Confirm?",
            view=view
        )


class CreateCharacterCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Add persistent view on bot startup so button survives restarts
        bot.add_view(CreateButton())

    @commands.command()
    async def start(self, ctx):
        """Send the welcome embed with the create character button."""
        if ctx.channel.id != CREATION_CHANNEL_ID:
            await ctx.send("This command can only be used in the character creation channel.")
            return

        embed = discord.Embed(
            title="Welcome to the world of One Cord!",
            description=(
                "A vibrant planet awaits you with as many lands and seas as there are stars in the sky. "
                "Wealth, fame, power. Gol D. Roger, the late King of the Pirates, gathered this and "
                "everything else the world had to offer all in One Cord. But who will be the one to find it?"
            ),
            color=discord.Color.red()
        )
        embed.set_image(
            url="https://static.wikia.nocookie.net/onepiece/images/9/90/Dawn_Island_Infobox.png/revision/latest/scale-to-width-down/1000?cb=20250713070701"
        )

        view = CreateButton()
        await ctx.send(embed=embed, view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(CreateCharacterCog(bot))
