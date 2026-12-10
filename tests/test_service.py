"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
# 註：要求寫的是 test_repository.py，但這些案例測的是 service.py，
# 附檔中有「第一輪」標記的是 test_service.py，所以請貼在該檔的標記下方。
import repository as repo
from config import MAX_CLAIMS_PER_PERSON


# 案例 1、2：依類別查詢（有符合／找不到）
@pytest.mark.parametrize("category, expected_ids", [
    ("雨傘", [1, 3]),
    ("學生證", []),
])
def test_search_by_category_returns_matching_items(sample_db, category, expected_ids):
    result = service.search(sample_db, category=category)
    assert result["ok"] is True
    assert sorted(item["id"] for item in result["data"]["items"]) == expected_ids


# 案例 3：認領人姓名是空值
@pytest.mark.parametrize("claimer", [None, "", "   "])
def test_claim_rejects_blank_claimer(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


@pytest.mark.parametrize("claimer", [None, "", "   "])
def test_claim_with_blank_claimer_keeps_item_unclaimed(sample_db, claimer):
    service.claim(sample_db, 1, claimer)
    assert repo.get_item(sample_db, 1)["status"] == "待認領"


# 案例 4：重複認領
def test_claim_rejects_already_claimed_item(sample_db):
    service.claim(sample_db, 1, "王小明")
    assert service.claim(sample_db, 1, "李小華")["ok"] is False


def test_claim_twice_keeps_original_claimer(sample_db):
    service.claim(sample_db, 1, "王小明")
    service.claim(sample_db, 1, "李小華")
    assert repo.count_claimed_by(sample_db, "王小明") == 1
    assert repo.count_claimed_by(sample_db, "李小華") == 0


def test_search_excludes_claimed_item(sample_db):
    service.claim(sample_db, 1, "王小明")
    items = service.search(sample_db, category="雨傘")["data"]["items"]
    assert [item["id"] for item in items] == [3]


# 案例 6：認領後剛好達到上限
def test_claim_allows_last_item_within_limit(db):
    item_ids = [
        repo.add_item(db, "鑰匙", "操場", "")
        for _ in range(MAX_CLAIMS_PER_PERSON)
    ]
    for item_id in item_ids[:-1]:
        repo.mark_claimed(db, item_id, "王小明")

    assert service.claim(db, item_ids[-1], "王小明")["ok"] is True

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3