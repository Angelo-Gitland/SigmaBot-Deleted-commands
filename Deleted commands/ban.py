import discord
from discord import app_commands


@client.tree.command(name="ban", description="Ban a user.")
@app_commands.describe(
    user="User to ban.",
    reason="Reason to ban (Optional).",
    duration="Duration to hide message activities for this user (Optional)."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, user: discord.Member, reason: str = None, duration: str = None):
    if reason is None:
        reason = "No reason provided."
    display_duration = duration if duration else "No time provided"
    delete_seconds = parse_duration_to_seconds(duration) if duration else 0
    try:
        server_name = interaction.guild.name
        ban_embed = discord.Embed(
            title=f"You were banned from {server_name}!",
            description=(
                f"You were banned from {server_name}\n\n"
                f"{'<:Team:1549359667015057458>'} Banned by: {interaction.user}\n"
                f"{'<:Pen:1549363255376482375>'} Reason: {reason}\n"
                f"{'<:Clock:1549356784089829386>'} Duration: {display_duration}"
            ),
            color=0xD32F2F,
        )
        if interaction.guild.icon:
            ban_embed.set_thumbnail(url=interaction.guild.icon.url)
        await user.send(embed=ban_embed)
    except discord.Forbidden:
        pass
    try:
        await user.ban(delete_message_seconds=delete_seconds, reason=f"Banned by {interaction.user}: {reason}")
        await interaction.response.send_message(f"Successfully banned {user.mention}. Reason: {reason}")
    except discord.Forbidden:
        await interaction.response.send_message("I do not have permission to ban this user!", ephemeral=True)

@ban.error
async def ban_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
