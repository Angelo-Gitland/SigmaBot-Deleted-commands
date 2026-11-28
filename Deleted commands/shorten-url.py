import discord
from discord import app_commands
import json
from datetime import timedelta, datetime
import aiohttp
import time


@client.tree.command(
    name="shorten-url",
    description="Shorten a long link/url.",
)
@app_commands.describe(url="Place a valid link that you want to shorten.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def shorten_url(interaction: discord.Interaction, url: str):
    started_at = time.monotonic()
    original_url = str(url or "").strip()
    if not valid_http_url(original_url):
        embed = discord.Embed(
            title=f"{deobf_emoji('fail')} Url Shorten Failed!",
            description=(
                f"{interaction.user.mention}, Your provided url wasn't "
                "shortened! 😭\n\n"
                f"**{SIGMA_EMOJIS['Inspect']} Output:**\n"
                "```output\nInvalid URL: provide a valid HTTP or HTTPS link.\n```\n\n"
                "Your link wasn't shortened due to an error."
            ),
            color=0x8B0000,
        )
        embed.set_footer(text="SigmaBot V7 | Url Shorter Tool")
        await interaction.response.send_message(
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        return
    await interaction.response.defer(thinking=True, ephemeral=False)
    debug_output = ""
    try:
        timeout = aiohttp.ClientTimeout(total=20, connect=10)
        form = aiohttp.FormData()
        form.add_field("link", original_url)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                "https://lnk.ua/api/v1/link/create",
                data=form,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bearer public",
                },
            ) as response:
                debug_output = await response.text()
                if response.status >= 400:
                    try:
                        error_data = json.loads(debug_output)
                    except (TypeError, json.JSONDecodeError):
                        error_data = {}
                    error_message = (
                        error_data.get("message")
                        if isinstance(error_data, dict)
                        else None
                    )
                    raise RuntimeError(
                        str(error_message or debug_output.strip())
                        or f"HTTP {response.status} {response.reason}"
                    )
                try:
                    response_data = json.loads(debug_output)
                except (TypeError, json.JSONDecodeError) as error:
                    raise ValueError(
                        f"lnk.ua returned invalid JSON: {debug_output.strip()}"
                    ) from error
                result_data = (
                    response_data.get("result")
                    if isinstance(response_data, dict)
                    else None
                )
                short_url = str(
                    (
                        result_data.get("lnk")
                        if isinstance(result_data, dict)
                        else ""
                    )
                    or ""
                ).strip()
        if not valid_http_url(short_url):
            raise ValueError(debug_output.strip() or "Invalid response URL.")
        elapsed = time.monotonic() - started_at
        embed = discord.Embed(
            title="<a:Link:1550513482070237375> Link Shorted Successfully!",
            description=(
                f"{interaction.user.mention}, Your provided link was shorten!\n\n"
                f"**<a:Link:1550513482070237375> Shorted Url:**\n"
                f"{short_url}\n"
                f"**{SIGMA_EMOJIS['Clock']} Time:**\n"
                f"{elapsed:.2f}s\n"
                f"**{SIGMA_EMOJIS['Calendar']} Date:**\n"
                f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"**{SIGMA_EMOJIS['User']} Requested by:**\n"
                f"{interaction.user}"
            ),
            color=0x006400,
        )
        embed.set_footer(text="SigmaBot V7 | Url Shortener Tool")
        await interaction.followup.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
    except Exception as error:
        if not debug_output:
            debug_output = str(error) or repr(error)
        safe_output = debug_output.replace("```", "`\u200b``")
        if len(safe_output) > 2800:
            safe_output = safe_output[:2797] + "..."
        embed = discord.Embed(
            title=f"{deobf_emoji('fail')} Url Shorten Failed!",
            description=(
                f"{interaction.user.mention}, Your provided url wasn't "
                "shortened! 😭\n\n"
                f"**{SIGMA_EMOJIS['Inspect']} Output:**\n"
                f"```output\n{safe_output}\n```\n\n"
                "Your link wasn't shortened due to an error."
            ),
            color=0x8B0000,
        )
        embed.set_footer(text="SigmaBot V7 | Url Shorter Tool")
        await interaction.followup.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
