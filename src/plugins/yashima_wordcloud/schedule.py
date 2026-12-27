from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from nonebot import require
from nonebot.adapters.qq import MessageSegment
from nonebot.adapters.qq.models import PostGroupMessagesReturn
from nonebot.log import logger

require("nonebot_plugin_apscheduler")
require("nonebot_plugin_chatrecorder")
from nonebot_plugin_apscheduler import scheduler
from nonebot_plugin_chatrecorder import get_messages_plain_text

from .analyzer import get_wordcloud_img
from .config import plugin_config
from .send import del_group_msg, push_msg


@scheduler.scheduled_job("cron", hour="4", id="yesterday_wordcloud_job")
async def push_wordcloud():
    logger.info("开始推送词云")
    if not (target_group := plugin_config.wordcloud_target_group):
        logger.warning("未配置目标群，将不推送词云")
        return
    ret = await push_msg(
        MessageSegment.markdown("# 生成昨日词云中...\n***\n请坐和放宽"),
        group_openid=target_group,
    )
    assert isinstance(ret, PostGroupMessagesReturn)
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    yesterday = now - timedelta(days=1)
    msgs = await get_messages_plain_text(
        scene_ids=[target_group],
        time_start=yesterday,
        time_stop=now,
        exclude_user_ids=plugin_config.wordcloud_exclude_users,
        types=["message"],  # 排除机器人自己的消息
    )
    logger.info(f"查询完成，共{len(msgs)}条消息")
    if not msgs:
        logger.warning("没有查询到消息，将不生成词云")
        if ret.id:
            await del_group_msg(target_group, ret.id)
        return
    image = await get_wordcloud_img(msgs)
    if not image:
        logger.warning("词云图片生成失败")
        if ret.id:
            await del_group_msg(target_group, ret.id)
        return
    await push_msg(
        MessageSegment.file_image(image.getvalue(), "wordcloud"),
        group_openid=target_group,
    )
