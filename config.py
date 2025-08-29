#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration file for HouseInterView Telegram Bot
Contains bot settings and environment variables
"""

import os

# Bot Token from environment variables
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Timezone configuration
IRAN_TZ = "Asia/Tehran"

# Channel information
CHANNEL_NAME = "@houseInterView"

# Bot configuration
BOT_USERNAME = "HouseInterViewBot"

# Validate required environment variables
if not BOT_TOKEN:
    raise ValueError(
        "BOT_TOKEN environment variable is required. "
        "Please set it in your environment or Replit secrets."
    )
