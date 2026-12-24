<div align="center">
<img alt="icon.png" height="206" src="icon.png"/>
<h1 align="center" style="margin-top: 0">YASHIMA ATRI</h1>
<p align="center">
<strong>ヤシマ作戦指揮部専用の高性能ロボっこ</strong>
</p>

![GitHub License](https://img.shields.io/github/license/ConsetHP/yashima_bot_atri)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/charliermarsh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![Static Badge](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=ffdf76)

</div>

## Notice

Even though the project name has contained "ATRI", but please be aware that this project has nothing to do with [ATRI](https://github.com/Kyomotoi/ATRI)

## Introduction

A QQ-bot that dedicates to a specific QQ channel, originated from [kusa_bot](https://github.com/VonXXGhost/kusa_bot_none) and developed based on [NoneBot2](https://github.com/nonebot/nonebot2)

## Features

- Work in progress ...

## Dependency

- Work in progress ...

## Configuration
See [NoneBot dotenv 配置文件](https://nonebot.dev/docs/appendices/config#dotenv-%E9%85%8D%E7%BD%AE%E6%96%87%E4%BB%B6). Below are some nessasary configurations in your `.env.{ENVIRONMENT}`
***
NoneBot Plugin ORM
```dotenv
# 数据库地址
SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///data/saves/dev.db
# log sql语句，debug用
SQLALCHEMY_ECHO=false
# 迁移脚本目录路径
ALEMBIC_VERSION_LOCATIONS='{
    "yashima_wordcloud": "src/yashima_wordcloud/migrations"
}'
```
***
NoneBot Plugin LocalStore
```dotenv
# config data cache存储在当前工作空间下
LOCALSTORE_USE_CWD=true
```
***
NoneBot Plugin ChatRecorder
```dotenv
# 是否记录机器人自己发送的消息
CHATRECORDER_RECORD_SEND_MSG=false
```
***
Yashima Wordcloud
```dotenv
# 词云字体路径
WORDCLOUD_FONT_PATH="data/fonts/your font.otf"
# 目标群聊openid，不是QQ群号
WORDCLOUD_TARGET_GROUP="group openid can be found in stdout logs as long as the bot is connected and someone has sent a message in your group"
```
***
NoneBot QQ Adapter
```dotenv
DRIVER=~httpx+~websockets
QQ_BOTS='
[
  {
    "id": "your bot id",
    "token": "your bot token",
    "secret": "your bot secret",
    "intent": {
      "guilds": false,
      "guild_members": false,
      "guild_messages": false,
      "guild_message_reactions": false,
      "direct_message": false,
      "open_forum_event": false,
      "audio_live_member": false,
      "group_members": true,
      "c2c_group_at_messages": true,
      "interaction": true,
      "message_audit": false,
      "forum_event": false,
      "audio_action": false,
      "at_messages": false
    },
    "use_websocket": true
  }
]
'
```

## Installation

See [NoneBot Docs](https://v2.nonebot.dev/)

After installed NoneBot:
- Run `pip install -r requierments.txt`
