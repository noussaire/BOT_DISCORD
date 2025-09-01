import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True

# ⚠️ IMPORTANT : Remplacez par l'ID de votre serveur Discord
GUILD_ID = 1335190214561239072  # ← REMPLACEZ PAR VOTRE ID DE SERVEUR !

class AnnounceBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=intents)

    async def setup_hook(self):
        """Synchronisation des commandes au démarrage"""
        print("🔄 Synchronisation des commandes slash...")
        guild = discord.Object(id=GUILD_ID)
        synced = await self.tree.sync(guild=guild)
        print(f"✅ {len(synced)} commandes synchronisées sur le serveur")

    async def on_ready(self):
        print(f"\n🎯 {self.user} est connecté !")
        print(f"📊 Serveurs: {len(self.guilds)}")
        print("💡 Testez avec /test pour vérifier !")
        print("=" * 40)

bot = AnnounceBot()

# Configuration
CANAL_ANNONCE_ID = 1335190214561239079
ADMINS = [843123642778517565,1034927518429483120]  # Ajoutez votre ID ici aussi !

# 🧪 COMMANDE TEST
@bot.tree.command(name="test", description="🧪 Tester si le bot répond correctement")
async def test_command(interaction: discord.Interaction):
    print(f"🧪 Commande /test exécutée par {interaction.user}")
    await interaction.response.defer(ephemeral=True)

    embed = discord.Embed(
        title="✅ **TEST RÉUSSI !**",
        description="🎉 Le bot fonctionne parfaitement !",
        color=0x00ff00,
        timestamp=datetime.now()
    )
    embed.add_field(name="🏓 **Latence**", value=f"`{round(bot.latency * 1000)}ms`", inline=True)
    embed.add_field(name="👤 **Utilisateur**", value=f"{interaction.user.mention}", inline=True)
    embed.add_field(name="🌐 **Serveur**", value=f"`{interaction.guild.name}`", inline=True)
    embed.add_field(name="🤖 **Statut Bot**", value="`🟢 Opérationnel`", inline=True)
    embed.add_field(name="💾 **Commandes**", value="`Synchronisées`", inline=True)
    embed.add_field(name="⚡ **Réponse**", value="`Instantanée`", inline=True)

    embed.set_footer(text="Test effectué avec succès !")
    embed.set_thumbnail(url=bot.user.display_avatar.url)

    await interaction.followup.send(embed=embed, ephemeral=True)
    print("✅ Réponse envoyée avec succès")

# 🎯 COMMANDE ANNONCE
@bot.tree.command(name="annonce", description="🎯 Créer une annonce stylée")
@app_commands.describe(
    type_annonce="🎨 Style de l'annonce",
    texte="📝 Contenu de l'annonce"
)
@app_commands.choices(type_annonce=[
    app_commands.Choice(name="📢 Normal", value="normal"),
    app_commands.Choice(name="🚨 Important", value="important"),
    app_commands.Choice(name="🎉 Événement", value="event")
])
async def annonce_command(interaction: discord.Interaction, type_annonce: app_commands.Choice[str], texte: str):
    print(f"📢 Commande /annonce exécutée par {interaction.user}")

    if interaction.user.id not in ADMINS:
        await interaction.response.defer(ephemeral=True)
        embed_error = discord.Embed(
            title="❌ **ACCÈS REFUSÉ**",
            description="Seuls les administrateurs peuvent utiliser cette commande !",
            color=0xe74c3c
        )
        await interaction.followup.send(embed=embed_error, ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    canal = bot.get_channel(CANAL_ANNONCE_ID)
    if not canal:
        await interaction.followup.send("❌ Canal d'annonce introuvable !", ephemeral=True)
        return

    colors = {'normal': 0x3498db, 'important': 0xe74c3c, 'event': 0x9b59b6}
    emojis = {'normal': '📢', 'important': '🚨', 'event': '🎉'}

    color = colors.get(type_annonce.value, 0x3498db)
    emoji = emojis.get(type_annonce.value, '📢')

    embed = discord.Embed(
        title=f"{emoji} **{type_annonce.name.upper()}**",
        description=f"```\n{texte}\n```",
        color=color,
        timestamp=datetime.now()
    )
    embed.set_footer(
        text=f"📤 Par {interaction.user.display_name}",
        icon_url=interaction.user.display_avatar.url
    )

    separateur = "✨" + "═" * 46 + "✨"
    annonce_msg = await canal.send(content=separateur, embed=embed)

    for reaction in ['👍', '❤️', '🔥']:
        await annonce_msg.add_reaction(reaction)

    confirmation = discord.Embed(
        title="✅ **ANNONCE ENVOYÉE !**",
        description=f"🎯 **Type:** {type_annonce.name}\n📍 **Canal:** {canal.mention}",
        color=0x00ff00
    )
    await interaction.followup.send(embed=confirmation, ephemeral=True)
    print("✅ Annonce envoyée avec succès")

# 📚 COMMANDE AIDE
@bot.tree.command(name="aide", description="📖 Guide d'utilisation du bot")
async def aide_command(interaction: discord.Interaction):
    print(f"📚 Commande /aide exécutée par {interaction.user}")
    await interaction.response.defer(ephemeral=True)

    embed = discord.Embed(
        title="🎯 **GUIDE DU BOT**",
        description="Voici toutes les commandes disponibles :",
        color=0x9b59b6
    )
    embed.add_field(
        name="🎨 **Commandes**",
        value="""
        `/test` - Tester le bot
        `/annonce` - Créer une annonce
        `/aide` - Afficher ce guide
        `/sync` - Resynchroniser les commandes
        """,
        inline=False
    )
    await interaction.followup.send(embed=embed, ephemeral=True)

# 🔄 COMMANDE DE SYNCHRONISATION
@bot.tree.command(name="sync", description="🔄 Forcer la synchronisation des commandes")
async def sync_command(interaction: discord.Interaction):
    if interaction.user.id not in ADMINS:
        await interaction.response.defer(ephemeral=True)
        await interaction.followup.send("❌ Réservé aux admins !", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    guild = discord.Object(id=GUILD_ID)
    synced = await bot.tree.sync(guild=guild)
    await interaction.followup.send(f"✅ {len(synced)} commandes synchronisées sur ce serveur !", ephemeral=True)

bot.run(os.getenv("DISCORD_TOKEN"))
