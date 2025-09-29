import discord
from discord.ext import commands
from discord import ui, Interaction
from state import user_data, archive_player


class DeleteConfirmView(ui.View):
    """Confirmation view for character deletion."""

    def __init__(self, uid: int) -> None:
        super().__init__(timeout=60)  # temporary view, no persistence
        self.uid: int = uid

    @ui.button(label="Confirm Delete", style=discord.ButtonStyle.danger, custom_id="delete_confirm")
    async def confirm(
        self,
        interaction: Interaction,
        button: ui.Button
    ) -> None:
        if interaction.user.id != self.uid:
            await interaction.response.send_message("This is not for you.", ephemeral=True)
            return

        if self.uid not in user_data:
            await interaction.response.send_message("You don’t have a character to delete.", ephemeral=True)
            return

        # Move player data to archive and remove from active
        archive_player(self.uid)

        await interaction.response.send_message(
            "❌ Your character has been deleted and archived. You may create a new one anytime.",
            ephemeral=True
        )
        self.stop()

    @ui.button(label="Cancel", style=discord.ButtonStyle.secondary, custom_id="delete_cancel")
    async def cancel(
        self,
        interaction: Interaction,
        button: ui.Button
    ) -> None:
        if interaction.user.id != self.uid:
            await interaction.response.send_message("This is not for you.", ephemeral=True)
            return

        await interaction.response.send_message("Character deletion cancelled.", ephemeral=True)
        self.stop()


class DeleteCharacterCog(commands.Cog):
    """Cog for deleting a character."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.command(name="delete_character")
    async def delete_character(self, ctx: commands.Context) -> None:
        """Delete your current character."""
        uid = ctx.author.id
        if uid not in user_data:
            await ctx.send("You don’t have a character to delete.", delete_after=5)
            return

        view = DeleteConfirmView(uid)
        await ctx.send(
            f"{ctx.author.mention}, are you sure you want to **permanently delete** your character?",
            view=view
        )


async def setup(bot: commands.Bot) -> None:
    """Setup function required for loading the cog."""
    await bot.add_cog(DeleteCharacterCog(bot))
