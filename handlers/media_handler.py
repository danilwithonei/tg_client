import logging
import aiohttp

from aiogram.exceptions import TelegramAPIError
from aiogram import Router, F, types, Bot
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from states.user_states import MediaStates
from utils.keyboards import get_action_keyboard
from config import settings

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("start_media"))
async def start_media_process(message: types.Message, state: FSMContext):
    await message.answer("📸 Пожалуйста, отправьте фото:")
    await state.set_state(MediaStates.waiting_for_photo)
    logger.info(f"Пользователь {message.from_user.id} начал процесс отправки медиа")


@router.message(StateFilter(MediaStates.waiting_for_photo), F.photo)
async def handle_photo(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(photo_id=photo_id)
    await message.answer("🎬 Теперь отправьте видео:")
    await state.set_state(MediaStates.waiting_for_video)
    logger.info(f"Пользователь {message.from_user.id} отправил фото: {photo_id}")


@router.message(StateFilter(MediaStates.waiting_for_photo))
async def wrong_photo_input(message: types.Message):
    await message.answer("❌ Пожалуйста, отправьте именно фото!")


@router.message(StateFilter(MediaStates.waiting_for_video), F.video)
async def handle_video(message: types.Message, state: FSMContext):
    video_id = message.video.file_id
    await state.update_data(video_id=video_id)

    # Получаем данные о фото из состояния
    data = await state.get_data()
    photo_id = data.get("photo_id")

    # Отправляем подтверждение с клавиатурой
    await message.answer_video(
        video=video_id,
        caption="✅ Видео получено!\nТеперь вы можете нажать кнопку для обработки:",
        reply_markup=get_action_keyboard(),
    )

    await state.set_state(MediaStates.ready_for_action)
    logger.info(f"Пользователь {message.from_user.id} отправил видео: {video_id}")


@router.message(StateFilter(MediaStates.waiting_for_video))
async def wrong_video_input(message: types.Message):
    await message.answer("❌ Пожалуйста, отправьте именно видео!")


@router.message(StateFilter(MediaStates.ready_for_action), F.text == "✅ Обработать")
async def process_media(message: types.Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    photo_id = data.get("photo_id")
    video_id = data.get("video_id")

    if not (photo_id and video_id):
        await message.answer("❌ Произошла ошибка. Пожалуйста, начните заново с /start_media")
        await state.clear()
        return

    try:
        # 1. Получаем file_path для фото и видео
        photo_file = await bot.get_file(photo_id)
        video_file = await bot.get_file(video_id)

        # 2. Скачиваем содержимое файлов
        photo_bytes = await bot.download_file(photo_file.file_path)
        video_bytes = await bot.download_file(video_file.file_path)

        # 3. Отправляем на ваш API как multipart/form-data
        async with aiohttp.ClientSession() as session:
            data = aiohttp.FormData()
            data.add_field("photo", photo_bytes.getvalue(), filename="photo.jpg", content_type="image/jpeg")
            data.add_field("video", video_bytes.getvalue(), filename="video.mp4", content_type="video/mp4")

            async with session.post(settings.API_URL, data=data) as resp:
                if resp.status == 200:
                    await message.answer("✅ Файлы успешно отправлены на обработку!")
                    logger.info(f"Пользователь {message.from_user.id} — файлы отправлены на {settings.API_URL}")
                else:
                    await message.answer("⚠️ Сервер принял файлы, но ответил с ошибкой.")
                    logger.error(f"API error: {resp.status} — {await resp.text()}")

    except TelegramAPIError as e:
        logger.exception("Ошибка Telegram API при скачивании файла")
        await message.answer("❌ Не удалось загрузить медиафайлы с сервера Telegram.")
    except aiohttp.ClientError as e:
        logger.exception("Ошибка при отправке на API")
        await message.answer("❌ Не удалось отправить файлы на сервер. Попробуйте позже.")
    except Exception as e:
        logger.exception("Неизвестная ошибка при обработке медиа")
        await message.answer("❌ Произошла внутренняя ошибка. Обратитесь к разработчику.")

    await state.clear()


@router.message(StateFilter(MediaStates.ready_for_action))
async def wrong_action(message: types.Message):
    await message.answer("Пожалуйста, используйте кнопку для обработки или начните заново с /start_media")
