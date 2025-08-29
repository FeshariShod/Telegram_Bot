#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Schedule data and message templates for HouseInterView Telegram Bot
Contains all Persian text, schedules, and bot messages
"""

from config import CHANNEL_NAME

# Welcome message for /start command
WELCOME_MESSAGE = f"""
🎉 <b>به ربات {CHANNEL_NAME} خوش آمدید!</b>

سلام و درود! 👋
به ربات رسمی کانال <b>{CHANNEL_NAME}</b> خوش آمدید.

🎮 این ربات برای اطلاع‌رسانی رویدادهای هفتگی و ارائه اطلاعات مفید طراحی شده است.

📝 برای مشاهده دستورات موجود از دستور /help استفاده کنید.
📅 برای مشاهده برنامه هفتگی رویدادها از دستور /schedule استفاده کنید.

🔔 حتماً عضو کانال {CHANNEL_NAME} شوید تا از آخرین اخبار و رویدادها مطلع شوید!

💫 موفق باشید!
"""

# Help message for /help command
HELP_MESSAGE = """
📋 <b>راهنمای دستورات ربات</b>

دستورات موجود:

🚀 <b>/start</b>
   نمایش پیام خوش‌آمدگویی و معرفی ربات

❓ <b>/help</b>
   نمایش این راهنما و تمام دستورات موجود

📅 <b>/schedule</b>
   نمایش برنامه هفتگی کامل رویدادها با زمان‌های ایران

📆 <b>/today</b>
   نمایش رویدادهای امروز و زمان باقی‌مانده تا رویداد بعدی

⏭ <b>/next</b>
   نمایش رویداد بعدی و زمان دقیق آن

🎮 <b>/rs</b>
   نمایش وضعیت سرور RockStar MTA Iranian و بازیکن‌های آنلاین

⏰ <i>توجه: تمام زمان‌ها بر اساس ساعت ایران/تهران محاسبه می‌شوند</i>

🔔 <i>ربات هر 15 دقیقه قبل از شروع رویدادها اعلان ارسال می‌کند</i>

🔗 کانال ما: @houseInterView
💬 برای پشتیبانی با ادمین‌های کانال تماس بگیرید.
"""

# Weekly schedule data
WEEKLY_SCHEDULE = {
    "شنبه": [
        {"time": "02:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "14:00", "emoji": "📦", "name": "Anbar"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "16:00", "emoji": "🔫", "name": "JetWar"},
        {"time": "18:00", "emoji": "🛢", "name": "Dakal Nafti"},
        {"time": "21:00", "emoji": "🚁", "name": "ICA Cargo"},
        {"time": "22:00", "emoji": "🚩", "name": "Flag"},
    ],
    "یکشنبه": [
        {"time": "02:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "14:00", "emoji": "💰", "name": "Kif Pol"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "16:00", "emoji": "🚂", "name": "Ghatar"},
        {"time": "17:00", "emoji": "🚢", "name": "Keshti"},
        {"time": "20:00", "emoji": "🟥", "name": "FFA Battle"},
        {"time": "22:00", "emoji": "🚚", "name": "Kamion"},
    ],
    "دوشنبه": [
        {"time": "14:00", "emoji": "📦", "name": "Anbar"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "16:00", "emoji": "🔫", "name": "JetWar"},
        {"time": "18:00", "emoji": "🛢", "name": "Dakal Nafti"},
        {"time": "19:00", "emoji": "🟧", "name": "FFA Turf"},
        {"time": "20:00", "emoji": "🟩", "name": "FFA Turf"},
        {"time": "21:00", "emoji": "🚁", "name": "ICA Cargo"},
        {"time": "22:00", "emoji": "🚩", "name": "Flag"},
    ],
    "سه‌شنبه": [
        {"time": "02:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "14:00", "emoji": "💰", "name": "Kif Pol"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "16:00", "emoji": "🚂", "name": "Ghatar"},
        {"time": "17:00", "emoji": "🚢", "name": "Keshti"},
        {"time": "20:00", "emoji": "🟥", "name": "FFA Battle"},
        {"time": "22:00", "emoji": "🚚", "name": "Kamion"},
    ],
    "چهارشنبه": [
        {"time": "14:00", "emoji": "📦", "name": "Anbar"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "16:00", "emoji": "🔫", "name": "JetWar"},
        {"time": "18:00", "emoji": "🛢", "name": "Dakal Nafti"},
        {"time": "19:00", "emoji": "🟧", "name": "FFA Turf"},
        {"time": "20:00", "emoji": "🟩", "name": "FFA Turf"},
        {"time": "21:00", "emoji": "🚁", "name": "ICA Cargo"},
        {"time": "22:00", "emoji": "🚩", "name": "Flag"},
    ],
    "پنج‌شنبه": [
        {"time": "02:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "13:00", "emoji": "🔫", "name": "JetWar"},
        {"time": "14:00", "emoji": "💰", "name": "Kif Pol"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "17:00", "emoji": "🚢", "name": "Keshti"},
        {"time": "21:00", "emoji": "🟥", "name": "FFA Battle"},
        {"time": "22:00", "emoji": "🚚", "name": "Kamion"},
    ],
    "جمعه": [
        {"time": "11:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "13:00", "emoji": "🔫", "name": "JetWar"},
        {"time": "14:00", "emoji": "📦", "name": "Anbar"},
        {"time": "15:00", "emoji": "🚚", "name": "Kamion"},
        {"time": "17:00", "emoji": "🟥", "name": "FFA Battle"},
        {"time": "18:00", "emoji": "🛢", "name": "Dakal Nafti"},
        {"time": "20:00", "emoji": "🚢", "name": "Keshti"},
        {"time": "22:00", "emoji": "🚩", "name": "Flag"},
    ],
}
