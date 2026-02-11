# AIニュース日次収集 → PPTX出力

日次でAI関連ニュースをRSSから収集し、Claudeで**リード文・背景・論点・影響**を分析して、PowerPoint（.pptx）に出力するパイプラインです。

## 必要な環境

- Python 3.10+
- （任意）Anthropic APIキー … Claudeで分析する場合

## セットアップ

```bash
cd /Users/hj3548/Desktop/Cursor
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Claudeで分析する場合は、プロジェクト直下の `.env` に以下を追加してください。

```bash
# .env
ANTHROPIC_API_KEY=sk-ant-api03-...
```

APIキーがなくても実行可能です。その場合はRSSの概要をそのままリード文に使い、背景・論点・影響は「APIキーを設定すると…」という説明文になります。

## 実行

```bash
.venv/bin/python run_daily.py
```

- ニュース取得 → Claude分析（または簡易要約）→ `output/ai_news_YYYYMMDD.pptx` に保存されます。

## 日次実行（cron 例）

毎朝9時に実行する例:

```bash
crontab -e
# 以下を追加
0 9 * * * cd /Users/hj3548/Desktop/Cursor && .venv/bin/python run_daily.py
```

## 設定

| 項目 | ファイル | 説明 |
|------|----------|------|
| RSSフィード一覧 | `config.py` の `AI_NEWS_FEEDS` | 収集するAIニュースのフィードURL |
| 最大記事数 | `config.py` の `MAX_ARTICLES` | 1回の実行で取り込む最大件数（既定: 15） |
| 出力フォルダ | `config.py` の `OUTPUT_DIR` | PPTXの保存先（既定: `output`） |

## プロジェクト構成

```
Cursor/
├── config.py          # フィードURL・件数・出力先
├── run_daily.py       # 収集→分析→PPTX の一括実行
├── requirements.txt
├── src/
│   ├── feed_collector.py  # RSS収集
│   ├── analyzer.py       # Claudeでリード文・背景・論点・影響を抽出
│   └── pptx_writer.py    # PPTX生成
├── output/            # 生成されたPPTX（実行後に作成）
└── .cursor/skills/ai-news-pptx/  # Cursor用Skill（ワークフロー説明）
```

## 出力PPTXの内容

- **1枚目**: 表紙「AIニュースまとめ」＋ 実行日
- **2枚目以降**: ニュース1件につき1スライド  
  - タイトル・出典・URL  
  - **【リード文】** … 要点の導入文  
  - **【背景】** … 状況・経緯  
  - **【論点】** … 議論のポイント  
  - **【影響】** … 業界・社会への影響
