import discord
from discord import app_commands
import aiohttp
import ipshield


@client.tree.command(name="pastebin", description="Upload your code to pastebin.")
@app_commands.describe(
    url="Upload as Url/Link",
    file="Upload as .txt file"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def pastebin(interaction: discord.Interaction, url: str = None, file: discord.Attachment = None):
    if not str(url or "").strip() and not file:
        await interaction.response.send_message(
            f"{interaction.user.mention}, {DEOBF_MISSING_INPUT_MESSAGE}",
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        return
    await interaction.response.defer(ephemeral=False)
    if (url and file):
        await interaction.followup.send("Upload was failed, It seems you choose both options in command please double check.")
        return
    paste_content = ""
    try:
        if url:
            if not url.startswith(("http://", "https://")):
                raise ValueError("Please provide a valid HTTP or HTTPS URL.")
            result = await aiohttp_fetch(
                url,
                maximum_bytes=10 * 1024 * 1024,
            )
            if result.leaked:
                raise IPLoggerDetected(result.reason)
            paste_content = result.data.decode("utf-8", errors="replace")
        elif file:
            if not file.filename.lower().endswith((".txt", ".lua", ".py", ".js", ".html", ".json", ".xml", ".csv")):
                await interaction.followup.send("Only text-based files are allowed! (.txt, .lua, .py, .js, .html, .json, .xml, .csv)")
                return
            try:
                file_bytes = await file.read()
                paste_content = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                await interaction.followup.send("Failed to decode the file. Please make sure it's a text file with UTF-8 encoding.")
                return
        if not paste_content or paste_content.strip() == "":
            await interaction.followup.send("The provided content is empty or invalid.")
            return
        paste_link = await upload_to_pastebin(
            paste_content,
            f"Paste from {interaction.user.name}",
        )
        await interaction.followup.send(
            f"Success! pasted in pastebin! Check below:\n{paste_link}"
        )
    except (IPLoggerDetected, ipshield.FetchBlocked) as error:
        if await handle_ipshield_error(
            interaction.followup.send,
            interaction.user,
            getattr(interaction, "guild", None),
            "Pastebin",
            error,
        ):
            return
        await interaction.followup.send("Failed to fetch the URL. Please check if the link is valid.")
    except aiohttp.ClientError as e:
        await interaction.followup.send(f"Network error occurred: {e}")
    except Exception as e:
        await interaction.followup.send(f"An error occurred while uploading to Pastebin: {e}")
