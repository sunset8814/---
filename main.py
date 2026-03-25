import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage

API_TOKEN = '8718258079:AAFzug1K2gDpcFoFWBzM8rccChmzJ-ibYwE'

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

user_notes = {}

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="+ Добавить напоминание")],
        [KeyboardButton(text="📂 Мои заметки")],
        [KeyboardButton(text="❌ Очистить")]
    ],
    resize_keyboard=True
)

class NoteState(StatesGroup):
    waiting_for_time = State()
    waiting_for_text = State()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Привет! Я аноним блокнот.\n"
        "Сохраняю твои мысли и возвращаю их в будущее ⏳",
        reply_markup=main_kb
    )



@dp.message(F.text == "+ Добавить напоминание")
async def add_note(message: types.Message, state: FSMContext):
    await message.answer("⏱ Введи время в секундах:")
    await state.set_state(NoteState.waiting_for_time)


@dp.message(NoteState.waiting_for_time)
async def get_time(message: types.Message, state: FSMContext):
    try:
        delay = int(message.text)
        if delay <= 0:
            raise ValueError

        await state.update_data(delay=delay)
        await message.answer("📝 Теперь введи текст заметки:")
        await state.set_state(NoteState.waiting_for_text)

    except:
        await message.answer("❗ Введи корректное число (секунды)")


@dp.message(NoteState.waiting_for_text)
async def get_text(message: types.Message, state: FSMContext):
    data = await state.get_data()
    delay = data["delay"]
    text = message.text
    chat_id = message.chat.id

    # сохраняем
    user_notes.setdefault(chat_id, []).append(text)

    await message.answer(f"✅ Сохранено! Напомню через {delay} сек ⏳")

    asyncio.create_task(send_delayed_message(chat_id, text, delay))

    await state.clear()


async def send_delayed_message(chat_id, text, delay):
    await asyncio.sleep(delay)
    await bot.send_message(chat_id, f"⏰ Напоминание:\n{text}")

@dp.message(F.text == "📂 Мои заметки")
async def show_notes(message: types.Message):
    notes = user_notes.get(message.chat.id, [])

    if not notes:
        await message.answer("📭 У тебя пока нет заметок")
        return

    text = "📂 Твои заметки:\n\n"
    for i, note in enumerate(notes, 1):
        text += f"{i}. {note}\n"

    await message.answer(text)


@dp.message(F.text == "❌ Очистить")
async def clear_notes(message: types.Message):
    user_notes[message.chat.id] = []
    await message.answer("🗑 Все заметки удалены")

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())