import os
import discord
from discord import app_commands
import os
from datetime import timedelta, datetime
import ipshield
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from docx import Document
from odf.opendocument import OpenDocumentText
from odf.text import P, Span
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from docx import Document
from odf.opendocument import OpenDocumentText
from odf.text import P, Span


SIGMA_EXTENSION_EMOJIS = {
    "lua": SIGMA_EMOJIS["LuaU"],
    "txt": SIGMA_EMOJIS["TXT"],
    "pdf": SIGMA_EMOJIS["PDF"],
    "odt": SIGMA_EMOJIS["ODT"],
    "docx": SIGMA_EMOJIS["DocX"],
}

@client.tree.command(name="code-converter", description="Convert a link/code into .txt, .lua, & etc.")
@app_commands.describe(
    code_or_link="Paste the link or code that you want to convert.",
    file="Upload a text file that you want to convert.",
    extension="Select a file extension that will be converted"
)
@app_commands.choices(extension=[
    app_commands.Choice(name=".txt", value="txt"),
    app_commands.Choice(name=".lua", value="lua"),
    app_commands.Choice(name=".pdf", value="pdf"),
    app_commands.Choice(name=".docx", value="docx"),
    app_commands.Choice(name=".odt", value="odt")
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def code_converter(
    interaction: discord.Interaction,
    extension: app_commands.Choice[str],
    code_or_link: str = None,
    file: discord.Attachment = None,
):
    await interaction.response.defer(ephemeral=False)
    content = ""
    source_label = code_or_link or (file.filename if file else "")
    try:
        if (code_or_link and file) or (not code_or_link and not file):
            raise ValueError("Choose either code_or_link or file, not both, and do not leave both blank.")
        if file:
            if file.size and file.size > 10 * 1024 * 1024:
                raise ValueError("The uploaded file is too large. The maximum size is 10 MB.")
            file_bytes = await file.read()
            content = file_bytes.decode("utf-8", errors="replace")
        else:
            if code_or_link.startswith(("http://", "https://")):
                content = await fetch_url_text(code_or_link, timeout_seconds=20, maximum_bytes=16 * 1024 * 1024)
            else:
                content = code_or_link
        if not content or not content.strip():
            raise ValueError("The provided content is empty.")
        ext = extension.value
        file_name = f"converted.{ext}"
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
        temp_path = temp_file.name
        temp_file.close()
        if ext == "txt":
            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif ext == "lua":
            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif ext == "pdf":
            doc = SimpleDocTemplate(temp_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            for line in content.splitlines():
                story.append(Paragraph(line, styles["Normal"]))
                story.append(Spacer(1, 12))
            doc.build(story)
        elif ext == "docx":
            doc = Document()
            for line in content.splitlines():
                doc.add_paragraph(line)
            doc.save(temp_path)
        elif ext == "odt":
            odt = OpenDocumentText()
            for line in content.splitlines():
                p = P(text=line)
                odt.text.addElement(p)
            odt.save(temp_path)
        if file:
            source_kind = "file"
            source_name = file.filename
        elif code_or_link.startswith(("http://", "https://")):
            source_kind = "Link"
            source_name = code_or_link
        else:
            source_kind = "code"
            source_name = "provided-code"
        extension_emoji = SIGMA_EXTENSION_EMOJIS.get(ext, "")
        embed = discord.Embed(
            title=f"{SIGMA_EMOJIS['Transfer']} Code Convert Success!",
            description=(
                f"{interaction.user.mention}, The {source_kind} {source_name} you provided "
                f"was converted to .{ext}!\n\n"
                f"**{extension_emoji} Extension:** .{ext}\n"
                f"**{SIGMA_EMOJIS['Transfer']} {source_kind.title()} Converted:**\n"
                f"{source_name}\n"
                f"*{SIGMA_EMOJIS['Calendar']} Date:*\n"
                f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            ),
            color=None,
        )
        file_obj = discord.File(temp_path, filename=file_name)
        await interaction.followup.send(
            embed=embed,
            file=file_obj,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
    except (IPLoggerDetected, ipshield.FetchBlocked) as error:
        if await handle_ipshield_error(
            interaction.followup.send,
            interaction.user,
            getattr(interaction, "guild", None),
            "Code Converter",
            error,
        ):
            return
        e = error
        error_output = str(e)
        embed = discord.Embed(
            title="Convert Failed!",
            description="Convert was failed! Check output!",
            color=0xFF0000,
        )
        embed.add_field(name="Output:", value=f"```\n{error_output[:1024]}\n```", inline=False)
        embed.set_footer(text="SigmaBot | Convert Failed!")
        await interaction.followup.send(embed=embed)
    except Exception as e:
        error_output = str(e)
        embed = discord.Embed(
            title="Convert Failed!",
            description="Convert was failed! Check output!",
            color=0xFF0000
        )
        embed.add_field(name="Output:", value=f"```\n{error_output[:1024]}\n```", inline=False)
        embed.add_field(name="Date:", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=True)
        embed.add_field(name="Requested by:", value=interaction.user.mention, inline=True)
        embed.set_footer(text="SigmaBot | Convert Failed!")
        await interaction.followup.send(embed=embed)
    finally:
        if 'temp_path' in locals() and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except:
                pass
