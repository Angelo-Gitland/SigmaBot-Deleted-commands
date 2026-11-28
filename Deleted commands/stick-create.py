import discord
from discord import app_commands
import asyncio
from contextlib import suppress


@client.tree.command(name="stick-create", description="Create a sticky message on the channel.")
@app_commands.describe(
    channel="Select a channel where to add sticky message.",
    message="Set sticky message.",
    duration="Number of messages to trigger sticky (Optional, default is 1)."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def stick_create(
    interaction: discord.Interaction,
    channel: discord.TextChannel,
    message: str,
    duration: int = 1
):
    await interaction.response.defer(ephemeral=True)
    if duration < 1:
        duration = STICKY_DEFAULT_DURATION
    sticky_text = format_sticky_message(message)
    if len(sticky_text) > 2000:
        await interaction.followup.send(
            "The sticky message is too long. Keep the message under 1978 characters.",
            ephemeral=True
        )
        return
    lock = sticky_locks.setdefault(channel.id, asyncio.Lock())
    try:
        async with lock:
            sent_message = await channel.send(sticky_text)
            saved = await save_sticky_record(channel.id, {
                "guild_id": str(interaction.guild.id),
                "message": message,
                "duration": duration,
                "enabled": True,
                "last_message_id": str(sent_message.id),
                "message_count": 0
            })
            if not saved:
                with suppress(discord.HTTPException, discord.NotFound, discord.Forbidden):
                    await sent_message.delete()
                await interaction.followup.send(
                    "The sticky message could not be saved locally, so it was not enabled.",
                    ephemeral=True
                )
                return
            sticky_counters[channel.id] = 0
    except (discord.Forbidden, discord.HTTPException):
        await interaction.followup.send("I could not create the sticky message. Check my permissions in that channel.", ephemeral=True)
        return
    except Exception as error:
        print(f"[sticky-create] {error}")
        await interaction.followup.send("The sticky message could not be saved. Please try again.", ephemeral=True)
        return
    await interaction.followup.send(
        f"Sticky message set in {channel.mention}!\n"
        f"**Message:** {message}\n"
        f"**Trigger every:** {duration} message(s)",
        ephemeral=True
    )

@stick_create.error
async def stick_create_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
