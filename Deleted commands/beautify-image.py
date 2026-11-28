import os
import io
import discord
from discord import app_commands
import os
import aiohttp


@client.tree.command(name="beautify-image", description="Enhance an uploaded image using Stability AI.")
@app_commands.describe(file="Attach an image file to beautify.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def beautify_image(interaction: discord.Interaction, file: discord.Attachment):
    await interaction.response.defer(ephemeral=False)
    if not file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
        await interaction.followup.send("Only image files (.png, .jpg, .jpeg) are allowed!")
        return
    img_bytes = await file.read()
    async with aiohttp.ClientSession() as session:
        form_data = aiohttp.FormData()
        form_data.add_field("image", img_bytes, filename=file.filename, content_type=file.content_type)
        form_data.add_field("output_format", "png")
        async with session.post(
            "https://api.stability.ai/v2beta/stable-image/upscale/fast",
            headers={
                "Authorization": f"Bearer {os.getenv('STABILITY_API_KEY')}",
                "Accept": "image/*"
            },
            data=form_data
        ) as resp:
            if resp.status != 200:
                text = await resp.text()
                await interaction.followup.send(f"Stability AI error: {resp.status} | {text}")
                return
            output_bytes = await resp.read()
            file_obj = discord.File(io.BytesIO(output_bytes), filename="beautified.png")
            await interaction.followup.send("Your so ugly so i beautified your image:", file=file_obj)
