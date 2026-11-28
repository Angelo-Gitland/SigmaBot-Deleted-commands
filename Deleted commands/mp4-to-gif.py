import os
import discord
from discord import app_commands
import os
import asyncio
import tempfile
import tempfile


@client.tree.command(
    name="mp4-to-gif",
    description="Convert mp4 videos into gif.",
)
@app_commands.describe(
    mp4_file="Put the mp4/video file here.",
)
async def mp4_to_gif(
    interaction: discord.Interaction,
    mp4_file: discord.Attachment,
):
    await interaction.response.defer()
    try:
        if not str(mp4_file.filename or "").lower().endswith(".mp4"):
            raise ValueError("The uploaded file is not an MP4 video.")

        with tempfile.TemporaryDirectory(
            prefix="sigmabot-mp4-to-gif-"
        ) as temp_directory:
            input_path = os.path.join(temp_directory, "input.mp4")
            output_path = os.path.join(temp_directory, "converted.gif")
            await mp4_file.save(input_path)
            probe_process = await asyncio.create_subprocess_exec(
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                input_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            duration_output, probe_error = await asyncio.wait_for(
                probe_process.communicate(),
                timeout=20,
            )
            if probe_process.returncode != 0:
                diagnostic = probe_error.decode(
                    "utf-8",
                    errors="replace",
                ).strip()
                raise RuntimeError(
                    diagnostic or "Could not read MP4 video duration."
                )
            try:
                duration_seconds = float(duration_output.decode().strip())
            except (TypeError, ValueError):
                raise RuntimeError("Could not read MP4 video duration.")
            if duration_seconds > 10:
                embed = discord.Embed(
                    title=f"{deobf_emoji('fail')} Failed to Convert Mp4!",
                    description=(
                        f"{interaction.user.mention}, Your Mp4 File is so "
                        "large! I cannot handle or compress it! Only 1-10 "
                        "seconds video can be converted!"
                    ),
                    color=0x8B0000,
                )
                embed.set_footer(
                    text="SigmaBot V7 | Mp4 to Gif Converter"
                )
                await interaction.followup.send(
                    embed=embed,
                    allowed_mentions=discord.AllowedMentions(users=True),
                )
                return
            process = await asyncio.create_subprocess_exec(
                "ffmpeg",
                "-nostdin",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                input_path,
                "-an",
                "-vf",
                "fps=12,scale=480:-1:flags=lanczos,"
                "split[a][b];[a]palettegen=max_colors=128[p];"
                "[b][p]paletteuse=dither=bayer",
                "-loop",
                "0",
                output_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, error_output = await asyncio.wait_for(
                process.communicate(),
                timeout=120,
            )
            if (
                process.returncode != 0
                or not os.path.isfile(output_path)
                or os.path.getsize(output_path) == 0
            ):
                diagnostic = error_output.decode(
                    "utf-8",
                    errors="replace",
                ).strip()
                raise RuntimeError(
                    diagnostic or "MP4-to-GIF conversion failed."
                )

            embed = discord.Embed(
                title=f"{deobf_emoji('check')} Mp4 Convert Success!",
                description=(
                    f"{interaction.user.mention}, Your provided mp4 video "
                    "was converted to gif successfully! It's attached "
                    "below! 😎☝️"
                ),
                color=0x006400,
            )
            embed.set_footer(
                text="SigmaBot V7 | Mp4 to Gif converter"
            )
            embed.set_image(url="attachment://converted.gif")
            await interaction.followup.send(
                embed=embed,
                file=discord.File(output_path, filename="converted.gif"),
                allowed_mentions=discord.AllowedMentions(users=True),
            )
    except Exception:
        embed = discord.Embed(
            title=f"{deobf_emoji('fail')} Mp4 Convert Failed!",
            description=(
                f"{interaction.user.mention}, Your provided Mp4 video "
                "wasn't converted! Make sure to check if its mp4 video!"
            ),
            color=0x8B0000,
        )
        embed.set_footer(
            text="SigmaBot V7 | Mp4 to Gif converter"
        )
        await interaction.followup.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
