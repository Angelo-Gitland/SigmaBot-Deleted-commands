import discord
from discord import app_commands
from datetime import timedelta, datetime


@client.tree.command(name="afk", description="Set your status as afk.")
@app_commands.describe(reason="Why are you going to set your status afk? (Optional)")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
async def afk(interaction: discord.Interaction, reason: str = None):
    if reason is None or reason.strip() == "":
        reason = "No reason provided."
    user_id = str(interaction.user.id)
    afk_users[user_id] = {
        "reason": reason,
        "time": datetime.now()
    }
    embed = discord.Embed(
        title="AFK",
        description=f"{interaction.user.mention} You are now afk!",
        color=0xFFA500
    )
    embed.add_field(name="Reason", value=reason, inline=False)
    embed.set_footer(text=f"ID: {interaction.user.id}")
    await interaction.response.send_message(embed=embed)
