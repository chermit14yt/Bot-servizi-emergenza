import discord
from discord import app_commands
from discord.ext import tasks
import os

# 🌐 WEB SERVER (ANTI-OFFLINE REPLIT)
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot online!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# 🔐 TOKEN (mettilo nei Secrets di Replit)
TOKEN = os.getenv("TOKEN")

# 🔗 ID CANALI
CANALE_RICHIESTE = 1488989667817820180
CANALE_ANNUNCIO = 1488989860940353717

class MyClient(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

client = MyClient()

# =========================
# 📥 /richiesta_ruolo
# =========================
@client.tree.command(name="richiesta_ruolo", description="Invia richiesta ruolo")
@app_commands.describe(
    nome="Il tuo nome",
    cognome="Il tuo cognome",
    nazionalita="La tua nazionalità",
    roblox="Username Roblox",
    prove="Allega una prova"
)
async def richiesta_ruolo(interaction: discord.Interaction,
                         nome: str,
                         cognome: str,
                         nazionalita: str,
                         roblox: str,
                         prove: discord.Attachment):

    canale = client.get_channel(CANALE_RICHIESTE)

    if not canale:
        await interaction.response.send_message("❌ Canale non trovato", ephemeral=True)
        return

    embed = discord.Embed(
        title="📥 Nuova richiesta ruolo",
        color=discord.Color.blue()
    )

    embed.add_field(name="Nome", value=nome)
    embed.add_field(name="Cognome", value=cognome)
    embed.add_field(name="Nazionalità", value=nazionalita, inline=False)
    embed.add_field(name="Roblox", value=roblox, inline=False)
    embed.add_field(name="Utente Discord", value=interaction.user.mention, inline=False)

    embed.set_footer(text="Sistema richieste")

    await canale.send(embed=embed)
    await canale.send(file=await prove.to_file())

    await interaction.response.send_message("✅ Richiesta inviata!", ephemeral=True)

# =========================
# ⚙️ /gestione
# =========================
@client.tree.command(name="gestione", description="Gestione utenti")
@app_commands.describe(
    tipo="licenziamento o salita di rango",
    utente="Utente",
    grado_precedente="Grado precedente",
    grado_attuale="Grado attuale",
    motivazione="Motivazione"
)
async def gestione(interaction: discord.Interaction,
                   tipo: str,
                   utente: discord.Member,
                   grado_precedente: str,
                   grado_attuale: str,
                   motivazione: str):

    embed = discord.Embed(
        title="📋 Gestione Utente",
        color=discord.Color.orange()
    )

    embed.add_field(name="Tipo", value=tipo)
    embed.add_field(name="Utente", value=utente.mention)
    embed.add_field(name="Grado precedente", value=grado_precedente, inline=False)
    embed.add_field(name="Grado attuale", value=grado_attuale, inline=False)
    embed.add_field(name="Motivazione", value=motivazione, inline=False)

    await interaction.response.send_message(embed=embed)

# =========================
# ⏰ MESSAGGIO OGNI ORA
# =========================
@tasks.loop(hours=1)
async def messaggio_automatico():
    canale = client.get_channel(CANALE_ANNUNCIO)
    if canale:
        await canale.send("📢 Per fare richiesta ruoli usa /richiesta_ruolo")

@client.event
async def on_ready():
    print(f"Bot online come {client.user}")
    messaggio_automatico.start()

# ▶️ AVVIO
keep_alive()
client.run(TOKEN)