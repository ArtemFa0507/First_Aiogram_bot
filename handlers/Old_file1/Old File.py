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
class ExampleMiddleware(BaseMiddleware):
    async def __call__(self
                       , handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
                       event: TelegramObject,
                       data: Dict[str, Any]) -> Any:
        print("ExampleMiddleware: до обробника")
        result = await handler(event, data)
        print("ExampleMiddleware: після обробника")
        return result
    

router = Router()



router.message.outer_middleware(ExampleMiddleware())


class Reg(StatesGroup):
    name = State()
    number = State()





def get_main_reply_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Про бота"),KeyboardButton(text="Наш сайт")],
            [KeyboardButton(text="Старт"), KeyboardButton(text="Допомога")],
        ],
        resize_keyboard= True
    )
    return keyboard


def get_main_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text = "Відкрити сайт",url = "https://www.youtube.com/watch?v=QlQlH-PRQBU")],
            [InlineKeyboardButton(text="Детальніше", callback_data="info_more")],
        ]
    )
    return keyboard

def get_main_number_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Надіслати номер телефону", request_contact=True)],
        ],
        resize_keyboard= True
    )
    return keyboard

async def categories():
    all_categories = await rq.get_categories()
    keyboard =  InlineKeyboardBuilder()
    for category in all_categories:
        keyboard.add(InlineKeyboardButton(text=category.name, callback_data=f"category_{category.id}"))
    keyboard.add(InlineKeyboardButton(text="Головне меню", callback_data="main_menu"))
    return keyboard.adjust(2).as_markup()


@router.callback_query(lambda c: c.data == "info_more")
async def proccess_more_info(callback):
    await callback.message.answer("Детальніша інформація на нашому сайті: <a href='https://freelancehunt.com/my'>Гроші.com.ua</a>",
                                  parse_mode = "HTML")
    await callback.answer()

@router.message(Command("start"))
@router.message(F.text == "Старт")
async def start(message: Message, state: FSMContext):
    await rq.set_user(message.from_user.id)
    await message.answer("Привіт! <b>/Я</b> простий бот для тебе\n\nПройди анкетування перед початком\n\nВкажи Своє ім'я:"
                         ,parse_mode = "HTML",
                         reply_markup=ReplyKeyboardRemove())
    await state.set_state(Reg.name)



   

@router.message(Reg.name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Вкажи свій номер телефону:",
                         reply_markup=get_main_number_keyboard())
    await state.set_state(Reg.number)

@router.message(Reg.number, F.contact)
async def reg_contact(message: Message, state: FSMContext):
    await state.update_data(number=message.contact.phone_number)
    data = await state.get_data()
    await message.answer("Дякую за анкетування!")
    await message.answer(f"Ти успішно зареєстрований!\n\nІм'я: {data['name']}\nНомер телефону: {data['number']}",
                         reply_markup=get_main_reply_keyboard())
    await state.clear()
    
    
@router.message(Reg.number, F.contact)
async def reg_contact(message: Message, state: FSMContext):
    await message.answer('Відправте контакт за допомгою кнокпи нижче.',
    reply_markup=get_main_number_keyboard())



@router.message(Command("help"))
@router.message(F.text == "Допомога")
async def help(message: Message):
    await message.answer("*Команди*: \n/start - запустити бот \n/help - спсиок команд\n/about - про нас\n/site - наш сайт"
                         ,parse_mode = "Markdown",
                         reply_markup=get_main_reply_keyboard())


@router.message(Command("about"))
@router.message(F.text == "Про бота")
async def about(message: Message):
    await message.answer(f"Це команда про бота.Твоє ім'я:{message.from_user.first_name}",
                         reply_markup=get_main_reply_keyboard())
    

@router.message(Command("site"))
@router.message(F.text == "Наш сайт")
async def site(message: Message):
    await message.answer("Наш сайт: <a href='https://freelancehunt.com/my'>Гроші.com.ua</a> "
                         ,parse_mode = "HTML",
                         reply_markup=get_main_inline_keyboard())

@router.message(F.photo)
async def cmd_fhoto(message : Message):
    await message.answer(f"Ви надіслали фото!\n\nЙого id: {message.photo[-1].file_id}")
    await message.answer_photo(photo=message.photo[-2].file_id)                      


@router.message()
async def message(message: Message):
    await message.answer("Привіт! вкажи команду\n*Команди*:\n/help - спсиок команд\n/about - про нас\n/site - наш сайт"
                         ,parse_mode = "Markdown",
                         reply_markup=get_main_inline_keyboard())


@router.message(F.animation)
async def cmd_animation(message: Message):
    animation = message.animation
    await message.answer_animation(animation.file_id, caption=f"Ви надіслали анімацію!\n\nЙого id: {message.animation.file_id}")


@router.message(F.document)
async def cmd_document(message: Message, bot:Bot):
    document = message.document
    file_id = document.file_id
    file = await bot.get_file(file_id)
    file_path = file.file.path
    local_path = f"files/{document.file_name}"
    await bot.download_file(file_path, local_path)
    await message.answer(f"Ви надіслали документ!\n\nЙого id: {file_id}\n\nФайл збережено за шляхом: {local_path}")
from aiogram.types import FSInputFile

@router.message(Command("File"))
async def send_file(message: Message, bot: Bot):
    file =FSInputFile("files/Example.txt")
    await message.answer_document(file, caption="Ось ваш файл!")


async def get_product(product_id):
    url = f"https://fakestoreapi.com/products/{product_id}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                return await response.json()
            else:
                return None

@router.message(Command("start"))
async def start(message:Message):
    await message.answer(text="Привіт! Я тестовий бот для демонстрації можливостей aiogram 3.0.")

@router.message(Command("product"))
async def product(message:Message):
    parts = message.text.strip().split()
    if len(parts) !=2:
        await message.answer("Будь ласка, вкажіть ID продукту. Наприклад: /product 1")
        return
    product_id = parts[1]
    if not product_id.isdigit():
        await message.answer("ID продукту має бути числом.")
        return
    await message.answer("Завантаження інформації про продукт...")
    try:
        product = await get_product(int(product_id))
    except Exception:
        await message.answer("Помилка при отриманні даних про продукт. Спробуйте ще раз пізніше.")
        return
    if product is None:
        await message.answer("Продукт не знайдено.")
        return
    title = product.get("title", "Немає назви")
    price = product.get("price", "Немає ціни")
    description = product.get("description", "Немає опису")
    category = product.get("category", "Немає категорії")
    text = f"Назва: {title}\nЦіна: ${price}\nКатегорія: {category}\nОпис: {description}"
    await message.answer(text)