import discord
from discord import app_commands
from _shared_helpers import *


class EditTicketPanelModal(discord.ui.Modal, title="Edit Ticket Panel"):
    panel_name = discord.ui.TextInput(
        label="Name",
        placeholder="Edit the ticket panel name.",
        style=discord.TextStyle.short,
        required=True
    )
    panel_desc = discord.ui.TextInput(
        label="Description",
        placeholder="Edit the ticket panel description.",
        style=discord.TextStyle.short,
        required=True
    )

    def __init__(self, channel_id: int, message_id: int):
        super().__init__()
        self.channel_id = channel_id
        self.message_id = message_id

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        channel = guild.get_channel(self.channel_id)
        if not channel:
            await interaction.followup.send("Could not find the ticket panel channel!", ephemeral=True)
            return
        try:
            old_message = await channel.fetch_message(self.message_id)
            await old_message.delete()
        except (discord.NotFound, discord.Forbidden):
            pass
        new_embed = discord.Embed(
            title=self.panel_name.value,
            description=self.panel_desc.value,
            color=0xFFE135
        )
        if guild.icon:
            new_embed.set_thumbnail(url=guild.icon.url)
        new_embed.set_footer(text="Powered by SigmaBot")
        new_message = await channel.send(embed=new_embed, view=CreateTicketView())
        doc_ref = db.collection("ticket_panels").document(str(guild.id))
        doc_ref.set({
            "channel_id": str(channel.id),
            "message_id": str(new_message.id),
            "name": self.panel_name.value,
            "desc": self.panel_desc.value
        })
        await interaction.followup.send("Ticket panel updated successfully!", ephemeral=True)

@client.tree.command(name="edt-ticket-panel", description="Edit the ticket panel.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_channels=True)
async def edt_ticket_panel(interaction: discord.Interaction):
    doc_ref = db.collection("ticket_panels").document(str(interaction.guild.id))
    doc = doc_ref.get()
    if not doc.exists:
        await interaction.response.send_message("No ticket panel found for this server!", ephemeral=True)
        return
    data = doc.to_dict()
    channel_id = int(data.get("channel_id", 0))
    message_id = int(data.get("message_id", 0))
    modal = EditTicketPanelModal(channel_id=channel_id, message_id=message_id)
    await interaction.response.send_modal(modal)

@edt_ticket_panel.error
async def edt_ticket_panel_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
