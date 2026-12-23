from __future__ import annotations

from nonebot import get_bot
from nonebot.adapters.qq import (
    ActionFailed,
    Bot,
    Message,
    MessageSegment,
    QQMessageEvent,
)
from nonebot.log import logger


async def send_msg(
    bot: Bot, event: QQMessageEvent, message: str | Message | MessageSegment
):
    """发送被动消息"""
    try:
        await bot.send(event, message)
    except ActionFailed as af:
        logger.warning(f"消息发送失败， 原因：{af.message}")


async def push_msg(
    message: str | Message | MessageSegment,
    openid: str | None = None,
    group_openid: str | None = None,
):
    """发送主动消息"""
    if openid and group_openid:
        raise ValueError("openid与group_openid只能二选一")
    bot = get_bot()
    assert isinstance(bot, Bot)
    if openid:
        return await bot.send_to_c2c(openid=openid, message=message)
    elif group_openid:
        return await bot.send_to_group(group_openid=group_openid, message=message)
    else:
        raise ValueError("openid与group_openid需要传其中一个")


async def del_group_msg(group_openid: str, msg_id: str):
    bot = get_bot()
    assert isinstance(bot, Bot)
    await bot.delete_group_message(group_openid=group_openid, message_id=msg_id)
