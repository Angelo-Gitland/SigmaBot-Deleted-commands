import discord
from discord import app_commands
from datetime import timedelta, datetime


class AltActionView(discord.ui.View):
    def __init__(self, target: discord.Member, alt_accounts: list):
        super().__init__(timeout=180)
        self.target = target
        self.alt_accounts = alt_accounts
    @discord.ui.button(label="Ban", style=discord.ButtonStyle.danger, emoji="")
    async def ban_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.ban_members:
            await interaction.response.send_message("Lol, u don't have permission to use this command.", ephemeral=True)
            return
        modal = AltBanModal(self.target, self.alt_accounts)
        await interaction.response.send_modal(modal)
    @discord.ui.button(label="Warn", style=discord.ButtonStyle.secondary, emoji="")
    async def warn_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.moderate_members:
            await interaction.response.send_message("Lol, u don't have permission to use this command.", ephemeral=True)
            return
        modal = AltWarnModal(self.target, self.alt_accounts)
        await interaction.response.send_modal(modal)

class AltBanModal(discord.ui.Modal, title="Ban Alt Account"):
    reason = discord.ui.TextInput(
        label="Reason",
        placeholder="Reason for ban.",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=500
    )
    def __init__(self, target: discord.Member, alt_accounts: list):
        super().__init__()
        self.target = target
        self.alt_accounts = alt_accounts
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            await self.target.ban(reason=f"Banned by {interaction.user}: {self.reason.value}")
            await interaction.followup.send(f"Successfully banned {self.target.mention}.", ephemeral=False)
        except Exception as e:
            await interaction.followup.send(f"Failed to ban: {str(e)}", ephemeral=True)

class AltWarnModal(discord.ui.Modal, title="Warn Alt Account"):
    reason = discord.ui.TextInput(
        label="Reason",
        placeholder="Reason for warn.",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=500
    )
    def __init__(self, target: discord.Member, alt_accounts: list):
        super().__init__()
        self.target = target
        self.alt_accounts = alt_accounts
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            embed = discord.Embed(
                title=f"You were warned in {interaction.guild.name}",
                description=f"**Reason:** {self.reason.value}\n**Warned by:** {interaction.user.mention}",
                color=0xFFCC00
            )
            await self.target.send(embed=embed)
            await interaction.followup.send(f"Successfully warned {self.target.mention}.", ephemeral=False)
        except Exception as e:
            await interaction.followup.send(f"Failed to warn: {str(e)}", ephemeral=True)

@client.tree.command(name="alt-track", description="Get or track the user alt account from this server.")
@app_commands.describe(user="Select a victim.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True)
async def alt_track(interaction: discord.Interaction, user: discord.Member):
    if not interaction.user.guild_permissions.moderate_members and not interaction.user.guild_permissions.kick_members and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Lol, u don't have permission to use this command.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=False)
    guild = interaction.guild
    members = guild.members
    target = user
    alt_accounts = []
    reasons_list = []
    join_time = target.joined_at
    target_display = target.display_name.lower()
    target_name = target.name.lower()
    target_avatar = str(target.display_avatar.url) if target.display_avatar else None
    target_status = str(target.status) if target.status else None
    target_activity = str(target.activity) if target.activity else None
    if join_time:
        join_window_start = join_time - timedelta(minutes=10)
        join_window_end = join_time + timedelta(minutes=10)
    else:
        join_window_start = None
        join_window_end = None
    for member in members:
        if member.id == target.id or member.bot:
            continue
        score = 0
        reasons = []
        member_join_time = member.joined_at
        if member_join_time and join_window_start and join_window_end:
            if join_window_start <= member_join_time <= join_window_end:
                score += 3
                reasons.append("Joined within 10 minutes of target")
        if target_display and member.display_name:
            if target_display == member.display_name.lower():
                score += 2
                reasons.append("Same display name")
            elif target_display in member.display_name.lower() or member.display_name.lower() in target_display:
                score += 1
                reasons.append("Similar display name")
        if target_name and member.name:
            if target_name == member.name.lower():
                score += 2
                reasons.append("Same username")
            elif target_name in member.name.lower() or member.name.lower() in target_name:
                score += 1
                reasons.append("Similar username")
        if target_avatar and member.display_avatar:
            target_avatar_str = str(target.display_avatar.url) if target.display_avatar else None
            member_avatar_str = str(member.display_avatar.url) if member.display_avatar else None
            if target_avatar_str and member_avatar_str and target_avatar_str == member_avatar_str:
                score += 2
                reasons.append("Same avatar")
        if target_status and member.status:
            if target_status == str(member.status):
                score += 1
                reasons.append("Same status")
        if target_activity and member.activity:
            if target_activity == str(member.activity):
                score += 1
                reasons.append("Same activity")
        if score >= 3:
            alt_accounts.append(member)
            reasons_list.append(f"{member.mention} - {', '.join(reasons)}")
    if not alt_accounts:
        await interaction.followup.send("No alt account found from this user.")
        return
    account_list = ""
    for i, member in enumerate(alt_accounts):
        account_list += f"- {member.display_name} > {member.mention}\n"
    embed = discord.Embed(
        title=f"{target.display_name} Alt Account Was Found",
        description=f"{target.mention} has a possible alt account connected to this server",
        color=0x000000
    )
    embed.add_field(name="Accounts Tracked", value=account_list, inline=False)
    if reasons_list:
        embed.add_field(name="Reasons", value="\n".join(reasons_list[:5]), inline=False)
    embed.set_footer(text="Powered By SigmaBot")
    view = AltActionView(target, alt_accounts)
    await interaction.followup.send(embed=embed, view=view)
