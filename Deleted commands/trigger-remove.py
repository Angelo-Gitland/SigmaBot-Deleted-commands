import discord
from discord import app_commands


@client.tree.command(name="trigger-remove", description="Remove trigger from the channel.")
@app_commands.describe(
    channel="Channel to remove trigger.",
    remove_all="Delete all triggers in the channels."
)
@app_commands.choices(remove_all=[
    app_commands.Choice(name="Confirm", value="Confirm"),
    app_commands.Choice(name="Cancel", value="Cancel")
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def trigger_remove(
    interaction: discord.Interaction,
    channel: discord.TextChannel,
    remove_all: app_commands.Choice[str] = None
):
    await interaction.response.defer(ephemeral=True)
    doc_ref = db.collection("triggers").document(str(channel.id))
    doc = doc_ref.get()
    if not doc.exists:
        await interaction.followup.send("No triggers found in this channel.", ephemeral=True)
        return
    if remove_all and remove_all.value == "Cancel":
        await interaction.followup.send("Deletion cancelled.", ephemeral=True)
        return
    doc_ref.delete()
    await interaction.followup.send("Triggers deletion success!", ephemeral=True)
