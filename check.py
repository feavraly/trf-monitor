"""タカラトミーモール TRFビクトリーズセット 在庫監視
「在庫なし」の表示が消えたら ntfy でスマホに通知する。
"""
import os
import sys
import urllib.request

URL = "https://takaratomymall.jp/shop/g/g4904810059035/"
PRODUCT_MARK = "TRF"          # 正しい商品ページが取れたかの確認用
SOLD_OUT_MARKS = ["在庫なし", "tt_shortstock", "在庫切れ", "予約受付終了", "販売終了"]

topic = os.environ.get("NTFY_TOPIC", "").strip()
if not topic:
    sys.exit("NTFY_TOPIC が設定されていません")


def notify(title: str, body: str, priority: str = "urgent") -> None:
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}",
        data=body.encode("utf-8"),
        headers={
            "Title": title.encode("utf-8"),
            "Priority": priority,
            "Click": URL,
            "Tags": "rotating_light",
        },
        method="POST",
    )
    urllib.request.urlopen(req, timeout=20)


req = urllib.request.Request(
    URL,
    headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept-Language": "ja,en;q=0.8",
    },
)
try:
    # タカラトミーモールは Shift_JIS のページ
    html = urllib.request.urlopen(req, timeout=30).read().decode("cp932", "replace")
except Exception as e:  # ブロックやサーバーエラー → 失敗扱い（GitHubからメールが来る）
    sys.exit(f"ページ取得失敗: {e}")

if PRODUCT_MARK not in html:
    sys.exit("商品ページの内容を確認できませんでした（ブロックやメンテの可能性）")

found = [m for m in SOLD_OUT_MARKS if m in html]
if found:
    print(f"在庫なし（検出: {', '.join(found)}）")
    sys.exit(0)

print("在庫ありの可能性！通知します")
notify(
    "【在庫あり?】TRFビクトリーズセット",
    "タカラトミーモールで「在庫なし」表示が消えました。タップして今すぐ確認！",
)
