"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, expected", [
    # 案例 1：正常情況（標準格式，無編號）
    (
        "查詢|水壺|餐廳",
        "我在餐廳掉了水壺",
        {"action": "查詢", "category": "水壺", "location": "餐廳", "item_id": None},
    ),
    # 案例 2：正常情況（包含編號）
    (
        "認領|雨傘|圖書館",
        "我要認領 3 號雨傘",
        {"action": "認領", "category": "雨傘", "location": "圖書館", "item_id": 3},
    ),
    # 案例 4：邊界情況（空值與格式殘缺）
    (
        "",
        "",
        {"action": "未知", "category": "未知", "location": "未知", "item_id": None},
    ),
    (
        "登記",
        "撿到東西",
        {"action": "登記", "category": "未知", "location": "未知", "item_id": None},
    ),
    # 案例 5：邊界情況（找不到：白名單以外的值）
    (
        "刪除|筆電|火星",
        "幫我刪除火星的筆電",
        {"action": "未知", "category": "未知", "location": "未知", "item_id": None},
    ),
])
def test_parse_reply_cases(reply, user_text, expected):
    assert ai_parser.parse_reply(reply, user_text) == expected


def test_parse_message_with_fake_ai(fake_ai):
    # 案例 3：正常情況（完整串接 parse_message 與假 AI）
    user_text = "有人撿到我的藍色水壺嗎"
    ask = fake_ai({user_text: "查詢|水壺|未知"})
    result = ai_parser.parse_message(user_text, ask)
    assert result == {
        "action": "查詢",
        "category": "水壺",
        "location": "未知",
        "item_id": None,
    }

# ---------------- 第二輪：邊界與錯誤情況 ----------------
@pytest.mark.parametrize("text, expected", [
("我要認領３號", "我要認領3號"),
("認領１２號", "認領12號"),
("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
assert ai_parser.to_halfwidth_digits(text) == expected