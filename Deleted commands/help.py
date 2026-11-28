import discord
from discord import app_commands


DEOBF_DEFAULT_HELP_MESSAGE = (
    "SigmaBot - Is the most advanced discord bot! For Utility, fun, "
    "moderations, tools, and many more! We focus on user experiences and "
    "we fix bugs at the right time!\n\n"
    "**Why use sigmaBot?**\n"
    "*SigmaBot can perform many tasks like fetching, decoding, bypassing, "
    "and more!*"
)

@client.tree.command(name="help", description="Get commands list and informations.")
@terms_required
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Introducing SigmaBot",
        description=DEOBF_DEFAULT_HELP_MESSAGE,
        color=0x000000
    )
    view = HelpView()
    await interaction.response.send_message(embed=embed, view=view)
