import discord
from discord import app_commands
import aiohttp


@client.tree.command(name="roblox-avatar", description="Get roblox user avatar.")
@app_commands.describe(roblox_user="Place the roblox username, display name, or userid.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def roblox_avatar(interaction: discord.Interaction, roblox_user: str):
    await interaction.response.defer(ephemeral=False)
    try:
        async with aiohttp.ClientSession() as session:
            user_id = None
            username_input = False
            if roblox_user.isdigit():
                user_id = roblox_user
            else:
                username_input = True
                payload = {"usernames": [roblox_user], "excludeBannedUsers": False}
                async with session.post("https://users.roblox.com/v1/usernames/users", json=payload) as resp:
                    if resp.status != 200:
                        await interaction.followup.send("User not found. Please check the username and try again.")
                        return
                    data = await resp.json()
                    if not data.get("data"):
                        await interaction.followup.send("User not found. Please check the username and try again.")
                        return
                    user_id = str(data["data"][0].get("id"))
            async with session.get(f"https://users.roblox.com/v1/users/{user_id}") as resp:
                if resp.status != 200:
                    await interaction.followup.send("User not found. Please check the username and try again.")
                    return
                user_data = await resp.json()
            async with session.get(f"https://thumbnails.roblox.com/v1/users/avatar?userIds={user_id}&size=420x420&format=Png") as resp:
                if resp.status != 200:
                    await interaction.followup.send("Failed to fetch avatar.")
                    return
                avatar_data = await resp.json()
                if not avatar_data.get("data") or len(avatar_data["data"]) == 0:
                    await interaction.followup.send("Failed to fetch avatar.")
                    return
                avatar_url = avatar_data["data"][0].get("imageUrl")
            username_display = user_data.get("name", "N/A")
            embed = discord.Embed(
                title=f"{username_display}'s Avatar",
                color=0x5865F2
            )
            embed.set_image(url=avatar_url)
            if username_input:
                embed.set_footer(text="Not the user that you looking for? Place UserId instead!")
            await interaction.followup.send(embed=embed)
    except Exception as e:
        print(f"[ERROR] Roblox avatar error: {e}")
        await interaction.followup.send("An error occurred while fetching the avatar. Please try again later.")
