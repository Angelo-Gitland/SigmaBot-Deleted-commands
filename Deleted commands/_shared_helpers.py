import discord
import asyncio


class CreateTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.primary, custom_id="create_ticket_button")
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Creating the ticket channel...", ephemeral=True)
        guild = interaction.guild
        member = interaction.user
        display_name = member.display_name
        if display_name.endswith("s") or display_name.endswith("S"):
            channel_name = f"{display_name}' ticket"
        else:
            channel_name = f"{display_name}'s ticket"
        mod_role = None
        for role in guild.roles:
            if role.permissions.kick_members or role.permissions.moderate_members:
                mod_role = role
                break
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=False,
                send_messages=False,
                read_message_history=False
            ),
            member: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_channels=True,
                manage_messages=True
            )
        }
        if mod_role:
            overwrites[mod_role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            )
        target_category = None
        doc_ref = db.collection("ticket_panels").document(str(guild.id))
        doc = doc_ref.get()
        if doc.exists:
            category_id = doc.to_dict().get("category_id")
            if category_id:
                target_category = guild.get_channel(int(category_id))
        try:
            ticket_channel = await guild.create_text_channel(
                name=channel_name,
                overwrites=overwrites,
                category=target_category
            )
            ticket_embed = discord.Embed(
                description=f"{member.mention} has created a new ticket.",
                color=0xFFE135
            )
            ticket_embed.set_footer(text="Powered by SigmaBot")
            close_view = CloseTicketView(member.id)
            await ticket_channel.send(embed=ticket_embed, view=close_view)
            await interaction.edit_original_response(content=f"Ticket channel was created successfully! {ticket_channel.mention}")
        except discord.Forbidden:
            await interaction.followup.send("I don't have permission to create channels!", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"An error occurred: {e}", ephemeral=True)

class CloseTicketView(discord.ui.View):
    def __init__(self, creator_id: int = None):
        super().__init__(timeout=None)
        self.creator_id = creator_id

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.danger, custom_id="close_ticket_button")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        member = interaction.user
        guild = interaction.guild
        is_mod = member.guild_permissions.kick_members or member.guild_permissions.moderate_members or member.guild_permissions.administrator
        creator_id = self.creator_id
        if creator_id is None:
            for overwrite_target, overwrite in interaction.channel.overwrites.items():
                if isinstance(overwrite_target, discord.Member) and overwrite_target.id != guild.me.id:
                    if overwrite.send_messages is True:
                        creator_id = overwrite_target.id
                        break
        if member.id != creator_id and not is_mod:
            await interaction.response.send_message("You don't have permission to close this ticket!", ephemeral=True)
            return
        await interaction.response.send_message("Deleting ticket...")
        await asyncio.sleep(5)
        try:
            await interaction.channel.delete()
        except discord.Forbidden:
            pass
        except Exception:
            pass
