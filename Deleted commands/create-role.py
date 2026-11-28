import discord
from discord import app_commands
import re


class UserSelectView(discord.ui.View):
    def __init__(self, role: discord.Role):
        super().__init__(timeout=180)
        self.role = role

    @discord.ui.select(cls=discord.ui.UserSelect, placeholder="Select members to assign this role...", min_values=1, max_values=25)
    async def select_users(self, interaction: discord.Interaction, select: discord.ui.UserSelect):
        await interaction.response.defer()
        for member in select.values:
            if isinstance(member, discord.Member):
                try:
                    await member.add_roles(self.role)
                except discord.Forbidden:
                    await interaction.followup.send("I dont have permission to role this user.", ephemeral=True)
                    return
        await interaction.edit_original_response(content="Successfully granted selected users!", view=None)

class CreateRoleView(discord.ui.View):
    def __init__(self, role: discord.Role):
        super().__init__(timeout=180)
        self.role = role

    @discord.ui.button(label="users", style=discord.ButtonStyle.primary)
    async def users_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="Select the users you want to assign the role to:", view=UserSelectView(self.role))

@client.tree.command(name="create-role", description="Create a server role.")
@app_commands.describe(
    name="Role name (required).",
    color="Enter a valid hex color for this role (Optional)",
    permission="Select a permission for this role (Required)"
)
@app_commands.choices(permission=[
    app_commands.Choice(name="Cosmetic", value="Cosmetic"),
    app_commands.Choice(name="Member", value="Member"),
    app_commands.Choice(name="Moderator", value="Moderator"),
    app_commands.Choice(name="Manager", value="Manager")
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
@app_commands.checks.has_permissions(manage_roles=True)
async def create_role(interaction: discord.Interaction, name: str, permission: str, color: str = "#99aab5"):
    await interaction.response.defer(ephemeral=False)
    hex_match = re.match(r"^#?[0-9a-fA-F]{6}$", color.strip())
    if not hex_match:
        await interaction.followup.send("Invalid hex code, try like this example buddy: #99aab5")
        return
    cleaned_hex = color.strip().lstrip('#')
    discord_color = discord.Color(int(cleaned_hex, 16))
    perms = discord.Permissions.none()
    if permission == "Cosmetic":
        perms = discord.Permissions.none()
    elif permission == "Member":
        perms = discord.Permissions(send_messages=True, view_channel=True, read_message_history=True)
    elif permission == "Moderator":
        perms = discord.Permissions(kick_members=True, ban_members=True, moderate_members=True, manage_messages=True, view_channel=True)
    elif permission == "Manager":
        perms = discord.Permissions(administrator=True)
    try:
        role = await interaction.guild.create_role(name=name, color=discord_color, permissions=perms)
        await interaction.followup.send(
            f"Role {role.name} successfully created! Want to role a user quickly? Use the selection below. :)",
            view=CreateRoleView(role)
        )
    except discord.Forbidden:
        await interaction.followup.send("I dont have permission to role this user.")

@create_role.error
async def create_role_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        if interaction.response.is_done():
            await interaction.followup.send("You dont have permission to use this command lol.", ephemeral=True)
        else:
            await interaction.response.send_message("You dont have permission to use this command lol.", ephemeral=True)
