import discord
from discord import app_commands


@client.tree.command(
    name="anti-bots-toggle",
    description="Enable or Disable Anti-Bots.",
)
@app_commands.describe(
    toggle="Enable or Disable Anti-Bots from this server.",
)
@app_commands.choices(
    toggle=[
        app_commands.Choice(name="Enable", value="enable"),
        app_commands.Choice(name="Disable", value="disable"),
    ]
)
@app_commands.guild_only()
async def anti_bots_toggle(
    interaction: discord.Interaction,
    toggle: app_commands.Choice[str],
):
    if interaction.guild is None:
        await interaction.response.send_message(
            "This command can only be used in a server.",
            ephemeral=True,
        )
        return
    if not getattr(interaction.user.guild_permissions, "manage_guild", False):
        await interaction.response.send_message(
            "Only server managers can enable or disable anti-bot protection.",
            ephemeral=True,
        )
        return
    config = await load_anti_bots_config(interaction.guild.id)
    config["enabled"] = toggle.value == "enable"
    await save_anti_bots_config(interaction.guild.id, config)
    status = "Enabled" if config["enabled"] else "Disabled"
    await interaction.response.send_message(
        f"Successfully {status} anti-Bots!",
        ephemeral=True,
    )
