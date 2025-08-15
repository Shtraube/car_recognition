from pathlib import Path

from aiogram import Bot
from aiogram.types import FSInputFile

from logic.car_recognition import get_result


async def send_message_on_time(bot: Bot, chat_id: str, grab_path: str):
    message = get_result(grab_path)
    await bot.send_message(chat_id, message)
    res_image = Path('result_img.png')
    if res_image.exists():
        answer_image = FSInputFile(res_image)
        await bot.send_photo(chat_id, answer_image)
