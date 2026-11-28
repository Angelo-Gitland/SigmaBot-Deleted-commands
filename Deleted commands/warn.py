import discord
from discord import app_commands


@client.tree.command(name="warn", description="Warn a user.")
@app_commands.describe(user="User to warning.", reason="Reason for warning (Optional).")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(moderate_members=True)
async def warn(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    await interaction.response.defer(ephemeral=True)
    display_reason = reason if reason else "No reason provided!"
    try:
        dm_embed = discord.Embed(
            description=(
                f"**Reason:** {display_reason}\n"
                f"**Warned by:** {interaction.user.name} > {interaction.user.display_name}"
            ),
            color=0xFFCC00
        )
        dm_embed.title = f"You were warned in {interaction.guild.name}!"
        if interaction.guild.icon:
            dm_embed.set_thumbnail(url=interaction.guild.icon.url)
        try:
            await user.send(embed=dm_embed)
        except discord.Forbidden:
            pass
        await interaction.followup.send(f"Successfully warned {user.mention}. Reason: {display_reason}", ephemeral=True)
    except Exception:
        await interaction.followup.send(
            "I do not have permission to warn this user! Check my role and ensure my role is higher than this role!",
            ephemeral=True
        )

@warn.error
async def warn_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
