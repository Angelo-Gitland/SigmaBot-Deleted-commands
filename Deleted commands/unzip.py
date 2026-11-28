import os
import io
import discord
from discord import app_commands
import re
import os
import asyncio
import sys
import zipfile


TERMS_CHECK_EMOJI = "<:Check2_Static:1549585085190111272>"

def safe_unzip_filename(name, used_names):
    safe_name = re.sub(r"[^A-Za-z0-9._ -]", "_", name.replace("/", "__").replace("\\", "__"))
    safe_name = safe_name.strip(". ") or "extracted_file"
    original_name = safe_name
    suffix = 2
    while safe_name in used_names:
        stem, extension = os.path.splitext(original_name)
        safe_name = f"{stem}_{suffix}{extension}"
        suffix += 1
    used_names.add(safe_name)
    return safe_name

def build_unzip_batches(files, batch_size=10, max_batch_bytes=7_000_000):
    batches = []
    current_batch = []
    current_size = 0
    used_names = set()
    for original_name, data in files:
        filename = safe_unzip_filename(original_name, used_names)
        if len(data) > max_batch_bytes:
            if current_batch:
                batches.append(current_batch)
                current_batch = []
                current_size = 0
            batches.append([(filename, data)])
            continue
        if current_batch and (len(current_batch) >= batch_size or current_size + len(data) > max_batch_bytes):
            batches.append(current_batch)
            current_batch = []
            current_size = 0
        current_batch.append((filename, data))
        current_size += len(data)
    if current_batch:
        batches.append(current_batch)
    return batches

async def send_unzip_dm_batch(user, batch, batch_index, batches, embed=None):
    attachments = [
        discord.File(io.BytesIO(data), filename=name)
        for name, data in batch
    ]
    message = f"Extracted files {batch_index + 1}/{len(batches)}."
    if embed is not None:
        await user.send(content=message, files=attachments, embed=embed)
    else:
        await user.send(content=message, files=attachments)

def build_unzip_success_embed(user, file_names, folder_names):
    names = [*folder_names, *file_names]
    embed = discord.Embed(
        title="📦 File Unzip Success!",
        description=f"{user.mention}, Your request zip file was extracted successfully!",
        color=0x00FF00,
    )
    embed.add_field(name="Total Unzips:", value=str(len(names)), inline=True)
    name_chunks = []
    current = []
    current_length = 0
    for name in names:
        addition = len(name) + (1 if current else 0)
        if current and current_length + addition > 1000:
            name_chunks.append("\n".join(current))
            current = []
            current_length = 0
        current.append(name)
        current_length += len(name) + (1 if current_length else 0)
    if current:
        name_chunks.append("\n".join(current))
    if not name_chunks:
        name_chunks = ["(none)"]
    for index, chunk in enumerate(name_chunks):
        field_name = (
            "Extracted Files/Folders Names:"
            if index == 0
            else "Extracted Files/Folders Names (continued):"
        )
        embed.add_field(name=field_name, value=chunk, inline=False)
    embed.add_field(name="Files Total:", value=str(len(file_names)), inline=True)
    embed.add_field(name="Folders Total:", value=str(len(folder_names)), inline=True)
    embed.set_footer(text="Powered by SigmaBot V7 | Unzip")
    return embed

MAX_UNZIP_INPUT_BYTES = 1 * 1024 * 1024

@client.tree.command(name="unzip", description="Extract a valid zip file and return its contents.")
@app_commands.describe(file="Only a valid .zip file is allowed.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def unzip(interaction: discord.Interaction, file: discord.Attachment):
    await interaction.response.defer()
    try:
        attachment_size = getattr(file, "size", None)
        if attachment_size is not None and attachment_size > MAX_UNZIP_INPUT_BYTES:
            await interaction.followup.send(
                "File so large bro I can't do that, you can try manually unzipping them sorry. 😭🙏"
            )
            return
        raw_data = await file.read()
        if len(raw_data) > MAX_UNZIP_INPUT_BYTES:
            await interaction.followup.send(
                "File so large bro I can't do that, you can try manually unzipping them sorry. 😭🙏"
            )
            return
        if not raw_data or not raw_data.startswith(b"PK"):
            raise ValueError("The uploaded file is not a valid zip archive.")
        entries = []
        file_names = []
        folder_names = []
        with zipfile.ZipFile(io.BytesIO(raw_data)) as archive:
            for info in archive.infolist():
                normalized = os.path.normpath(info.filename).replace("\\", "/")
                if normalized.startswith("../") or normalized == ".." or "/../" in normalized or normalized.startswith("/"):
                    continue
                normalized = normalized.rstrip("/")
                if not normalized:
                    continue
                if info.is_dir():
                    folder_names.append(normalized)
                    continue
                file_names.append(normalized)
                entries.append((normalized, archive.read(info)))
        if not entries and not folder_names:
            raise ValueError("The zip archive contains no files or folders.")
        batches = build_unzip_batches(entries)
        if not batches:
            raise ValueError("The archive contains no files that can be sent as Discord attachments.")
        success_embed = build_unzip_success_embed(
            interaction.user,
            file_names,
            folder_names,
        )
        sent_batches = 0
        try:
            for batch_index, batch in enumerate(batches):
                await send_unzip_dm_batch(
                    interaction.user,
                    batch,
                    batch_index,
                    batches,
                    success_embed if batch_index == 0 else None,
                )
                sent_batches += 1
                if batch_index + 1 < len(batches):
                    await asyncio.sleep(0.25)
            await interaction.followup.send(
                content=(
                    f"{TERMS_CHECK_EMOJI} {interaction.user.mention} "
                    "Extracted files was send in your dms!"
                ),
                allowed_mentions=discord.AllowedMentions(users=True),
            )
            await interaction.user.send(
                f"{TERMS_CHECK_EMOJI} {interaction.user.mention} Unzip Complete! :D",
                allowed_mentions=discord.AllowedMentions(users=True),
            )
        except (discord.Forbidden, discord.HTTPException):
            await interaction.followup.send(
                "I could not send the extracted files in your DMs, so I will send them here instead."
            )
            for batch_index, batch in enumerate(batches[sent_batches:], sent_batches):
                await send_unzip_batch(
                    interaction,
                    batch,
                    batch_index,
                    batches,
                    interaction.user.id,
                    success_embed if batch_index == 0 else None,
                )
                if batch_index + 1 < len(batches):
                    await asyncio.sleep(0.25)
            await interaction.followup.send(
                f"{TERMS_CHECK_EMOJI} {interaction.user.mention} Unzip Complete! :D",
                allowed_mentions=discord.AllowedMentions(users=True),
            )
    except (zipfile.BadZipFile, ValueError):
        embed = discord.Embed(
            title="Failed to unzip",
            description=f"{interaction.user.mention}, failed to unzip the file, Please ensure the file is a valid .zip archive.",
            color=0xFF0000,
        )
        embed.set_footer(text="SigmaBot | Failed to unzip!")
        await interaction.followup.send(embed=embed)
    except discord.Forbidden:
        await interaction.followup.send("Failed, bro please check my permissions.")
    except discord.HTTPException as error:
        print(f"[unzip] Discord rejected the file upload: {error}", file=sys.stderr, flush=True)
        await interaction.followup.send("The files were extracted, but Discord rejected the attachment upload because of its file-size or attachment limits.")
    except Exception as error:
        print(f"[unzip] {error}", file=sys.stderr, flush=True)
        await interaction.followup.send(f"Failed to prepare the extracted files: {error}")
