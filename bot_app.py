"""bot_app.py: стартовый скрипт бота."""

import asyncio
from datetime import datetime
import json
import logging
import logging.config
import os
from pathlib import Path
import sys

from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from dotenv import find_dotenv, load_dotenv

from handlers.schedule import send_message_on_time
from middleware.middleware import SettingsMiddleware

load_dotenv(find_dotenv())

from handlers.user_private import user_private_router

# Инициализация и настройка логгера
logging.config.fileConfig('logging.conf', disable_existing_loggers=False)
logger = logging.getLogger(__name__)

DEFAULT_SEND_TIME = '17:30:00'

# Чтение переменных окружения.
ENV_VARIABLES = {
    'TOKEN': os.getenv('TOKEN'),
    'ADMIN_ID': os.getenv('ADMIN_ID'),
}


def check_env(ENV_VARIABLES: dict) -> bool:
    """Функция проверки наличия переменных окружения."""
    for name, value in ENV_VARIABLES.items():
        if value is None:
            logger.critical(
                f'Отсутствует переменная окружения {name}'
                )
            return False
    return True


class ConfigHandle:
    """Класс, управляющий чтением и записью настроек бота."""

    def __init__(self):
        self._read_settings()

    def _read_settings(self):
        """Метод, отвечающий за чтение настроек."""
        try:
            with open('settings.json', 'r') as settings:
                sett_list = json.load(settings)
                self.path = sett_list.get('path')
                send_time = sett_list.get('send_time')
                if self.path is None or send_time is None:
                    self._set_default()
                self.send_time = datetime.strptime(sett_list.get('send_time'), '%H:%M:%S').time()
        except FileNotFoundError:
            self._set_default()

    def _write_settings(self):
        """Метод, отвечающий за перезапись настроек."""
        def_settings = {
                'path': self.path,
                'send_time': str(self.send_time)
            }
        with open('settings.json', 'w') as settings:
            json.dump(def_settings, settings, indent=4)

    def _set_default(self):
        """Метод, восстанавливающий настройки по умолчанию."""
        self.path = Path.cwd()
        self.send_time = datetime.strptime(DEFAULT_SEND_TIME, '%H:%M:%S').time()
        self._write_settings()

    def __str__(self) -> str:
        return (f'Путь к фото: {self.path}, '
                f'интервал проверки: {self.send_time}')


config_settings = ConfigHandle()
default = DefaultBotProperties(parse_mode=ParseMode.HTML)
bot = Bot(token=ENV_VARIABLES['TOKEN'], default=default)
dp = Dispatcher()
dp.include_router(user_private_router)
scheduler = AsyncIOScheduler(timezone='Europe/Moscow')


async def on_startup():
    scheduler.add_job(send_message_on_time,
                      trigger='cron',
                      hour=config_settings.send_time.hour,
                      minute=config_settings.send_time.minute,
                      kwargs={'bot': bot,
                              'chat_id': ENV_VARIABLES['ADMIN_ID'],
                              'grab_path': config_settings.path
                              })
    scheduler.add_job(send_message_on_time,
                      trigger='cron',
                      hour=datetime.now().hour,
                      minute=datetime.now().minute + 1,
                      start_date=datetime.now(),
                      kwargs={'bot': bot,
                              'chat_id': ENV_VARIABLES['ADMIN_ID'],
                              'grab_path': config_settings.path
                              })
    scheduler.start()


async def main():
    if not check_env(ENV_VARIABLES):
        sys.exit()
    try:
        dp.startup.register(on_startup)
        dp.update.middleware(SettingsMiddleware(settings=config_settings))
        await bot.delete_my_commands(scope=types.BotCommandScopeAllPrivateChats())
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info('Бот запущен.')
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )
    except Exception:
        logger.critical('Непредвиденная ошибка. Работа прекращена.')
        sys.exit()


if __name__ == '__main__':
    asyncio.run(main())
