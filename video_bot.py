import os
import re
import tempfile

import yt_dlp
from telegram import Update
from telegram.ext import (Application, CommandHandler, ContextTypes,
                          MessageHandler, filters)

TOKEN = "8510491005:AAEcXeZYHbvKvEUHH2HMYTkf4aArJlbMN-Q"

URL_PATTERN = re.compile(
    r"(https?://)?(www\.)?(vm\.tiktok\.com|vt\.tiktok\.com|tiktok\.com|instagram\.com)/\S+",
    re.IGNORECASE,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سڵاو! لینکی ڤیدیۆیەکی TikTok یان Instagram بنێرە، "
        "بۆت دادەگرم و بەبێ لۆگۆ بۆت دەنێرمەوە."
    )


async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    match = URL_PATTERN.search(text)

    if not match:
        await update.message.reply_text(
            "تکایە لینکێکی دروستی TikTok یان Instagram بنێرە."
        )
        return

    url = match.group(0)
    status_msg = await update.message.reply_text("چاوەڕێ بکە، لە دادگرتنم...")

    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "%(id)s.%(ext)s")
        ydl_opts = {
            "outtmpl": out_path,
            "format": "mp4/bestvideo+bestaudio/best",
            "quiet": True,
            "noplaylist": True,
            "max_filesize": 50 * 1024 * 1024,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
        except Exception:
            await status_msg.edit_text(
                "نەمتوانی ڤیدیۆکە دابگرم. لینکەکە پشکنینەوە یان دواتر هەوڵ بدەوە."
            )
            return

        if not os.path.exists(filename):
            await status_msg.edit_text("فایلەکە نەدۆزرایەوە، تکایە دواتر هەوڵ بدەوە.")
            return

        file_size = os.path.getsize(filename)
        if file_size > 50 * 1024 * 1024:
            await status_msg.edit_text(
                "ڤیدیۆکە گەورەترە لەوەی تێلیگرام ڕێگای پێبدات (٥٠ مێگابایت)."
            )
            return

        await status_msg.delete()
        with open(filename, "rb") as video_file:
            await update.message.reply_video(video=video_file)


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()