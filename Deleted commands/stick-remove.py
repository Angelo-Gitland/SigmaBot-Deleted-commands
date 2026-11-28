import discord
from discord import app_commands
import asyncio
import sys


async def delete_sticky_record(channel_id):
    async with sticky_storage_lock:
        removed = sticky_records.pop(str(channel_id), None)
        if removed is None:
            return True
        try:
            await asyncio.to_thread(_write_sticky_records)
        except OSError as error:
            sticky_records[str(channel_id)] = removed
            print(f"[sticky] could not update local storage: {error}", file=sys.stderr, flush=True)
            return False
    return True

@client.tree.command(name="stick-remove", description="Remove stick message from a specific channel.")
@app_commands.describe(
    channel="Select a channel where stick messages will be deleted."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def stick_remove(
    interaction: discord.Interaction,
    channel: discord.TextChannel
):
    await interaction.response.defer(ephemeral=True)
    data = await read_sticky_record(channel.id)
    if not data:
        await interaction.followup.send(
            f"No sticky message found in {channel.mention}!",
            ephemeral=True
        )
        return
    last_message_id = data.get("last_message_id", None)
    if last_message_id:
        try:
            old_msg = await channel.fetch_message(int(last_message_id))
            await old_msg.delete()
        except (discord.NotFound, discord.Forbidden):
            pass
    deleted = await delete_sticky_record(channel.id)
    if not deleted:
        await interaction.followup.send("The sticky message could not be removed from local storage. Please try again.", ephemeral=True)
        return
    sticky_counters.pop(channel.id, None)
    await interaction.followup.send(
        f"Sticky message removed from {channel.mention}!",
        ephemeral=True
    )

@stick_remove.error
async def stick_remove_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
