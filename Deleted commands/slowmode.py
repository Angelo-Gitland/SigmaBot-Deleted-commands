from typing import Optional, Union
import discord
from discord import app_commands
import re


SLOWMODE_MAX_SECONDS = 21600

SLOWMODE_TOKEN_PATTERN = re.compile(r"(\d+)([smh])")

SLOWMODE_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600}

def parse_slowmode_duration(value):
    text = re.sub(r"\s+", "", str(value or "").lower())
    if not text:
        return None
    if text.isdigit():
        return int(text)
    position = 0
    total = 0
    for match in SLOWMODE_TOKEN_PATTERN.finditer(text):
        if match.start() != position:
            return None
        total += int(match.group(1)) * SLOWMODE_UNIT_SECONDS[match.group(2)]
        position = match.end()
    if position == 0 or position != len(text):
        return None
    return total

def format_slowmode_duration(seconds):
    seconds = int(seconds)
    if seconds <= 0:
        return "off"
    parts = []
    for unit_name, unit_seconds in (("hour", 3600), ("minute", 60), ("second", 1)):
        amount, seconds = divmod(seconds, unit_seconds)
        if amount:
            parts.append(f"{amount} {unit_name}{'s' if amount != 1 else ''}")
    return " ".join(parts)

def slowmode_failed_embed(user):
    limit_label = format_slowmode_duration(SLOWMODE_MAX_SECONDS)
    embed = discord.Embed(
        title=f"{deobf_emoji('fail')} Slowmode Failed to Change!",
        description=(
            f"{user.mention}, I cannot change the channel slowmode for some reasons.\n\n"
            "**Possible Reason:**\n"
            f"- You set above {limit_label} slowmode duration, but the maximum is only {limit_label}.\n"
            "- Bot missing permissions.\n"
            "- Can't reach the channel.\n\n"
            "If you need any helps, please contact bot owner."
        ),
        color=0x8B0000,
    )
    embed.set_footer(text="SigmaBot V7 | Slowmode Change Failed!")
    return embed

@client.tree.command(
    name="slowmode",
    description="Change the slowmode duration from a channel.",
)
@app_commands.describe(
    duration="Set the duration of slowmode in a channel (e.g, 5s, 3m, 10h)",
    channel="Select the channel where slowmode will be set (Optional).",
)
@app_commands.allowed_installs(guilds=True, users=False)
@app_commands.allowed_contexts(guilds=True)
@app_commands.default_permissions(manage_channels=True)
async def slowmode(
    interaction: discord.Interaction,
    duration: str,
    channel: Optional[Union[discord.TextChannel, discord.Thread]] = None,
):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    target = channel
    if target is None:
        target = interaction.channel
        if guild is not None and not isinstance(
            target, (discord.TextChannel, discord.Thread)
        ):
            target = guild.get_channel_or_thread(interaction.channel_id)
    seconds = parse_slowmode_duration(duration)
    if seconds is None:
        await interaction.followup.send(
            f"{interaction.user.mention}, invalid duration. Use a format like 5s, 3m, or 2h.",
            ephemeral=True,
        )
        return
    if guild is None or not isinstance(target, (discord.TextChannel, discord.Thread)):
        await interaction.followup.send(
            embed=slowmode_failed_embed(interaction.user),
            ephemeral=True,
        )
        return
    member_permissions = target.permissions_for(interaction.user)
    allowed = (
        member_permissions.manage_threads
        if isinstance(target, discord.Thread)
        else member_permissions.manage_channels
    )
    if not allowed:
        await interaction.followup.send(
            f"{interaction.user.mention}, you need the Manage Channels permission to change slowmode.",
            ephemeral=True,
        )
        return
    if seconds > SLOWMODE_MAX_SECONDS:
        await interaction.followup.send(
            embed=slowmode_failed_embed(interaction.user),
            ephemeral=True,
        )
        return
    try:
        await target.edit(
            slowmode_delay=seconds,
            reason=f"Slowmode changed by {interaction.user} using SigmaBot",
        )
    except (discord.Forbidden, discord.NotFound, discord.HTTPException):
        await interaction.followup.send(
            embed=slowmode_failed_embed(interaction.user),
            ephemeral=True,
        )
        return
    embed = discord.Embed(
        title=f"{deobf_emoji('check')} Slowmode Successfully Changed!",
        description=(
            f"{interaction.user.mention}, The slowmode in {target.mention} "
            f"was changed successfully to {format_slowmode_duration(seconds)}!"
        ),
        color=0x006400,
    )
    embed.set_footer(text="SigmaBot V7 | Slowmode Change Success!")
    await interaction.followup.send(embed=embed, ephemeral=True)
