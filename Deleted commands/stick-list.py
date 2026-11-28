import discord
from discord import app_commands


@client.tree.command(name="stick-list", description="Get the list of channels with stick messages.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def stick_list(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    entries = []
    for channel_id_text, data in sticky_records.items():
        if not isinstance(data, dict):
            continue
        try:
            channel_id = int(channel_id_text)
        except (TypeError, ValueError):
            continue
        if data.get("guild_id") and str(data["guild_id"]) != str(interaction.guild.id):
            continue
        channel = interaction.guild.get_channel(channel_id)
        if channel:
            entries.append(f"- #{channel.name} | Id: {channel_id}")
    if not entries:
        await interaction.followup.send(
            "No sticky messages found in this server!",
            ephemeral=True
        )
        return
    embed = discord.Embed(
        title="Sticky Messages List",
        description="\n".join(entries),
        color=0x5865F2
    )
    embed.set_footer(text=f"Total: {len(entries)} sticky channel(s)")
    await interaction.followup.send(embed=embed, ephemeral=True)

@stick_list.error
async def stick_list_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
