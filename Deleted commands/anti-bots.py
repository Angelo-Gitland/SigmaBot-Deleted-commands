import discord
from discord import app_commands


@client.tree.command(
    name="anti-bots",
    description="Setup & Enable anti-bots from this server.",
)
@app_commands.describe(
    punishment="Select a punishment/penalty (Default: kick).",
    logging_channel="Select a logging channel.",
)
@app_commands.choices(
    punishment=[
        app_commands.Choice(name="Kick (Default)", value="kick"),
        app_commands.Choice(name="Ban (Recommended)", value="ban"),
        app_commands.Choice(name="Timeout (Not recommended)", value="timeout"),
    ]
)
@app_commands.guild_only()
async def anti_bots(
    interaction: discord.Interaction,
    punishment: app_commands.Choice[str],
    logging_channel: discord.TextChannel = None,
):
    if not getattr(interaction.user.guild_permissions, "manage_guild", False):
        await interaction.response.send_message(
            "Only server managers can configure anti-bot protection.",
            ephemeral=True,
        )
        return
    if interaction.guild is None:
        await interaction.response.send_message(
            "This command can only be used in a server.",
            ephemeral=True,
        )
        return
    config = await load_anti_bots_config(interaction.guild.id)
    config["enabled"] = True
    config["punishment"] = punishment.value
    config["logging_channel_id"] = (
        logging_channel.id if logging_channel is not None else interaction.channel.id
    )
    config = await save_anti_bots_config(interaction.guild.id, config)
    await interaction.response.send_message(
        embed=anti_bots_panel_embed(
            interaction.guild,
            interaction.user,
            config,
        ),
        view=anti_bots_panel_view(config),
        allowed_mentions=discord.AllowedMentions.none(),
    )
