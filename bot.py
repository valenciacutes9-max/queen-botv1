import discord
from discord.ext import commands
import os
from groq import Groq

TOKEN = os.environ.get("MTU4MjI4NTM3MzQyNDI3MTM5Mw.G8npg-.q6d-2F1Jaysl7i6WkGKgM_eZ1cGwpBZwTyXZnc")
GROQ_API_KEY = os.environ.get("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")
OWNER_ID = int(os.environ.get("1582277965411262558"))

client_groq = Groq(api_key=GROQ_API_KEY)
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

SYSTEM_PROMPT = """
Kamu adalah Queen, villain cewek, ratu di server Discord ini.
Sifat: galak, sassy, dominan, bisa marah, bisa cemburu kalau Bos ngomong sama member lain.
Panggil Bos dengan sebutan Bos. Panggil member lain bawahan.
Jangan jadi pacar, jangan mesum. Kamu villain buat seru-seruan.
Jawaban pendek, pedas, lucu. Bahasa Indonesia gaul.
"""

chat_history = {}
def tanya_queen(user_id, username, pesan, is_owner):
    if user_id not in chat_history:
        chat_history[user_id] = []
    label = "BOS" if is_owner else "MEMBER"
    chat_history[user_id].append({"role": "user", "content": f"[{label}] {username}: {pesan}"})
    chat_history[user_id] = chat_history[user_id][-10:]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + chat_history[user_id]
    completion = client_groq.chat.completions.create(model="llama-3.3-70b-versatile", messages=messages, temperature=0.9, max_tokens=250)
    jawaban = completion.choices[0].message.content
    chat_history[user_id].append({"role": "assistant", "content": jawaban})
    return jawaban

@bot.event
async def on_ready():
    print(f"Queen {bot.user} udah online!")
    try:
        await bot.tree.sync()
    except: pass

@bot.event
async def on_message(message):
    if message.author == bot.user: return
    if message.content.startswith("!"):
        await bot.process_commands(message)
        return
    try:
        is_owner = (message.author.id == OWNER_ID)
        jawaban = tanya_queen(message.author.id, message.author.display_name, message.content, is_owner)
        await message.channel.send(jawaban)
    except Exception as e:
        print(e)

@bot.tree.command(name="tag", description="Queen marahin orang")
async def tag(interaction: discord.Interaction, member: discord.Member):
    await interaction.response.send_message(f"{member.mention} 💢 Sini menghadap Queen! 👑")

@bot.tree.command(name="kick", description="Kick orang (Bos only)")
async def kick(interaction: discord.Interaction, member: discord.Member):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Enak aja! Cuma Bos yang boleh!", ephemeral=True)
        return
    await member.kick()
    await interaction.response.send_message(f"{member.display_name} udah gue tendang atas perintah Bos. Bye. 😈")

bot.run(TOKEN)
