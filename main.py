import discord
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

# 設定
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
ALLOWED_CHANNEL_ID = int(os.getenv('ALLOWED_CHANNEL_ID')) # 環境変数から取得

# Gemini初期化
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-flash-latest')
chat_sessions = {}

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # チャンネル制限
    if message.channel.id != ALLOWED_CHANNEL_ID:
        return

    # メンションされた時のみ反応
    if client.user.mentioned_in(message):
        if message.channel.id not in chat_sessions:
            chat_sessions[message.channel.id] = model.start_chat(history=[])
        
        chat = chat_sessions[message.channel.id]

        async with message.channel.typing():
            try:
                # メンション部分を除去
                prompt = message.content.replace(f'<@!{client.user.id}>', '').replace(f'<@{client.user.id}>', '').strip()
                if not prompt: prompt = "こんにちは" # 空の場合の対策

                response = chat.send_message(prompt)
                await message.reply(response.text[:2000])
            except Exception as e:
                await message.reply(f"エラー: {e}")

# Render等で動かすためのダミーサーバー（これがないとRenderで落ちることがあります）
from flask import Flask
from threading import Thread
app = Flask('')
@app.route('/')
def home(): return "Bot is alive!"
def run(): app.run(host='0.0.0.0', port=8080)
Thread(target=run).start()

client.run(DISCORD_TOKEN)