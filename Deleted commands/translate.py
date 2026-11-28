import discord
from discord import app_commands
import aiohttp


@client.tree.command(name="translate", description="Translate a text to another language.")
@app_commands.describe(
    text="Text to translate...",
    language="Language to translate to (default: English)"
)
@app_commands.choices(language=[
    app_commands.Choice(name="Arabic", value="ar"),
    app_commands.Choice(name="Bulgarian", value="bg"),
    app_commands.Choice(name="Chinese (Simplified)", value="zh-cn"),
    app_commands.Choice(name="Czech", value="cs"),
    app_commands.Choice(name="Danish", value="da"),
    app_commands.Choice(name="Dutch", value="nl"),
    app_commands.Choice(name="English", value="en"),
    app_commands.Choice(name="Filipino", value="tl"),
    app_commands.Choice(name="French", value="fr"),
    app_commands.Choice(name="German", value="de"),
    app_commands.Choice(name="Greek", value="el"),
    app_commands.Choice(name="Hindi", value="hi"),
    app_commands.Choice(name="Hungarian", value="hu"),
    app_commands.Choice(name="Icelandic", value="is"),
    app_commands.Choice(name="Indonesian", value="id"),
    app_commands.Choice(name="Italian", value="it"),
    app_commands.Choice(name="Japanese", value="ja"),
    app_commands.Choice(name="Korean", value="ko"),
    app_commands.Choice(name="Malay", value="ms"),
    app_commands.Choice(name="Norwegian", value="no"),
    app_commands.Choice(name="Polish", value="pl"),
    app_commands.Choice(name="Portuguese", value="pt"),
    app_commands.Choice(name="Romanian", value="ro"),
    app_commands.Choice(name="Russian", value="ru"),
    app_commands.Choice(name="Spanish", value="es")
])
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def translate(interaction: discord.Interaction, text: str, language: app_commands.Choice[str] = None):
    await interaction.response.defer(ephemeral=False)
    target_lang = "en"
    target_display = "English"
    if language:
        target_lang = language.value
        target_display = language.name
    try:
        async with aiohttp.ClientSession() as session:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",
                "tl": target_lang,
                "dt": "t",
                "q": text
            }
            async with session.get(url, params=params) as resp:
                if resp.status != 200:
                    await interaction.followup.send("Translation failed. Please try again later.")
                    return
                data = await resp.json()
                translated_text = ""
                for item in data[0]:
                    if item[0]:
                        translated_text += item[0]
                if not translated_text:
                    await interaction.followup.send("Failed to translate the text. Please try again.")
                    return
                embed = discord.Embed(
                    title="Google Translate",
                    color=None
                )
                embed.add_field(
                    name="Text:",
                    value=f"```\n{text}\n```",
                    inline=False
                )
                embed.add_field(
                    name=f"Translated To {target_display}:",
                    value=f"```\n{translated_text}\n```",
                    inline=False
                )
                embed.set_footer(text=f"Language Selected: {target_display} | Powered by Google Translate")
                await interaction.followup.send(embed=embed)
    except Exception as e:
        print(f"[ERROR] Translate error: {e}")
        await interaction.followup.send("Translation failed. Please try again later.")
