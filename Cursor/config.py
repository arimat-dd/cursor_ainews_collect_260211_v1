# AIニュース収集・PPTX出力の設定

# 収集するAIニュースRSSフィード（必要に応じて追加・削除）
AI_NEWS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://venturebeat.com/category/ai/feed/",
    "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
    "https://feeds.feedburner.com/GoogleAIBlog",
    "https://openai.com/blog/rss.xml",
    "https://www.anthropic.com/news/rss.xml",
]

# 1回の実行で取得する最大記事数（フィード全体で）
MAX_ARTICLES = 15

# 出力ディレクトリ
OUTPUT_DIR = "output"

# .env で ANTHROPIC_API_KEY を設定するとClaudeで要約・分析（未設定時は簡易要約）
# 例: ANTHROPIC_API_KEY=sk-ant-...
