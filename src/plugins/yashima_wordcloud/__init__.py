import asyncio

from nonebot import on_command, require
from nonebot.adapters.qq import Bot, MessageSegment, QQMessageEvent
from nonebot.log import logger

require("nonebot_plugin_chatrecorder")
require("nonebot_plugin_uninfo")
from nonebot_plugin_chatrecorder import get_messages_plain_text
from nonebot_plugin_uninfo import Uninfo

from . import schedule as schedule
from .analyzer import get_wordcloud_img
from .send import send_msg

query = on_command("词云")

latency = on_command("发送延迟")


@query.handle()
async def _(bot: Bot, event: QQMessageEvent, session: Uninfo):
    loop = asyncio.get_running_loop()
    start = loop.time()
    logger.info("查询消息中")
    msgs = await get_messages_plain_text(
        session=session,
        filter_scene=True,  # 当前群聊/私聊
        filter_user=False,
        types=["message"],  # 排除机器人自己的消息
    )
    image = await get_wordcloud_img(msgs)
    logger.info(f"词云生成完成，用时：{loop.time() - start:.2f}s")
    if not image:
        await send_msg(bot, event, MessageSegment.text("词云图片生成失败"))
        await query.finish()
    start2 = loop.time()
    # file_image传file_name可以强制走分片上传，避免上传超时导致无法发送
    await send_msg(bot, event, MessageSegment.file_image(image.getvalue(), "wordcloud"))
    logger.info(f"词云发送完成，用时：{loop.time() - start2:.2f}s")
    await query.finish()


@latency.handle()
async def _(bot: Bot, event: QQMessageEvent):
    loop = asyncio.get_event_loop()
    start = loop.time()
    await send_msg(bot, event, MessageSegment.text("1"))
    end = loop.time()
    await latency.finish(f"用时：{end - start:.2f}s")
