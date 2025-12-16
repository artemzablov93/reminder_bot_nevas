from aiogram.types import Message
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext


import asyncio
from datetime import datetime, timedelta
import app.keyboards as kb

Chat_id = -1002374675053
CHAT = 198

router = Router()

class Reminding(StatesGroup):
    theme = State()
    day = State()
    day_time = State()



@router.message(CommandStart())
async def greeting(message: Message):
    await message.reply("Привет", reply_markup=kb.main)
    print(message.chat.id)

@router.message(F.text == "Помощь")
async def help(message: Message):
    await message.reply("Я создаю расписание созвона и напоминаю о них другим участникам.")
    await message.answer("Просто составь расписание", reply_markup=kb.main)

@router.message(F.text == "Составить расписание созвона")
async def schelule(message: Message, state: FSMContext):
    await state.set_state(Reminding.theme)
    await message.answer("Какая тема созвона?")

@router.message(Reminding.theme)
async def schelule_theme(message: Message, state: FSMContext):
    await state.update_data(theme=message.text)
    await state.set_state(Reminding.day)
    await message.answer("В какой день будет проводиться созвон?")

@router.message(Reminding.day)
async def schelule_day(message: Message, state: FSMContext):
    await state.update_data(day=message.text)
    await state.set_state(Reminding.day_time)
    await message.answer("В какое время (часы и минуты, формат HH:MM) будет проводиться созвон?")

async def schedule_reminders(bot, chat_id, theme, call_datetime):
    """Создаём три отложенных напоминания"""
    reminders = [
        (f"Через 24 часа\nСозвон:", call_datetime - timedelta(days=1)),
        (f"Через 3 часа\nСозвон:", call_datetime - timedelta(hours=3)),
        (f"Через 1 час\nСозвон:", call_datetime - timedelta(hours=1)),
        (f"Через 30 минут\nСозвон:", call_datetime - timedelta(minutes=30)),
    ]

    for text, remind_time in reminders:
        delay = (remind_time - datetime.now()).total_seconds()
        if delay > 0:
            asyncio.create_task(send_delayed_message(bot, chat_id, f"{text} {theme}", delay))


async def send_delayed_message(bot, chat_id, text, delay):
    await asyncio.sleep(delay)
    await bot.send_message(message_thread_id=CHAT, chat_id=chat_id, text=text)

@router.message(Reminding.day_time)
async def schedule_day_time(message: Message, state: FSMContext):
    await state.update_data(day_time=message.text)
    data = await state.get_data()

    try:
        call_str = f"{data['day']} {data['day_time']}"
        call_datetime = datetime.strptime(call_str, "%d-%m-%Y %H:%M")
    except ValueError:
        await message.answer("Ошибка! Убедитесь, что дата в формате DD-MM-YYYY и время в HH:MM")
        return

    
    theme = data['theme']


    text = (f"Здравствуйте!\n\n"
            f"Cозвон по теме: {theme}\n"
            f"Дата созвона: {data["day"]}\nВремя: {data["day_time"]}"
            )

    await message.bot.send_message(message_thread_id=CHAT, chat_id=Chat_id, text=text)
    await message.answer(f"Созвон по теме: {theme} запланирован на {data["day"]}")

    await schedule_reminders(message.bot, chat_id=Chat_id, theme=theme, call_datetime=call_datetime)

    await state.clear()
