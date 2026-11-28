import discord
from discord import app_commands


class CCTVView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.current_page = 0
        self.pages = [
            {"name": "Introduction", "image": "https://i.imgur.com/gdTy50g.jpeg"},
            {"name": "Camera Port #1", "image": "https://i.imgur.com/w6hfFlQ.jpeg"},
            {"name": "Camera Port #2", "image": "https://i.imgur.com/Qjl4cyx.jpeg"},
            {"name": "Camera Port #3", "image": "https://i.imgur.com/GQ3ITFP.jpeg"},
            {"name": "Camera Port #4", "image": "https://i.imgur.com/K3JJTHW.jpeg"},
            {"name": "Camera Port #5", "image": "https://i.imgur.com/iANup1s.jpeg"},
            {"name": "Camera Port #6", "image": "https://i.imgur.com/3jkjtZt.jpeg"},
            {"name": "Camera Port #7", "image": "https://i.imgur.com/TjRsttx.jpeg"},
            {"name": "Camera Port #8", "image": "https://i.imgur.com/r7fL1DR.jpeg"},
            {"name": "Camera Port #9", "image": "https://i.imgur.com/k83H5um.jpeg"}
        ]
        self.started = False
        self.update_buttons()
    def update_buttons(self):
        self.clear_items()
        if self.started:
            self.add_item(self.prev_button)
            self.add_item(self.next_button)
        else:
            self.add_item(self.get_started_button)
        self.prev_button.disabled = self.current_page == 0
        self.next_button.disabled = self.current_page >= len(self.pages) - 1
    def create_embed(self):
        page = self.pages[self.current_page]
        if self.current_page == 0:
            embed = discord.Embed(
                title="SigmaBot CCTV Camera Tutorial",
                description=(
                    "**Step 1:** click on 'Get Started' button below.\n"
                    "**Step 2:** You will see a CCTV camera from other ports that was infected.\n"
                    "**Step 3:** Click on 'Next Page' to view another CCTV camera and 'Back Page' to return to the previous port.\n"
                    "**Step 4:** Enjoy!"
                ),
                color=None
            )
        else:
            embed = discord.Embed(title=page["name"], color=None)
        embed.set_image(url=page["image"])
        embed.set_footer(text=f"Page: {self.current_page}/9 | {page['name']}")
        return embed
    @discord.ui.button(label="Get Started", style=discord.ButtonStyle.success)
    async def get_started_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.started = True
        self.update_buttons()
        await interaction.response.edit_message(embed=self.create_embed(), view=self)
    @discord.ui.button(label="Back Page", style=discord.ButtonStyle.secondary)
    async def prev_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page > 0:
            self.current_page -= 1
            if self.current_page == 0:
                self.started = False
            self.update_buttons()
            await interaction.response.edit_message(embed=self.create_embed(), view=self)
        else:
            await interaction.response.defer()
    @discord.ui.button(label="Next Page", style=discord.ButtonStyle.secondary)
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page < len(self.pages) - 1:
            self.current_page += 1
            self.started = True
            self.update_buttons()
            await interaction.response.edit_message(embed=self.create_embed(), view=self)
        else:
            await interaction.response.defer()

@client.tree.command(name="cctv-camera", description="View CCTV camera from port...")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def cctv_camera(interaction: discord.Interaction):
    view = CCTVView()
    await interaction.response.send_message(embed=view.create_embed(), view=view)
