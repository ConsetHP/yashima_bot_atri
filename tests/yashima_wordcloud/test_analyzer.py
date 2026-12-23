from typing import TYPE_CHECKING

from nonebug import App

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def patch_open(fake_data: str, mocker: "MockerFixture"):
    mocked = mocker.mock_open(read_data=fake_data)
    mocker.patch("src.plugins.yashima_wordcloud.config.open", mocked)
    return mocked


def test_remove_unnessasary_messages(app: App):
    from src.plugins.yashima_wordcloud.analyzer import remove_unnessasary_messages

    source = (
        "\u200b"
        + r"【fuckcherry-哔哩哔哩】 https://b23.tv/ABCDEFG"
        + r" magnet:?xt=urn:btih:A1b2c3D4"
        + "✌️🤪✌️哦齁齁"
    )
    assert remove_unnessasary_messages(source).strip() == "哦齁齁"


def test_iter_valid_words(app: App):
    from src.plugins.yashima_wordcloud.analyzer import _iter_valid_words

    words = ["今天", "符腾堡", "%@#", "奶龙", "的"]
    result = [per_word for per_word in _iter_valid_words(words, {"奶龙"})]
    expected = ["今天", "符腾堡"]
    assert result == expected


def test_count_words(app: App, mocker: "MockerFixture"):
    from src.plugins.yashima_wordcloud.analyzer import _count_words

    mocker.patch(
        "src.plugins.yashima_wordcloud.analyzer.load_word_file",
        return_value={"奶龙", "符腾堡"},
    )
    words = ["今天", "符腾堡", "#*&", "奶龙", "明天", "今天"]
    result = _count_words(words)
    expected = {"今天": 2.0, "明天": 1.0}
    assert result == expected


def test_analyse_message(app: App, mocker: "MockerFixture"):
    from src.plugins.yashima_wordcloud.analyzer import analyse_message

    mocker.patch(
        "src.plugins.yashima_wordcloud.analyzer._get_userdict",
        return_value={"丰川祥子", "高松灯"},
    )
    mocker.patch(
        "src.plugins.yashima_wordcloud.analyzer._get_stopwords",
        return_value={"跳过"},
    )
    source = "软糯的丰川祥子跳过了力竭的高松灯"
    result = analyse_message(source)
    expected = {"丰川祥子": 1.0, "力竭": 1.0, "高松灯": 1.0}
    assert result == expected
