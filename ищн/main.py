import asyncio
import logging
import os
from contextlib import suppress

from aiohttp import web
from aiogram import Bot, Dispatcher

from config import API_TOKEN
from handlers import router


async def health_handler(_: web.Request) -> web.Response:
    return web.Response(text="ok")


async def run_health_server() -> None:
    port = os.getenv("PORT")
    if not port:
        await asyncio.Event().wait()
        return

    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/health", health_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(port))
    await site.start()

    try:
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()


async def run_bot() -> None:
    if not API_TOKEN:
        raise ValueError("Set BOT_TOKEN environment variable before running the bot.")

    bot = Bot(token=API_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    await dp.start_polling(bot)


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    bot_task = asyncio.create_task(run_bot())
    web_task = asyncio.create_task(run_health_server())

    done, pending = await asyncio.wait(
        {bot_task, web_task},
        return_when=asyncio.FIRST_EXCEPTION,
    )

    for task in pending:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

    for task in done:
        exc = task.exception()
        if exc:
            raise exc


if __name__ == "__main__":
    asyncio.run(main())
