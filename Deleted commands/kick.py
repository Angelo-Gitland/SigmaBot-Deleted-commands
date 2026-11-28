import discord
from discord import app_commands


@client.tree.command(name="kick", description="kick a user")
@app_commands.describe(
    user="Select a members to kick.",
    reason="Reason to kick (Optional).",
    duration="Duration shown in the notification (Optional).",
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(kick_members=True)
async def kick(
    interaction: discord.Interaction,
    user: discord.Member,
    reason: str = None,
    duration: str = None,
):
    if reason is None:
        reason = "No reason provided"
    display_duration = duration or "Permanent"
    try:
        server_name = interaction.guild.name
        kick_embed = discord.Embed(
            title=f"You were kicked out from {server_name}!",
            description=(
                f"You were kicked out from {server_name}\n\n"
                f"{'<:Team:1549359667015057458>'} Kicked by: {interaction.user}\n"
                f"{'<:Pen:1549363255376482375>'} Reason: {reason}\n"
                f"{'<:Clock:1549356784089829386>'} Duration: {display_duration}"
            ),
            color=0xD32F2F,
        )
        if interaction.guild.icon:
            kick_embed.set_thumbnail(url=interaction.guild.icon.url)
        await user.send(embed=kick_embed)
    except discord.Forbidden:
        pass
    try:
        await user.kick(reason=f"Kicked by {interaction.user}: {reason}")
        await interaction.response.send_message(f"Successfully kicked {user.mention}. Reason: {reason}")
    except discord.Forbidden:
        await interaction.response.send_message("I do not have permissions to kick this user!", ephemeral=True)

@kick.error
async def kick_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
