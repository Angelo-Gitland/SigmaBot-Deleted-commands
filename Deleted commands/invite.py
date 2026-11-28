import discord
from discord import app_commands


@client.tree.command(name="invite", description="Invite bot to your server!")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def invite(interaction: discord.Interaction):
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="Invite Bot", url="https://discord.com/oauth2/authorize?client_id=1508136617251176579&permissions=9521875909879&integration_type=0&scope=bot+applications.commands"))
    await interaction.response.send_message("Invite bot to your server now! Click the buttons below!", view=view)
