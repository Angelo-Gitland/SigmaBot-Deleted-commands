import discord
from discord import app_commands


@client.tree.command(name="auto-role", description="Automatically give the role to a user when join.")
@app_commands.describe(role="Role to give to new members.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_roles=True)
async def auto_role(interaction: discord.Interaction, role: discord.Role):
    await interaction.response.defer(ephemeral=True)
    me = interaction.guild.me if interaction.guild else None
    if me is None or not me.guild_permissions.manage_roles or role >= me.top_role:
        await interaction.followup.send("I don't have permission to perform this command, check my permissions pls :<", ephemeral=True)
        return
    try:
        db.collection("autorole").document(str(interaction.guild.id)).set({
            "role_id": str(role.id),
            "set_by": str(interaction.user.id),
        })
    except Exception as e:
        print(f"[auto-role set] {e}")
        await interaction.followup.send("I don't have permission to perform this command, check my permissions pls :<", ephemeral=True)
        return
    await interaction.followup.send(f"Successfully setup! New users will automatically given the {role.mention}!", ephemeral=True)

@auto_role.error
async def auto_role_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        if not interaction.response.is_done():
            await interaction.response.send_message("Lol, u don't have permission to use this command.", ephemeral=True)
        else:
            await interaction.followup.send("Lol, u don't have permission to use this command.", ephemeral=True)
    elif isinstance(error, app_commands.BotMissingPermissions):
        if not interaction.response.is_done():
            await interaction.response.send_message("I don't have permission to perform this command, check my permissions pls :<", ephemeral=True)
        else:
            await interaction.followup.send("I don't have permission to perform this command, check my permissions pls :<", ephemeral=True)
