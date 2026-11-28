import discord
from discord import app_commands


@client.tree.command(name="trigger-create", description="Create a trigger messages.")
@app_commands.describe(
    trigger="Trigger message...",
    response="Bot response in message.",
    channel="Select the channel to set trigger (Optional)."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def trigger_create(
    interaction: discord.Interaction,
    trigger: str,
    response: str,
    channel: discord.TextChannel = None
):
    await interaction.response.defer(ephemeral=True)
    target_channel = channel or interaction.channel
    doc_ref = db.collection("triggers").document(str(target_channel.id))
    doc_ref.set({
        "trigger": trigger,
        "response": response
    })
    await interaction.followup.send(
        f"Trigger created successfully for {target_channel.mention}!",
        ephemeral=True
    )
