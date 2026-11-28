import discord
from discord import app_commands


@client.tree.command(name="avatar", description="Get user avatar.")
@app_commands.describe(user="Select a user to get profile picture or avatar.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def avatar(interaction: discord.Interaction, user: discord.Member):
    await interaction.response.defer(ephemeral=True)
    embed = discord.Embed(
        title=f"{user.name}'s Avatar",
        color=0x5865F2
    )
    embed.set_image(url=user.display_avatar.url)
    await interaction.followup.send(embed=embed, ephemeral=True)
