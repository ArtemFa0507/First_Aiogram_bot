import asyncio

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, 
    CallbackQuery,
    ReplyKeyboardMarkup, 
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardRemove
)

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Awaitable,Dict, Any
import database.requests as rq
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import Bot
import aiohttp

router = Router()


subscribers = set()
async def notifier(bot:Bot):
    while True:
        if subscribers:
            for user_id in list(subscribers):
                try:
                    await bot.send_message(user_id, "Це розсилка для підписників!")
                except Exception as e:
                    pass
                    
        await asyncio.sleep(10)


@router.message(Command("start"))
async def start(message:Message):
    await message.answer(text="Привіт! Я тестовий бот для демонстрації можливостей aiogram 3.0.\n"
    "Команди:\n"
    "/subscribe - підписатися на розсилку\n"
    "/unsubscribe - відписатися від розсилки\n"
    "/subscribers - кількість підписників")


@router.message(Command("subscribe"))
async def subscribe(message:Message):
    subscribers.add(message.from_user.id)
    await message.answer("Ви підписалися на розсилку!")

@router.message(Command("unsubscribe"))
async def unsubscribe(message:Message):
    subscribers.discard(message.from_user.id)
    await message.answer("Ви відписалися від розсилки!")

@router.message(Command("subscribers"))
async def count_subscribers(message:Message):
    await message.answer(f"Кількість підписників: {len(subscribers)}")