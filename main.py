from os import getenv
import asyncio
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from handlers.route import  router
from handlers.route import  notifier
from database.models import async_main  

load_dotenv()
TOKEN = getenv("BOT_TOKEN")

dp = Dispatcher()
dp.include_router(router)



async def main():
    await async_main()
    bot = Bot(token=TOKEN) 

    asyncio.create_task(notifier(bot))
    print("Starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
