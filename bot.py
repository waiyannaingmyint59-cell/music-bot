import logging
import os
import requests
import re
import subprocess
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackContext
from urllib.parse import quote

# Bot Configuration
BOT_TOKEN = os.environ['BOT_TOKEN']

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class MusicBot:
    def __init__(self):
        self.download_path = "./downloads"
        os.makedirs(self.download_path, exist_ok=True)

    async def start_command(self, update: Update, context: CallbackContext):
        welcome_text = """
🎵 Enjoy your music 🎵

/play <song_name> - သီချင်းဖွင့်ရန်
/dl <song_name> - သီချင်းဒေါင်းလုဒ်ရန်
/lyrics <song_name> - သီချင်းစာသားရှာရန်
/status - Bot status ကြည့်ရန်
"""
        await update.message.reply_text(welcome_text)

    def search_youtube(self, query):
        try:
            search_url = f"https://www.youtube.com/results?search_query={quote(query)}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(search_url, headers=headers)
            html = response.text
            
            video_ids = re.findall(r'watch\?v=(\S{11})', html)
            if video_ids:
                video_id = video_ids[0]
                return {
                    'video_id': video_id,
                    'title': query,
                    'url': f'https://youtube.com/watch?v={video_id}'
                }
        except Exception as e:
            logging.error(f"YouTube search error: {e}")
        return None

    async def play_command(self, update: Update, context: CallbackContext):
        if not context.args:
            await update.message.reply_text("❌ သီချင်းနာမည်ထည့်ပေးပါ")
            return
            
        song_name = ' '.join(context.args)
        await update.message.reply_text(f"🔍 **{song_name}** ရှာနေပါတယ်...")
        
        video_info = self.search_youtube(song_name)
        if video_info:
            await update.message.reply_text(f"🎵 **{video_info['title']}**\n\n{video_info['url']}")
        else:
            await update.message.reply_text("❌ သီချင်းရှာမတွေ့ပါ")

    async def dl_command(self, update: Update, context: CallbackContext):
        if not context.args:
            await update.message.reply_text("❌ သီချင်းနာမည်ထည့်ပေးပါ")
            return
            
        song_name = ' '.join(context.args)
        video_info = self.search_youtube(song_name)
        
        if video_info:
            video_id = video_info['video_id']
            download_links = f"""
🎵 **Download Links: {video_info['title']}**

**YouTube:** https://youtube.com/watch?v={video_id}

**Download Services:**
• https://y2mate.com/youtube/{video_id}
• https://9convert.com/youtube/{video_id}
• https://ytmp3.cc/en13/{video_id}
"""
            await update.message.reply_text(download_links, disable_web_page_preview=False)
        else:
            await update.message.reply_text("❌ သီချင်းရှာမတွေ့ပါ")

    async def status_command(self, update: Update, context: CallbackContext):
        status_text = """
🤖 **Bot Status**

**Status:** ✅ Running on Heroku
**Host:** 24/7 Active
**Commands Available:** /play, /dl, /lyrics, /status
"""
        await update.message.reply_text(status_text)

def main():
    music_bot = MusicBot()
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", music_bot.start_command))
    application.add_handler(CommandHandler("play", music_bot.play_command))
    application.add_handler(CommandHandler("dl", music_bot.dl_command))
    application.add_handler(CommandHandler("status", music_bot.status_command))

    print("🎵 Music Bot is running on Heroku...")
    application.run_polling()

if __name__ == "__main__":
    main()