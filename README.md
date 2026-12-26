# 記帳本月報（GitHub CI/CD 練習）

在 `records.csv` 加一筆花費並推上 GitHub，GitHub 會自動測試，通過後更新公開網頁。

| 檔案 | 做什麼 |
|---|---|
| `records.csv` | 花費紀錄。repo 是公開的，只放假資料 |
| `report.py` | 算各類別總額和預算狀態，產生 `site/index.html` |
| `test_report.py` | 測試加總，以及 79%、80%、100%、101% 的預算狀態 |
| `.github/workflows/ci-cd.yml` | 告訴 GitHub 什麼時候、做哪些事 |

以下指令都在 `ledger-report` 資料夾裡的 PowerShell 執行。

## 階段 1：在自己電腦跑起來

```powershell
py report.py
start site/index.html
```

想在自己電腦跑測試，先安裝一次 pytest（免費）：

```powershell
py -m pip install pytest
py -m pytest -v
```

- [ ] 網頁顯示「總金額 3720 元／預算 5000 元：狀況良好」

## 階段 2：CI，推上去就自動測試

1. 到 https://github.com 註冊免費帳號，不要綁信用卡。
2. 到 GitHub 的 Settings → Emails，勾選「Keep my email addresses private」，複製畫面上 `...@users.noreply.github.com` 的 email。commit 裡的 email 是公開的，用這個就不會露出真實信箱。
3. 告訴 Git 你是誰（整台電腦只要設定一次）：

```powershell
git config --global user.name "你的帳號"
git config --global user.email "剛剛複製的 noreply email"
```

4. 在 GitHub 按 New repository，名稱填 `ledger-report`，選 **Public**，不要勾選加入 README。
5. 推上去。第一次 push 會跳出登入視窗，在瀏覽器登入即可：

```powershell
git init -b main
git add .
git commit -m "建立記帳本月報"
git remote add origin https://github.com/你的帳號/ledger-report.git
git push -u origin main
```

   過程中出現 `LF will be replaced by CRLF` 是換行符號的提醒，不是錯誤，可以忽略。

6. 打開 repo 的 **Actions** 頁面，等綠勾出現。
7. 故意弄壞：把 `report.py` 的 `spent >= budget * 0.8` 改成 `spent > budget * 0.8`，存檔後推上去：

```powershell
git commit -am "故意改壞邊界"
git push
```

8. 看到紅叉後，點進去找是哪一個測試失敗。再把 `>` 改回 `>=`，推上去變回綠勾：

```powershell
git commit -am "修好邊界"
git push
```

- [ ] 看過一次綠勾、一次紅叉，最後是綠勾

## 階段 3：CD，測試通過就自動上線

1. 到 repo 的 Settings → Pages，把 Source 選成 **GitHub Actions**。要先做這步，不然 deploy 會失敗。
2. 把 `.github/workflows/ci-cd.yml` 整份換成下面的內容，和原本的差別標在註解「新增」：

```yaml
name: CI/CD

on:                      # 什麼時候執行
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:                  # CI：測試並產生網頁
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7        # 拿到你的程式碼
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: pip install pytest
      - run: pytest -v                   # 失敗就停在這裡
      - run: python report.py            # 產生 site/index.html
      - uses: actions/upload-pages-artifact@v5   # 新增：把 site 交給 deploy
        if: github.ref == 'refs/heads/main'
        with:
          path: site

  deploy:                # 新增：CD，把網頁放上線
    needs: test          # test 通過才會執行
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
```

3. 推上去：

```powershell
git commit -am "加上自動部署"
git push
```

- [ ] `https://你的帳號.github.io/ledger-report/` 打得開

## 階段 4：走一次真實流程

1. 開一個分支：

```powershell
git switch -c add-snack
```

2. 在 `records.csv` 最後加一行 `2026-12-25,宵夜,餐飲,280`，存檔後推上去：

```powershell
git commit -am "新增宵夜"
git push -u origin add-snack
```

3. 到 GitHub 按 **Compare & pull request** → **Create pull request**。這時只會跑 `test`，`deploy` 會略過。
4. 看到綠勾後按 **Merge pull request**，合併進 main 後才會部署。
5. 把自己電腦的 main 更新到最新：

```powershell
git switch main
git pull
```

- [ ] 網頁變成「總金額 4000 元／預算 5000 元：快用完了」
