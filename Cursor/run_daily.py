#!/usr/bin/env python3
"""
日次AIニュース収集 → Claude分析 → PPTX出力の一括実行スクリプト。

使い方:
  python run_daily.py

環境変数:
  ANTHROPIC_API_KEY  未設定でも実行可（簡易要約でPPTXは生成される）

日次実行例（cron）:
  0 9 * * * cd /Users/hj3548/Desktop/Cursor && /usr/bin/env python3 run_daily.py
"""
import sys
from pathlib import Path
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import OUTPUT_DIR, MAX_ARTICLES
from src.feed_collector import collect_ai_news
from src.analyzer import analyze_items
from src.pptx_writer import write_pptx


def main() -> None:
    print("AIニュースを収集中...")
    items = collect_ai_news()
    print(f"  → {len(items)} 件取得（最大{MAX_ARTICLES}件）")

    if not items:
        print("取得したニュースがありません。PPTXは生成しません。")
        return

    print("Claudeで分析中（リード文・背景・論点・影響）...")
    analyzed = analyze_items(items)

    out_dir = Path(OUTPUT_DIR)
    date_str = datetime.now().strftime("%Y%m%d")
    out_path = out_dir / f"ai_news_{date_str}.pptx"

    write_pptx(analyzed, out_path)
    print(f"PPTXを出力しました: {out_path.resolve()}")


if __name__ == "__main__":
    main()
