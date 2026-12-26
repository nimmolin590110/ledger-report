from report import budget_status, total_by_category


def test_same_category_is_added_up():
    rows = [
        {"category": "餐飲", "amount": "120"},
        {"category": "交通", "amount": "500"},
        {"category": "餐飲", "amount": "80"},
    ]
    assert total_by_category(rows) == {"餐飲": 200, "交通": 500}


def test_budget_status_boundaries():
    assert budget_status(79, 100) == "狀況良好"
    assert budget_status(80, 100) == "快用完了"
    assert budget_status(100, 100) == "快用完了"
    assert budget_status(101, 100) == "已超支"
