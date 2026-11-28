import discord
from discord import app_commands
import asyncio
from urllib.parse import parse_qs, quote, urlparse, urljoin


SCRIPTBLOX_EMOJIS = {
    "scriptblox": "<:Scriptblox:1551594268400025641>",
    "console": "<:Console:1551595197144502322>",
    "universal": "<:Universal:1551595091913740378>",
    "like": "<:Like:1551595614624686220>",
    "dislike": "<:Dislike:1551595722372292848>",
    "user": "<a:User:1549351991988326421>",
    "question": "<:Question:1551596349047316510>",
    "code": "<a:Code:1549330717358559333>",
}

def script_author_name(script):
    owner = script.get("owner")
    if isinstance(owner, str) and owner.strip():
        return owner.strip()
    if isinstance(owner, dict):
        for key in ("username", "name", "displayName", "userName", "handle"):
            value = owner.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        nested_user = owner.get("user")
        if isinstance(nested_user, dict):
            for key in ("username", "name", "displayName", "userName"):
                value = nested_user.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
    for key in (
        "author",
        "authorName",
        "createdBy",
        "creator",
        "username",
        "userName",
    ):
        value = script.get(key)
        if isinstance(value, dict):
            for nested_key in ("username", "name", "displayName", "userName"):
                nested_value = value.get(nested_key)
                if isinstance(nested_value, str) and nested_value.strip():
                    return nested_value.strip()
        elif isinstance(value, str) and value.strip():
            return value.strip()
    return "Unknown"

class ScriptBrowseView(discord.ui.View):
    def __init__(self, scripts, current_index, query, script_type):
        super().__init__(timeout=300)
        self.scripts = scripts
        self.current_index = current_index
        self.query = query
        self.script_type = script_type
        self.update_buttons()

    def update_buttons(self):
        self.previous_button.disabled = self.current_index == 0
        self.next_button.disabled = self.current_index >= len(self.scripts) - 1
        for item in list(self.children):
            if isinstance(item, discord.ui.Button) and item.style == discord.ButtonStyle.link:
                self.remove_item(item)
        script = self.scripts[self.current_index]
        slug = script.get("slug", "")
        self.add_item(discord.ui.Button(
            label="View",
            style=discord.ButtonStyle.link,
            url=f"https://scriptblox.com/script/{slug}"
        ))

    @discord.ui.button(label="Previous", style=discord.ButtonStyle.grey)
    async def previous_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_index > 0:
            self.current_index -= 1
            self.update_buttons()
            embed = await self.create_script_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()

    @discord.ui.button(label="Next", style=discord.ButtonStyle.grey)
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_index < len(self.scripts) - 1:
            self.current_index += 1
            self.update_buttons()
            embed = await self.create_script_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()

    async def create_script_embed(self):
        script = self.scripts[self.current_index]
        title = script.get("title", "Unknown")
        is_universal = script.get("isUniversal", False)
        game = script.get("game") if isinstance(script.get("game"), dict) else {}
        game_name = game.get("name", "Unknown") if not is_universal else "Universal"
        verified = script.get("verified", False)
        likes = script.get("likes") or script.get("likeCount") or 0
        dislikes = script.get("dislikes") or script.get("dislikeCount") or 0
        author = script_author_name(script)
        image_url = script.get("image") or game.get("imageUrl", "")
        slug = script.get("slug", "")
        loadstring_url = f"https://scriptblox.com/api/script/raw/{slug}"
        game_emoji = (
            SCRIPTBLOX_EMOJIS["universal"]
            if is_universal
            else SCRIPTBLOX_EMOJIS["console"]
        )
        script_type_label = "Universal Script" if is_universal else "Script Game"
        script_type_value = "Universal Script" if is_universal else game_name
        verified_text = "True" if verified else "False"
        embed = discord.Embed(
            title=f"{SCRIPTBLOX_EMOJIS['scriptblox']} {title}",
            description=(
                f"**{game_emoji} Script Type:**\n"
                f"{script_type_value}\n\n"
                f"**{SCRIPTBLOX_EMOJIS['like']} Likes:**\n"
                f"{likes}\n\n"
                f"**{SCRIPTBLOX_EMOJIS['dislike']} Dislikes:**\n"
                f"{dislikes}\n\n"
                f"**{SCRIPTBLOX_EMOJIS['user']} Author:**\n"
                f"{author}\n\n"
                f"**{SCRIPTBLOX_EMOJIS['question']} Verified:**\n"
                f"{verified_text}\n\n"
                f"**{SCRIPTBLOX_EMOJIS['code']} Loader:**\n"
                f'`loadstring(game:HttpGet("{loadstring_url}"))()`'
            ),
            color=0x000000,
        )
        if image_url:
            if image_url.startswith("/"):
                image_url = f"https://scriptblox.com{image_url}"
            if image_url.startswith("http"):
                embed.set_image(url=image_url)
        embed.set_footer(
            text=(
                f"Page {self.current_index + 1}/{len(self.scripts)} | "
                "Powered by ScriptBlox.com | SigmaBot V7"
            )
        )
        return embed

def script_not_found_embed(user, emoji="<a:NotFound:1553569259983081533>"):
    embed = discord.Embed(
        title=f"{emoji} Script not Found!",
        description=(
            f"{user.mention}, The script you looking for wasn't found! "
            "Try a different search!"
        ),
        color=0x8B0000,
    )
    embed.set_footer(text="SigmaBot V7 | Script not found!")
    return embed

@client.tree.command(name="browse-script", description="Browse or search a script in scriptblox.")
@app_commands.describe(
    query="Search by name of the script, exact name much better.",
    type="Select one type of the script, Specific game or universal."
)
@app_commands.choices(type=[
    app_commands.Choice(name="Specific Game", value="specific"),
    app_commands.Choice(name="Universal Script", value="universal")
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def browse_script(interaction: discord.Interaction, query: str, type: app_commands.Choice[str] = None):
    await interaction.response.defer(ephemeral=False)
    try:
        search_url = (
            "https://scriptblox.com/api/script/search"
            f"?q={quote(query, safe='')}"
        )
        data = await fetch_scriptblox_json(search_url)
        if not data.get("result") or not data["result"].get("scripts"):
            await interaction.followup.send(
                embed=script_not_found_embed(interaction.user),
                allowed_mentions=discord.AllowedMentions(users=True),
            )
            return
        scripts = data["result"]["scripts"]
        if type and type.value == "universal":
            scripts = [s for s in scripts if s.get("isUniversal", False)]
        elif type and type.value == "specific":
            scripts = [s for s in scripts if not s.get("isUniversal", False)]
        if not scripts:
            await interaction.followup.send(
                embed=script_not_found_embed(interaction.user),
                allowed_mentions=discord.AllowedMentions(users=True),
            )
            return
        scripts = await asyncio.gather(
            *(enrich_scriptblox_script(script) for script in scripts)
        )
        view = ScriptBrowseView(scripts, 0, query, type.value if type else None)
        embed = await view.create_script_embed()
        await interaction.followup.send(embed=embed, view=view)
    except Exception as e:
        print(f"[ERROR] Browse script error: {e}")
        await interaction.followup.send(f"An error occurred: {str(e)}")
