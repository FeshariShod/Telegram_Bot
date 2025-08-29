# Overview

A Persian/Farsi Telegram bot designed for the @houseInterView channel that provides welcome messages, help commands, and weekly event scheduling functionality. The bot serves as an information hub for channel subscribers, delivering automated responses and event notifications in Persian language.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Framework
- **Python-based Telegram Bot**: Built using the `python-telegram-bot` library for handling Telegram API interactions
- **Asynchronous Architecture**: Uses async/await patterns for non-blocking bot operations
- **Modular Design**: Separates configuration, main bot logic, and data storage into distinct modules

## Command Handler System
- **Command-based Interface**: Implements `/start`, `/help`, and `/schedule` commands using Telegram's CommandHandler
- **Error Handling**: Comprehensive exception handling with logging and user-friendly error messages
- **Persian Language Support**: Full UTF-8 Persian text support with HTML parsing for rich formatting

## Configuration Management
- **Environment Variables**: Bot token and sensitive data managed through environment variables
- **Timezone Handling**: Configured for Iran/Tehran timezone using pytz library
- **Validation Layer**: Runtime validation of required configuration parameters

## Data Structure
- **Static Content Storage**: Welcome messages, help text, and schedules stored in separate data module
- **Structured Scheduling**: Weekly event data organized in dictionary format for easy access and maintenance

## Logging and Monitoring
- **Comprehensive Logging**: Structured logging with timestamps, log levels, and user activity tracking
- **Error Tracking**: Detailed error logging for debugging and maintenance

# External Dependencies

## Core Libraries
- **python-telegram-bot**: Primary framework for Telegram Bot API integration
- **pytz**: Timezone handling and localization for Iran/Tehran timezone

## Platform Integration
- **Telegram Bot API**: Direct integration with Telegram's messaging platform
- **Replit Environment**: Designed to run on Replit with environment variable support

## Environment Requirements
- **BOT_TOKEN**: Telegram Bot API token (required environment variable)
- **Python Runtime**: Python 3.6+ with UTF-8 encoding support for Persian text handling