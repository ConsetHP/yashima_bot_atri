"""参考https://github.com/he0119/nonebot-plugin-wordcloud/blob/main/nonebot_plugin_wordcloud/analyzer.py"""

import asyncio
import concurrent.futures
import re
from collections import Counter
from functools import partial
from io import BytesIO
from typing import TYPE_CHECKING

import rjieba
from emoji import replace_emoji
from wordcloud import WordCloud

if TYPE_CHECKING:
    from collections.abc import Iterable

from .config import global_config, load_word_file, plugin_config


def remove_unnessasary_messages(msg: str) -> str:
    """过滤无效的消息（磁链，网址）"""
    # 去除 \u200b （零宽空格）
    msg = re.sub(r"\u200B", "", msg)
    # 去除 emoji
    # https://github.com/carpedm20/emoji
    msg = replace_emoji(msg)
    # 去除使用了b站复制链接功能产生的消息
    bilibili_shared_description = r"【.+?-哔哩哔哩】"
    bili_pattern = re.compile(bilibili_shared_description)
    msg = bili_pattern.sub("", msg)
    # 去除网址
    # https://stackoverflow.com/a/17773849/9212748
    url_expr = r"(https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|www\.[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9]+\.[^\s]{2,}|www\.[a-zA-Z0-9]+\.[^\s]{2,})"
    url_pattern = re.compile(url_expr)
    msg = url_pattern.sub("", msg)
    # 去除磁力链接
    magnet_expr = r"magnet:\?[a-zA-Z0-9=&:.%+-]+"
    magnet_pattern = re.compile(magnet_expr)
    msg = magnet_pattern.sub("", msg)
    return msg


def exclude_special_msg(msg: str) -> str:
    def exclude_forward_msg(msg: str) -> str:
        if msg.startswith("[群聊的聊天记录]"):
            return ""
        return msg

    def exclude_app_card(msg: str) -> str:
        if msg.startswith("[卡片消息]"):
            return ""
        return msg

    msg = exclude_forward_msg(msg)
    msg = exclude_app_card(msg)
    return msg


def _get_userdict() -> set[str]:
    return load_word_file("userdict.txt")


def _get_stopwords() -> set[str]:
    return load_word_file("stopwords.txt")


def analyse_message(msg: str) -> dict[str, float]:
    """
    分析消息
    分词，并统计词频
    """
    segmenter = rjieba.Jieba()
    userdict = _get_userdict()
    _add_userdict(userdict, segmenter)
    words = segmenter.cut(msg, False)
    return _count_words(words)


def _add_userdict(userdict: set[str], segmenter: rjieba.Jieba):
    for per_word in userdict:
        if not segmenter.has_word(per_word):
            segmenter.add_word(per_word, None, None)


def _count_words(words: "Iterable[str]") -> dict[str, float]:
    stopwords = _get_stopwords()
    counter = Counter(word for word in _iter_valid_words(words, stopwords))
    return {word: float(count) for word, count in counter.items()}


def _iter_valid_words(
    words: "Iterable[str]",
    stopwords: set[str],
) -> "Iterable[str]":
    for word in words:
        word = word.strip()
        if (
            word
            and len(word) >= 2
            and word not in stopwords
            and any(char.isalnum() for char in word)
        ):
            yield word


def _render_wordcloud(frequency: dict[str, float]):
    wordcloud_options = {}
    wordcloud_options.update(plugin_config.wordcloud_options)
    wordcloud_options.setdefault("width", plugin_config.wordcloud_width)
    wordcloud_options.setdefault("height", plugin_config.wordcloud_height)

    wordcloud_options.setdefault("font_path", plugin_config.wordcloud_font_path)
    wordcloud_options.setdefault(
        "background_color", plugin_config.wordcloud_background_color
    )
    wordcloud_options.setdefault("colormap", plugin_config.wordcloud_colormap)
    wordcloud = WordCloud(**wordcloud_options)
    image = wordcloud.generate_from_frequencies(frequency).to_image()
    image_bytes = BytesIO()
    image.save(image_bytes, format="PNG")
    image.close()
    return image_bytes


async def get_wordcloud_img(messages: list[str]) -> BytesIO | None:
    """分析消息并渲染词云图片"""
    command_start = tuple(i for i in global_config.command_start if i)
    combined = " ".join(
        exclude_special_msg(per_message)
        for per_message in messages
        if not per_message.startswith(command_start)
    )
    jieba_messages = remove_unnessasary_messages(combined)
    # 分析消息。分词，并统计词频
    frequency = analyse_message(jieba_messages)
    loop = asyncio.get_running_loop()
    pfunc = partial(_render_wordcloud, frequency)
    with concurrent.futures.ThreadPoolExecutor() as pool:
        return await loop.run_in_executor(pool, pfunc)
