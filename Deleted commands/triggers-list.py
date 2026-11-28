import discord
from discord import app_commands


@client.tree.command(name="triggers-list", description="Get the list of triggers.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
async def triggers_list(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    docs = db.collection("triggers").stream()
    entries = []
    for doc in docs:
        channel_id = int(doc.id)
        channel = interaction.guild.get_channel(channel_id)
        if channel:
            entries.append(f"- #{channel.name}")
    if not entries:
        await interaction.followup.send("No active triggers found in this server!", ephemeral=True)
        return
    embed = discord.Embed(
        title="Triggers List",
        description="\n".join(entries),
        color=0x5865F2
    )
    await interaction.followup.send(embed=embed, ephemeral=True)
