from typing import Any

from nonebot import get_driver, get_plugin_config, require

require("nonebot_plugin_localstore")
import nonebot_plugin_localstore as store
from pydantic import BaseModel


class Config(BaseModel, arbitrary_types_allowed=True):
    wordcloud_target_group: str = ""
    wordcloud_options: dict[str, Any] = {}
    wordcloud_width: int = 1080
    wordcloud_height: int = 1080
    wordcloud_background_color: str = "white"
    wordcloud_font_path: str = ""
    wordcloud_colormap: str = "viridis"
    wordcloud_exclude_users: list[str] = []


def load_word_file(filename: str) -> set[str]:
    path = store.get_config_file("yashima_wordcloud", filename)
    with path.open("r", encoding="utf8") as f:
        return {
            line.split()[0].strip()
            for line in f
            if line.strip() and not line.lstrip().startswith("#")
        }


plugin_config = get_plugin_config(Config)
global_config = get_driver().config
