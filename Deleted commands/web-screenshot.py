import os
import io
import discord
from discord import app_commands
import os
import aiohttp
import ipshield
from urllib.parse import parse_qs, quote, urlparse, urljoin
import requests


@client.tree.command(name="web-screenshot", description="Let the bot screenshot a website.")
@app_commands.describe(url="Url or website to take an screenshot.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def web_screenshot(interaction: discord.Interaction, url: str):
    await interaction.response.defer(ephemeral=False)
    url = str(url or "").strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    parsed_url = urlparse(url)
    if not parsed_url.scheme or not parsed_url.netloc:
        await interaction.followup.send("Invalid url, please try again\n\nExample:\n`https://www.SigmaBot.com`")
        return
    try:
        await ipshield.validate_url(url)
        async with aiohttp.ClientSession() as session:
            encoded_url = requests.utils.quote(url, safe='')
            screenshot_api_key = os.getenv('SCREENSHOT_API_KEY')
            if not screenshot_api_key:
                await interaction.followup.send("Screenshot API key is missing. Please configure the API key.")
                return
            api_url = f"https://api.screenshotmachine.com/?key={screenshot_api_key}&url={encoded_url}&dimension=1280x720"
            async with session.get(api_url) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    await interaction.followup.send("Failed to take a screenshot. The API key may be invalid or the service is unavailable.")
                    return
                screenshot_bytes = await resp.read()
                if len(screenshot_bytes) < 1000:
                    await interaction.followup.send("Failed to take a screenshot. The response was too small. Please check the URL and try again.")
                    return
                file_obj = discord.File(io.BytesIO(screenshot_bytes), filename="screenshot.png")
                await interaction.followup.send(file=file_obj)
    except (IPLoggerDetected, ipshield.FetchBlocked) as error:
        if await handle_ipshield_error(
            interaction.followup.send,
            interaction.user,
            getattr(interaction, "guild", None),
            "Web Screenshot",
            error,
        ):
            return
        await interaction.followup.send("Failed to take a screenshot. The requested URL could not be fetched.")
    except aiohttp.ClientError as e:
        print(f"[ERROR] Screenshot client error: {e}")
        await interaction.followup.send("Failed to take a screenshot. Network error occurred.")
    except Exception as e:
        print(f"[ERROR] Screenshot error: {e}")
        await interaction.followup.send("Failed to take a screenshot. An error occurred.")
