import discord
from discord import app_commands
from _shared_helpers import *


@client.tree.command(name="ticket-panel", description="Create a ticket panel.")
@app_commands.describe(
    name="Give the ticket panel a name.",
    desc="Description of the ticket panel.",
    channel="Select a channel where panel will send.",
    category="Select a category where tickets channels will be located."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_channels=True)
async def ticket_panel(
    interaction: discord.Interaction,
    name: str,
    desc: str,
    channel: discord.TextChannel,
    category: discord.CategoryChannel = None
):
    await interaction.response.defer(ephemeral=True)
    embed = discord.Embed(
        title=name,
        description=desc,
        color=0xFFE135
    )
    if interaction.guild.icon:
        embed.set_thumbnail(url=interaction.guild.icon.url)
    embed.set_footer(text="Powered by SigmaBot")
    try:
        panel_message = await channel.send(embed=embed, view=CreateTicketView())
        doc_ref = db.collection("ticket_panels").document(str(interaction.guild.id))
        doc_ref.set({
            "channel_id": str(channel.id),
            "message_id": str(panel_message.id),
            "name": name,
            "desc": desc,
            "category_id": str(category.id) if category else None
        })
        await interaction.followup.send(
            f"Ticket panel created successfully in {channel.mention}!",
            ephemeral=True
        )
    except discord.Forbidden:
        await interaction.followup.send(
            "Buddy, give me permission to send messages or embed in the channel!",
            ephemeral=True
        )
    except Exception as e:
        await interaction.followup.send(
            f"An error occurred: {e}",
            ephemeral=True
        )

@ticket_panel.error
async def ticket_panel_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You do not have permission to use this command!", ephemeral=True)
