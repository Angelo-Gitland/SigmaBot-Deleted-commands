import os
import discord
from discord import app_commands
import os
import json
import aiohttp
import asyncio
from PIL import Image, ImageDraw, ImageFont, ImageOps
from io import BytesIO
from pathlib import Path


@client.tree.command(
    name="roblox-decal-create",
    description="Upload a decal in Roblox.",
)
@app_commands.describe(
    image="Upload a .tga, .bmp, .webp, .png, .jpg, or the file you want to upload."
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def roblox_decal_create(
    interaction: discord.Interaction,
    image: discord.Attachment,
):
    await interaction.response.defer(ephemeral=False)
    api_key = os.getenv("ROBLOX_OPEN_CLOUD_API_KEY", "").strip()
    creator_id = os.getenv("ROBLOX_CREATOR_ID", "").strip()
    creator_type = os.getenv("ROBLOX_CREATOR_TYPE", "user").strip().lower()
    if not api_key or not creator_id:
        await interaction.followup.send(
            "Roblox decal uploads are not configured. Set "
            "ROBLOX_OPEN_CLOUD_API_KEY and ROBLOX_CREATOR_ID in the bot's "
            "environment. ROBLOX_CREATOR_TYPE can be set to user or group.",
            ephemeral=True,
        )
        return
    if creator_type not in {"user", "group"}:
        await interaction.followup.send(
            "ROBLOX_CREATOR_TYPE must be set to user or group.",
            ephemeral=True,
        )
        return

    extension = Path(str(image.filename or "")).suffix.lower()
    content_types = {
        ".tga": "image/tga",
        ".bmp": "image/bmp",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }
    if extension not in content_types:
        await interaction.followup.send(
            "Upload a .tga, .bmp, .webp, .png, .jpg, or .jpeg image.",
            ephemeral=True,
        )
        return
    if image.size and image.size > 20 * 1024 * 1024:
        await interaction.followup.send(
            "Roblox decal uploads must be 20 MB or smaller.",
            ephemeral=True,
        )
        return

    try:
        image_bytes = await image.read()
        if not image_bytes or len(image_bytes) > 20 * 1024 * 1024:
            raise ValueError("The image must be non-empty and no larger than 20 MB.")

        def prepare_decal_image():
            with Image.open(BytesIO(image_bytes)) as source_image:
                source_image.load()
                if source_image.width >= 8000 or source_image.height >= 8000:
                    raise ValueError(
                        "Roblox decal dimensions must be smaller than 8000 by 8000 pixels."
                    )
                if extension == ".webp":
                    converted = BytesIO()
                    source_image.save(converted, format="PNG")
                    return (
                        converted.getvalue(),
                        "image/png",
                        f"{Path(image.filename).stem}.png",
                    )
            return image_bytes, content_types[extension], image.filename

        upload_bytes, content_type, upload_filename = await asyncio.to_thread(
            prepare_decal_image
        )
        if len(upload_bytes) > 20 * 1024 * 1024:
            raise ValueError(
                "The converted image must be no larger than 20 MB."
            )
        creator_field = "userId" if creator_type == "user" else "groupId"
        creator = {creator_field: creator_id}
        display_name = (Path(image.filename).stem or "Roblox Decal")[:50]
        request_data = {
            "assetType": "Decal",
            "displayName": display_name,
            "description": "Uploaded with SigmaBot V7.",
            "creationContext": {"creator": creator},
        }
        form = aiohttp.FormData()
        form.add_field(
            "request",
            json.dumps(request_data),
            content_type="application/json",
        )
        form.add_field(
            "fileContent",
            upload_bytes,
            filename=upload_filename,
            content_type=content_type,
        )
        timeout = aiohttp.ClientTimeout(total=90, connect=15)
        asset_id = None
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                "https://apis.roblox.com/assets/v1/assets",
                headers={"x-api-key": api_key},
                data=form,
            ) as response:
                try:
                    operation = await response.json(content_type=None)
                except Exception:
                    operation = {"message": (await response.text())[:500]}
                if response.status < 200 or response.status >= 300:
                    detail = str(
                        operation.get("message")
                        or operation.get("error")
                        or operation
                    )[:500]
                    raise RuntimeError(
                        f"Roblox returned HTTP {response.status}: {detail}"
                    )

            operation_path = str(operation.get("path") or "")
            asset_response = operation.get("response") or {}
            asset_id = asset_response.get("assetId") or operation.get("assetId")
            if not asset_id and operation_path.startswith("assets/"):
                asset_id = operation_path.rsplit("/", 1)[-1]
            if not asset_id and operation_path.startswith("operations/"):
                operation_id = operation_path.rsplit("/", 1)[-1]
                operation_url = (
                    "https://apis.roblox.com/assets/v1/operations/"
                    + operation_id
                )
                for attempt in range(60):
                    if attempt:
                        await asyncio.sleep(1)
                    async with session.get(
                        operation_url,
                        headers={"x-api-key": api_key},
                    ) as response:
                        try:
                            operation = await response.json(content_type=None)
                        except Exception:
                            operation = {"message": (await response.text())[:500]}
                        if response.status < 200 or response.status >= 300:
                            detail = str(
                                operation.get("message")
                                or operation.get("error")
                                or operation
                            )[:500]
                            raise RuntimeError(
                                f"Roblox upload status returned HTTP "
                                f"{response.status}: {detail}"
                            )
                    if operation.get("done"):
                        if operation.get("error"):
                            raise RuntimeError(
                                str(operation["error"])[:500]
                            )
                        asset_response = operation.get("response") or {}
                        asset_id = (
                            asset_response.get("assetId")
                            or operation.get("assetId")
                        )
                        if not asset_id:
                            asset_path = str(asset_response.get("path") or "")
                            if asset_path.startswith("assets/"):
                                asset_id = asset_path.rsplit("/", 1)[-1]
                        break

        if not asset_id:
            raise RuntimeError(
                "Roblox did not return a completed decal asset ID."
            )
        embed = discord.Embed(
            title=f"{deobf_emoji('check')} Decal Upload Success!",
            description=(
                f"{interaction.user.mention}, The image you provided was "
                "uploaded to Roblox decal successfully!\n\n"
                "**Decal Id:**\n"
                f"```rbxassetid://{asset_id}```"
            ),
            color=0x000000,
        )
        embed.set_footer(text="SigmaBot V7 | Decal Upload Roblox")
        await interaction.followup.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
    except Exception as error:
        await interaction.followup.send(
            f"Roblox decal upload failed: {str(error)[:700]}",
            ephemeral=True,
        )
