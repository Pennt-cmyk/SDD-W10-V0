"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_add_item_creates_pending_record(db):
    item_id = repository.add_item(db, "雨傘", "圖書館", "黑傘")

    assert item_id == 1
    assert repository.get_item(db, item_id) == {
        "id": 1,
        "category": "雨傘",
        "location": "圖書館",
        "description": "黑傘",
        "status": "待認領",
        "claimer": None,
    }


def test_get_item_returns_existing_record(sample_db):
    item = repository.get_item(sample_db, 2)

    assert item == {
        "id": 2,
        "category": "水壺",
        "location": "餐廳",
        "description": "藍色保溫瓶",
        "status": "待認領",
        "claimer": None,
    }


@pytest.mark.parametrize(
    "category, location, expected_ids",
    [
        (None, None, [1, 2, 3]),
        ("雨傘", None, [1, 3]),
        (None, "餐廳", [2]),
        ("雨傘", "教室", [3]),
    ],
)
def test_find_items_filters_pending_items(sample_db, category, location, expected_ids):
    rows = repository.find_items(sample_db, category=category, location=location)

    assert [row["id"] for row in rows] == expected_ids


def test_mark_claimed_updates_status_and_claimer(sample_db):
    updated = repository.mark_claimed(sample_db, 1, "王小明")

    assert updated is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"


def test_category_stats_counts_total_and_pending(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")

    stats = repository.category_stats(sample_db)
    by_category = {row["類別"]: row for row in stats}

    assert by_category["雨傘"] == {
        "類別": "雨傘",
        "總件數": 2,
        "待認領": 1,
        "已認領": 1,
    }
    assert by_category["水壺"] == {
        "類別": "水壺",
        "總件數": 1,
        "待認領": 1,
        "已認領": 0,
    }
    assert by_category["學生證"] == {
        "類別": "學生證",
        "總件數": 0,
        "待認領": 0,
        "已認領": 0,
    }


def test_count_claimed_by_returns_claimed_count(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 2, "王小明")

    assert repository.count_claimed_by(sample_db, "王小明") == 2

# ---------------- 第二輪：邊界與錯誤情況 ----------------

# ---------------- W12 第⼀輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "⼩明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["⾬傘"]["總件數"] == 2
    assert stats["⾬傘"]["已認領"] == 1
    assert stats["⾬傘"]["待認領"] == 1
