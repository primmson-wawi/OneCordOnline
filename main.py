import os
from typing import cast
from dotenv import load_dotenv
import discord
from discord.ext import commands
from state import load_data

load_dotenv()
TOKEN = cast(str, os.getenv("DISCORD_TOKEN"))
if not TOKEN:
    raise ValueError("Token not found in .env")

# Intents for members and messages
intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # required for setting permissions

class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=".",
            intents=intents,
            case_insensitive=True  # <-- all commands are now case-insensitive
        )

    async def setup_hook(self):
        load_data()  # load player data

        # Load all cogs in oco folder (ignoring non-cogs)
        cog_files = [
            "create_character",
            "commands.delete_character",
            "commands.move",
            "commands.location"
        ]
        for cog in cog_files:
            try:
                await self.load_extension(f"oco.{cog}")
                print(f"✅ Loaded oco.{cog}")
            except Exception as e:
                print(f"❌ Failed to load oco.{cog}: {e}")

        # Add persistent views for buttons (so they survive restarts)
        from oco.create_character import CreateButton
        self.add_view(CreateButton())  # persistent view added on bot startup

bot = MyBot()

@bot.event
async def on_ready():
    print(f"Bot is ready. Logged in as {bot.user}")

# Example simple command
@bot.command()
async def hello(ctx):
    await ctx.send("Hello! I am a bot.")

bot.run(TOKEN)