import discord
from discord import app_commands
from datetime import timedelta, datetime
import ipshield


def format_file_size(size):
    size = float(size)
    units = ("B", "KB", "MB", "GB")
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.2f} {unit}"
        size /= 1024

@client.tree.command(name="pastefy", description="Upload a code in pastefy.")
@app_commands.describe(
    url="Send as url.",
    file="Upload only a .txt or .lua file.",
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def pastefy(interaction: discord.Interaction, url: str = None, file: discord.Attachment = None):
    if not str(url or "").strip() and not file:
        await interaction.response.send_message(
            f"{interaction.user.mention}, {DEOBF_MISSING_INPUT_MESSAGE}",
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        return
    await interaction.response.defer(ephemeral=False)
    if url and file:
        await interaction.followup.send(
            "It seems you choose both options, make sure to select either file or url!"
        )
        return
    source_name = url if url else file.filename
    try:
        if url:
            if not url.startswith(("http://", "https://")):
                raise ValueError("Please provide a valid HTTP or HTTPS URL.")
            content = await fetch_script_source_text(
                url,
                timeout_seconds=30,
                maximum_bytes=10 * 1024 * 1024,
            )
            content_size = len(content.encode("utf-8"))
        else:
            if not file.filename.lower().endswith((".txt", ".lua")):
                raise ValueError("Only .txt or .lua files are allowed.")
            if file.size and file.size > 10 * 1024 * 1024:
                raise ValueError("The file is too large. The maximum size is 10 MB.")
            file_bytes = await file.read()
            content = file_bytes.decode("utf-8", errors="replace")
            content_size = len(file_bytes)
        if not content.strip():
            raise ValueError("The provided content is empty.")
        paste_link = await upload_to_pastefy(content, f"SigmaBot - {source_name}")
        embed = discord.Embed(
            title="Upload success!",
            description="The code was uploaded successfully from pastefy! Review your paste and check the status below!",
            color=0x000000,
        )
        pasted_file_value = f"Link: {paste_link}" if url else f"File: {file.filename}"
        embed.add_field(name="Pasted File", value=pasted_file_value, inline=False)
        embed.add_field(name="Size", value=format_file_size(content_size), inline=True)
        embed.add_field(name="Requested by", value=interaction.user.mention, inline=True)
        embed.add_field(
            name="Date",
            value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            inline=True,
        )
        embed.add_field(name="Uploaded from", value="Pastefy.app", inline=False)
        embed.set_footer(text="Powered by Pastefy.app | SigmaBot")
        await interaction.followup.send(
            content=interaction.user.mention,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        await interaction.followup.send(embed=embed)
    except (IPLoggerDetected, ipshield.FetchBlocked) as error:
        if await handle_ipshield_error(
            interaction.followup.send,
            interaction.user,
            getattr(interaction, "guild", None),
            "Pastefy",
            error,
        ):
            return
        error_output = str(error).replace("`", "'").replace("\x00", "") or "Unknown error"
        await interaction.followup.send(f"Pastefy upload failed: {error_output[:1500]}")
    except Exception as error:
        error_output = str(error).replace("`", "'").replace("\x00", "") or "Unknown error"
        embed = discord.Embed(
            title="Upload Failed!",
            description="Uploading script failed! Check status below!",
            color=0xFF0000,
        )
        embed.add_field(name="Output", value=f"```\n{error_output[:1000]}\n```", inline=False)
        pasted_file_value = f"Link: {url}" if url else f"File: {file.filename}"
        embed.add_field(name="Pasted File", value=pasted_file_value, inline=False)
        embed.add_field(name="Requested by", value=interaction.user.mention, inline=True)
        embed.add_field(
            name="Date",
            value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            inline=True,
        )
        await interaction.followup.send(
            content=interaction.user.mention,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        await interaction.followup.send(embed=embed)
