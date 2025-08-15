"""handlers/user_private.py: обработчики команд пользователя."""

from pathlib import Path

from aiogram import F, types, Router
from aiogram.filters import CommandStart, Command, or_f
from aiogram.types import FSInputFile

from filters.base_filters import ChatTypeFilter
from logic.car_recognition import get_result

user_private_router = Router()
user_private_router.message.filter(ChatTypeFilter(['private']))


@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer(
        ('Введите команду /report для получения последнего отчёта с '
         'камеры наблюдения'))


@user_private_router.message(or_f(Command('report'),
                                  (F.text.lower().startswith('рапорт'))))
async def report_cmd(message: types.Message, settings):
    message_text = get_result(settings.path)
    await message.answer(message_text)
    res_image = Path('result_img.png')
    if res_image.exists():
        answer_image = FSInputFile(res_image)
        await message.answer_photo(answer_image)


# @user_private_router.message(F.sticker)
# async def some_sticker(message: types.Message):
#     await message.answer_sticker(STICKERS['response'])


# @user_private_router.message((F.text.lower().contains('экстерминатус')) | (F.text.lower().contains('exterminatus')))
# async def final_message(message: types.Message):
#     await message.answer_sticker(STICKERS['exterminatus'])
