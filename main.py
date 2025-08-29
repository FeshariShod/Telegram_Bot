#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Persian Telegram Bot for @houseInterView channel
Handles welcome messages, help commands, and weekly event schedules
"""

import os
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, JobQueue
import pytz
import asyncio
import requests
import json

from config import BOT_TOKEN, IRAN_TZ
from schedule_data import WEEKLY_SCHEDULE, WELCOME_MESSAGE, HELP_MESSAGE

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class HouseInterViewBot:
    def __init__(self):
        """Initialize the bot with token from environment"""
        self.token = BOT_TOKEN
        if not self.token:
            raise ValueError("Bot token not found in environment variables")
        self.iran_tz = pytz.timezone(IRAN_TZ)
        
    def get_current_iran_time(self):
        """Get current time in Iran timezone"""
        return datetime.now(self.iran_tz)
    
    def get_today_schedule(self):
        """Get today's schedule based on current Iran time"""
        current_time = self.get_current_iran_time()
        day_names = {
            0: "دوشنبه", 1: "سه‌شنبه", 2: "چهارشنبه", 3: "پنج‌شنبه",
            4: "جمعه", 5: "شنبه", 6: "یکشنبه"
        }
        today_persian = day_names[current_time.weekday()]
        return WEEKLY_SCHEDULE.get(today_persian, [])
    
    def find_current_and_next_event(self):
        """Find current and next events"""
        current_time = self.get_current_iran_time()
        today_schedule = self.get_today_schedule()
        
        current_event = None
        next_event = None
        current_hour_minute = current_time.strftime("%H:%M")
        
        # Convert schedule times to datetime objects for comparison
        events_with_datetime = []
        for event in today_schedule:
            event_time = datetime.strptime(event['time'], "%H:%M").replace(
                year=current_time.year,
                month=current_time.month, 
                day=current_time.day,
                tzinfo=self.iran_tz
            )
            events_with_datetime.append((event, event_time))
        
        # Sort events by time
        events_with_datetime.sort(key=lambda x: x[1])
        
        # Find current event (if any is currently running)
        for i, (event, event_time) in enumerate(events_with_datetime):
            if event_time <= current_time:
                # Check if this event is still running (assuming 1 hour duration)
                if current_time <= event_time + timedelta(hours=1):
                    current_event = event
                    # Next event is the next in list, or tomorrow's first event
                    if i + 1 < len(events_with_datetime):
                        next_event = events_with_datetime[i + 1][0]
                    else:
                        next_event = self.get_tomorrow_first_event()
                    break
        
        # If no current event, find the next upcoming event
        if not current_event:
            for event, event_time in events_with_datetime:
                if event_time > current_time:
                    next_event = event
                    break
            
            # If no event today, get tomorrow's first event
            if not next_event:
                next_event = self.get_tomorrow_first_event()
        
        return current_event, next_event
    
    def get_tomorrow_first_event(self):
        """Get tomorrow's first event"""
        current_time = self.get_current_iran_time()
        tomorrow = current_time + timedelta(days=1)
        day_names = {
            0: "دوشنبه", 1: "سه‌شنبه", 2: "چهارشنبه", 3: "پنج‌شنبه",
            4: "جمعه", 5: "شنبه", 6: "یکشنبه"
        }
        tomorrow_persian = day_names[tomorrow.weekday()]
        tomorrow_schedule = WEEKLY_SCHEDULE.get(tomorrow_persian, [])
        
        if tomorrow_schedule:
            return tomorrow_schedule[0]  # First event of tomorrow
        return None
    
    def calculate_time_until_event(self, event_time_str):
        """Calculate minutes until an event"""
        current_time = self.get_current_iran_time()
        
        # Parse event time
        event_hour, event_minute = map(int, event_time_str.split(':'))
        event_datetime = current_time.replace(
            hour=event_hour, minute=event_minute, second=0, microsecond=0
        )
        
        # If event time has passed today, it's tomorrow
        if event_datetime <= current_time:
            event_datetime += timedelta(days=1)
        
        time_diff = event_datetime - current_time
        return int(time_diff.total_seconds() / 60)
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /start command - send welcome message"""
        try:
            await update.message.reply_text(
                WELCOME_MESSAGE,
                parse_mode='HTML'
            )
            logger.info(f"Start command executed for user: {update.effective_user.id}")
        except Exception as e:
            logger.error(f"Error in start command: {e}")
            await update.message.reply_text(
                "❌ خطایی در اجرای دستور رخ داد. لطفاً دوباره تلاش کنید."
            )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /help command - show all available commands"""
        try:
            await update.message.reply_text(
                HELP_MESSAGE,
                parse_mode='HTML'
            )
            logger.info(f"Help command executed for user: {update.effective_user.id}")
        except Exception as e:
            logger.error(f"Error in help command: {e}")
            await update.message.reply_text(
                "❌ خطایی در اجرای دستور رخ داد. لطفاً دوباره تلاش کنید."
            )

    async def schedule_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /schedule command - show weekly event schedule"""
        try:
            current_time = self.get_current_iran_time()
            
            schedule_text = f"📅 <b>برنامه هفتگی رویدادها</b>\n"
            schedule_text += f"🕐 زمان فعلی ایران: {current_time.strftime('%H:%M - %A')}\n\n"
            
            # Add weekly schedule with status indicators
            for day, events in WEEKLY_SCHEDULE.items():
                schedule_text += f"📅 <b>{day}:</b>\n"
                for event in events:
                    # Check if event is completed (add green checkmark)
                    status_indicator = self.get_event_status_indicator(event, day)
                    schedule_text += f"   🕐 {event['time']} - {event['emoji']} {event['name']} {status_indicator}\n"
                schedule_text += "\n"
            
            schedule_text += "⏰ <i>تمام زمان‌ها بر اساس ساعت ایران/تهران می‌باشد</i>"
            
            await update.message.reply_text(
                schedule_text,
                parse_mode='HTML'
            )
            logger.info(f"Schedule command executed for user: {update.effective_user.id}")
        except Exception as e:
            logger.error(f"Error in schedule command: {e}")
            await update.message.reply_text(
                "❌ خطایی در نمایش برنامه رخ داد. لطفاً دوباره تلاش کنید."
            )

    async def today_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /today command - show current day events and time to next event"""
        try:
            current_time = self.get_current_iran_time()
            current_event, next_event = self.find_current_and_next_event()
            
            today_text = f"📅 <b>رویدادهای امروز</b>\n"
            today_text += f"🕐 زمان فعلی ایران: {current_time.strftime('%H:%M')}\n\n"
            
            # Show today's events with status
            today_schedule = self.get_today_schedule()
            if today_schedule:
                for event in today_schedule:
                    status_indicator = self.get_event_status_indicator_for_today(event)
                    today_text += f"🕐 {event['time']} - {event['emoji']} {event['name']} {status_indicator}\n"
            else:
                today_text += "❌ امروز رویدادی برنامه‌ریزی نشده است.\n"
            
            # Show current event
            if current_event:
                today_text += f"\n🔥 <b>رویداد فعلی:</b> {current_event['emoji']} {current_event['name']}\n"
            
            # Show next event and time remaining
            if next_event:
                minutes_to_next = self.calculate_time_until_event(next_event['time'])
                if minutes_to_next > 0:
                    hours = minutes_to_next // 60
                    mins = minutes_to_next % 60
                    if hours > 0:
                        time_text = f"{hours} ساعت و {mins} دقیقه"
                    else:
                        time_text = f"{mins} دقیقه"
                    today_text += f"\n⏰ <b>رویداد بعدی:</b> {next_event['emoji']} {next_event['name']}\n"
                    today_text += f"⌛ <b>زمان باقی‌مانده:</b> {time_text}\n"
            
            await update.message.reply_text(
                today_text,
                parse_mode='HTML'
            )
            logger.info(f"Today command executed for user: {update.effective_user.id}")
        except Exception as e:
            logger.error(f"Error in today command: {e}")
            await update.message.reply_text(
                "❌ خطایی در نمایش رویدادهای امروز رخ داد. لطفاً دوباره تلاش کنید."
            )

    async def next_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /next command - show next upcoming event"""
        try:
            current_event, next_event = self.find_current_and_next_event()
            
            if next_event:
                minutes_to_next = self.calculate_time_until_event(next_event['time'])
                
                next_text = f"⏭ <b>رویداد بعدی</b>\n\n"
                next_text += f"🎮 <b>نام رویداد:</b> {next_event['emoji']} {next_event['name']}\n"
                next_text += f"🕐 <b>زمان:</b> {next_event['time']}\n"
                
                if minutes_to_next > 0:
                    hours = minutes_to_next // 60
                    mins = minutes_to_next % 60
                    if hours > 0:
                        time_text = f"{hours} ساعت و {mins} دقیقه"
                    else:
                        time_text = f"{mins} دقیقه"
                    next_text += f"⌛ <b>زمان باقی‌مانده:</b> {time_text}\n"
                else:
                    next_text += f"🔥 <b>این رویداد در حال اجراست!</b>\n"
                
                next_text += f"\n💡 <i>برای دیدن رویدادهای امروز از دستور /today استفاده کنید</i>"
            else:
                next_text = "❌ رویداد بعدی یافت نشد.\n\n💡 <i>برای دیدن برنامه کامل از دستور /schedule استفاده کنید</i>"
            
            await update.message.reply_text(
                next_text,
                parse_mode='HTML'
            )
            logger.info(f"Next command executed for user: {update.effective_user.id}")
        except Exception as e:
            logger.error(f"Error in next command: {e}")
            await update.message.reply_text(
                "❌ خطایی در نمایش رویداد بعدی رخ داد. لطفاً دوباره تلاش کنید."
            )

    async def rockstar_server_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /rs command - show RockStar MTA Iranian server status"""
        try:
            # Send initial loading message
            loading_msg = await update.message.reply_text("🔄 در حال دریافت اطلاعات سرور...")
            
            # Get all MTA servers
            response = requests.get('https://mtasa-api.com/servers', timeout=10)
            
            if response.status_code != 200:
                await loading_msg.edit_text("❌ خطا در اتصال به API سرور. لطفاً بعداً تلاش کنید.")
                return
                
            servers = response.json()
            
            # Search for RockStar Iranian server
            rockstar_server = None
            search_terms = ['rockstar', 'iranian', 'iran', 'فارسی', 'ایران']
            
            for server in servers:
                server_name = server.get('name', '').lower()
                if any(term in server_name for term in search_terms):
                    rockstar_server = server
                    break
            
            if not rockstar_server:
                # If no specific match found, show general Iranian servers
                iranian_servers = []
                for server in servers:
                    server_name = server.get('name', '').lower()
                    if any(term in server_name for term in ['iran', 'iranian', 'فارسی', 'ایران']):
                        iranian_servers.append(server)
                
                if iranian_servers:
                    server_text = "🎮 <b>سرورهای ایرانی MTA یافت شده:</b>\n\n"
                    for i, server in enumerate(iranian_servers[:5], 1):  # Show max 5 servers
                        status = "🟢 آنلاین" if server.get('playerCount', 0) >= 0 else "🔴 آفلاین"
                        server_text += f"<b>{i}. {server.get('name', 'نامشخص')}</b>\n"
                        server_text += f"🌐 <b>IP:</b> <code>{server.get('ip', 'N/A')}:{server.get('port', 'N/A')}</code>\n"
                        server_text += f"👥 <b>بازیکن‌ها:</b> {server.get('playerCount', 0)}/{server.get('playerSlots', 'N/A')}\n"
                        server_text += f"📡 <b>وضعیت:</b> {status}\n"
                        if server.get('passworded'):
                            server_text += f"🔒 <b>پسورد دار</b>\n"
                        server_text += "\n"
                    
                    server_text += "💡 <i>برای اطلاعات دقیق‌تر، نام سرور مورد نظر را مشخص کنید</i>"
                else:
                    server_text = "❌ سرور RockStar Iranian یافت نشد.\n\n"
                    server_text += f"📊 <b>آمار کلی MTA:</b>\n"
                    total_players = sum(s.get('playerCount', 0) for s in servers)
                    server_text += f"👥 <b>کل بازیکن‌های آنلاین:</b> {total_players:,}\n"
                    server_text += f"🖥 <b>تعداد سرورها:</b> {len(servers)}\n\n"
                    server_text += "💡 <i>اگر نام دقیق سرور را می‌دانید، آن را اعلام کنید</i>"
            else:
                # Found the specific server, show detailed info
                try:
                    # Get detailed server info
                    ase_port = rockstar_server.get('port', 22003) + 123
                    detail_response = requests.get(
                        f"https://mtasa-api.com/server/?ip={rockstar_server.get('ip')}&asePort={ase_port}",
                        timeout=10
                    )
                    
                    if detail_response.status_code == 200:
                        server_details = detail_response.json()
                        players = server_details.get('players', [])
                    else:
                        players = []
                        
                except Exception:
                    players = []
                
                # Format server status
                status = "🟢 آنلاین" if rockstar_server.get('playerCount', 0) >= 0 else "🔴 آفلاین"
                password_status = "🔒 پسورد دار" if rockstar_server.get('passworded') else "🔓 آزاد"
                
                server_text = f"🎮 <b>{rockstar_server.get('name', 'RockStar Iranian Server')}</b>\n\n"
                server_text += f"🌐 <b>آدرس سرور:</b>\n<code>{rockstar_server.get('ip', 'N/A')}:{rockstar_server.get('port', 'N/A')}</code>\n\n"
                server_text += f"📡 <b>وضعیت:</b> {status}\n"
                server_text += f"👥 <b>بازیکن‌ها:</b> {rockstar_server.get('playerCount', 0)}/{rockstar_server.get('playerSlots', 'N/A')}\n"
                server_text += f"🔐 <b>دسترسی:</b> {password_status}\n"
                server_text += f"📋 <b>نسخه:</b> {rockstar_server.get('version', 'نامشخص')}\n\n"
                
                # Show online players if available
                if players and len(players) > 0:
                    server_text += f"👥 <b>بازیکن‌های آنلاین ({len(players)} نفر):</b>\n"
                    for player in players[:10]:  # Show max 10 players
                        ping = player.get('ping', 'N/A')
                        server_text += f"• {player.get('name', 'ناشناس')} ({ping}ms)\n"
                    
                    if len(players) > 10:
                        server_text += f"• ... و {len(players) - 10} بازیکن دیگر\n"
                    server_text += "\n"
                
                server_text += f"🕐 <b>آخرین بروزرسانی:</b> {self.get_current_iran_time().strftime('%H:%M:%S')}\n"
                server_text += f"💡 <i>برای بروزرسانی مجدد دستور /rs را دوباره اجرا کنید</i>"
            
            await loading_msg.edit_text(server_text, parse_mode='HTML')
            logger.info(f"RockStar server command executed for user: {update.effective_user.id}")
            
        except requests.exceptions.Timeout:
            await loading_msg.edit_text("⏱ زمان اتصال به سرور به پایان رسید. لطفاً دوباره تلاش کنید.")
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error in rockstar command: {e}")
            await loading_msg.edit_text("🌐 خطا در اتصال به شبکه. لطفاً اتصال اینترنت خود را بررسی کنید.")
        except Exception as e:
            logger.error(f"Error in rockstar server command: {e}")
            await loading_msg.edit_text("❌ خطایی در دریافت اطلاعات سرور رخ داد. لطفاً دوباره تلاش کنید.")
    
    def get_event_status_indicator(self, event, day):
        """Get status indicator for an event (green checkmark if completed)"""
        current_time = self.get_current_iran_time()
        day_names = {
            "دوشنبه": 0, "سه‌شنبه": 1, "چهارشنبه": 2, "پنج‌شنبه": 3,
            "جمعه": 4, "شنبه": 5, "یکشنبه": 6
        }
        
        # Check if this is today
        if day_names.get(day) == current_time.weekday():
            return self.get_event_status_indicator_for_today(event)
        # Check if this day has already passed this week
        elif day_names.get(day, -1) < current_time.weekday():
            return "✅"
        else:
            return ""
    
    def get_event_status_indicator_for_today(self, event):
        """Get status indicator for today's events"""
        current_time = self.get_current_iran_time()
        event_hour, event_minute = map(int, event['time'].split(':'))
        event_datetime = current_time.replace(
            hour=event_hour, minute=event_minute, second=0, microsecond=0
        )
        
        # Event is completed if it was more than 15 minutes ago
        if current_time > event_datetime + timedelta(minutes=15):
            return "✅"
        elif current_time >= event_datetime:
            return "🔥"  # Currently running
        else:
            return ""

    def setup_notification_jobs(self, job_queue):
        """Setup automated notification jobs for events"""
        try:
            # Check every minute for upcoming events that need 15-minute notifications
            job_queue.run_repeating(
                self.check_for_upcoming_events,
                interval=60,  # Check every minute
                first=10     # Start after 10 seconds
            )
            logger.info("Notification job queue setup completed")
        except Exception as e:
            logger.error(f"Error setting up notification jobs: {e}")
    
    async def check_for_upcoming_events(self, context):
        """Check for events that need 15-minute notifications"""
        try:
            current_time = self.get_current_iran_time()
            today_schedule = self.get_today_schedule()
            
            for event in today_schedule:
                event_hour, event_minute = map(int, event['time'].split(':'))
                event_datetime = current_time.replace(
                    hour=event_hour, minute=event_minute, second=0, microsecond=0
                )
                
                # Calculate time difference
                time_diff = event_datetime - current_time
                minutes_until_event = int(time_diff.total_seconds() / 60)
                
                # Send notification if exactly 15 minutes before event
                if minutes_until_event == 15:
                    await self.send_event_notification(context, event)
                    
        except Exception as e:
            logger.error(f"Error checking for upcoming events: {e}")
    
    async def send_event_notification(self, context, event):
        """Send 15-minute notification for an event"""
        try:
            notification_text = f"⏰ <b>اعلان رویداد</b>\n\n"
            notification_text += f"🎮 <b>15 دقیقه مانده تا:</b>\n"
            notification_text += f"{event['emoji']} <b>{event['name']}</b>\n"
            notification_text += f"🕐 <b>زمان:</b> {event['time']}\n\n"
            notification_text += f"⚡ آماده باشید! رویداد به زودی شروع می‌شود.\n"
            notification_text += f"💡 <i>برای اطلاعات بیشتر از دستور /today استفاده کنید</i>"
            
            # Note: In a real implementation, you would send this to specific chat IDs
            # For now, we'll just log it as the user hasn't specified which groups to send to
            logger.info(f"15-minute notification for event: {event['name']} at {event['time']}")
            logger.info(f"Notification text: {notification_text}")
            
            # TODO: Add actual group chat IDs where notifications should be sent
            # Example: await context.bot.send_message(chat_id=GROUP_CHAT_ID, text=notification_text, parse_mode='HTML')
            
        except Exception as e:
            logger.error(f"Error sending event notification: {e}")

    async def error_handler(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle errors that occur in the bot"""
        logger.error(f"Exception while handling an update: {context.error}")

    def run_bot(self):
        """Start the bot and run it"""
        try:
            # Create application
            application = Application.builder().token(self.token).build()

            # Add command handlers
            application.add_handler(CommandHandler("start", self.start_command))
            application.add_handler(CommandHandler("help", self.help_command))
            application.add_handler(CommandHandler("schedule", self.schedule_command))
            application.add_handler(CommandHandler("today", self.today_command))
            application.add_handler(CommandHandler("next", self.next_command))
            application.add_handler(CommandHandler("rs", self.rockstar_server_command))
            
            # Add error handler
            application.add_error_handler(self.error_handler)
            
            # Setup job queue for automated notifications
            job_queue = application.job_queue
            self.setup_notification_jobs(job_queue)

            # Start the bot
            logger.info("Starting HouseInterView Bot...")
            application.run_polling(allowed_updates=Update.ALL_TYPES)
            
        except Exception as e:
            logger.error(f"Failed to start bot: {e}")
            raise

def main():
    """Main function to run the bot"""
    try:
        bot = HouseInterViewBot()
        bot.run_bot()
    except Exception as e:
        logger.error(f"Bot failed to start: {e}")
        raise

if __name__ == '__main__':
    main()
