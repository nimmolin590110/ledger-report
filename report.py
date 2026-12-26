import csv
from html import escape
from pathlib import Path

BUDGET = 5000


def total_by_category(rows):
    """把每筆紀錄依類別加總，回傳 {類別: 金額}。"""
    totals = {}
    for row in rows:
        amount = int(row["amount"])
        if amount <= 0:
            raise ValueError(f"金額要大於 0：{row}")
        totals[row["category"]] = totals.get(row["category"], 0) + amount
    return totals


def budget_status(spent, budget):
    """未滿 80% 狀況良好，80%～100% 快用完了，超過 100% 已超支。"""
    if spent > budget:
        return "已超支"
    if spent >= budget * 0.8:
        return "快用完了"
    return "狀況良好"


def build_html(totals, budget):
    spent = sum(totals.values())
    lines = ""
    for category, amount in totals.items():
        lines += f"<tr><td>{escape(category)}</td><td>{amount} 元</td></tr>\n"
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head><meta charset="utf-8"><title>記帳本月報</title></head>
<body>
<h1>記帳本月報</h1>
<p>總金額 {spent} 元／預算 {budget} 元：{budget_status(spent, budget)}</p>
<table>
{lines}</table>
</body>
</html>
"""


if __name__ == "__main__":
    with open("records.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    Path("site").mkdir(exist_ok=True)
    Path("site/index.html").write_text(build_html(total_by_category(rows), BUDGET), encoding="utf-8")
    print("已產生 site/index.html")
