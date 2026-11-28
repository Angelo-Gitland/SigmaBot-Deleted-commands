import discord
from discord import app_commands
import wikipedia


@client.tree.command(name="wikipedia-search", description="Search an article in Wikipedia.")
@app_commands.describe(search="Type the article name that you want to browse.")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def wikipedia_search(interaction: discord.Interaction, search: str):
    await interaction.response.defer(ephemeral=True)
    try:
        try:
            page = wikipedia.page(search, auto_suggest=True)
        except (wikipedia.DisambiguationError, wikipedia.PageError):
            try:
                suggestions = wikipedia.search(search, results=5)
                if suggestions:
                    found_page = None
                    for suggestion in suggestions:
                        try:
                            found_page = wikipedia.page(suggestion, auto_suggest=False)
                            break
                        except:
                            continue
                    if found_page:
                        page = found_page
                    else:
                        suggestion_text = "\n".join([f"- {s}" for s in suggestions[:5]])
                        await interaction.followup.send(
                            f"No exact article found for '{search}'. Did you mean:\n{suggestion_text}",
                            ephemeral=True
                        )
                        return
                else:
                    await interaction.followup.send(f"No article found for '{search}'.", ephemeral=True)
                    return
            except Exception as e:
                print(f"[ERROR] Wikipedia search fallback error: {e}")
                await interaction.followup.send(f"No article found for '{search}'.", ephemeral=True)
                return
        summary = page.summary[:600]
        embed = discord.Embed(
            title=page.title,
            description=summary + ("..." if len(page.summary) > 600 else ""),
            color=0x2E7D32,
            url=page.url
        )
        embed.set_footer(text="Powered by SigmaBot | Wikipedia")
        await interaction.followup.send(embed=embed, ephemeral=True)
    except wikipedia.exceptions.DisambiguationError as e:
        suggestions = "\n".join([f"- {s}" for s in e.options[:5]])
        await interaction.followup.send(
            f"Multiple articles found for '{search}'. Did you mean:\n{suggestions}",
            ephemeral=True
        )
    except wikipedia.exceptions.PageError:
        await interaction.followup.send(f"No article found for '{search}'.", ephemeral=True)
    except Exception as e:
        print(f"[ERROR] Wikipedia search error: {str(e)}")
        await interaction.followup.send(f"Wikipedia API error. Try again later.", ephemeral=True)
