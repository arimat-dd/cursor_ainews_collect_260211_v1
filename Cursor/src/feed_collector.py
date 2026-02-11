"""
AIニュースをRSSフィードから収集するモジュール。
"""
import feedparser
from datetime import datetime
from typing import NamedTuple
from config import AI_NEWS_FEEDS, MAX_ARTICLES


class NewsItem(NamedTuple):
    """1件のニュースを表すデータ"""
    title: str
    link: str
    summary: str
    published: str
    source: str


def collect_ai_news() -> list[NewsItem]:
    """
    設定されたRSSフィードからAIニュースを収集する。
    日付でソートし、最大MAX_ARTICLES件まで返す。
    """
    all_entries: list[tuple[datetime, NewsItem]] = []

    for feed_url in AI_NEWS_FEEDS:
        try:
            parsed = feedparser.parse(feed_url)
            source = getattr(parsed.feed, "title", feed_url)
            for entry in parsed.entries[:10]:  # フィードごとに最大10件
                title = getattr(entry, "title", "") or ""
                link = getattr(entry, "link", "") or ""
                summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
                # HTMLタグを簡易除去
                if "<" in summary:
                    import re
                    summary = re.sub(r"<[^>]+>", " ", summary)
                    summary = " ".join(summary.split())
                published = getattr(entry, "published", "") or getattr(entry, "updated", "") or ""
                try:
                    parsed = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
                    if parsed:
                        pub_dt = datetime(*parsed[:6])
                    else:
                        pub_dt = datetime.utcnow()
                except Exception:
                    pub_dt = datetime.utcnow()
                all_entries.append((pub_dt, NewsItem(
                    title=title,
                    link=link,
                    summary=summary[:2000] if summary else "",
                    published=published,
                    source=source,
                )))
        except Exception as e:
            print(f"Warning: Failed to fetch {feed_url}: {e}")

    all_entries.sort(key=lambda x: x[0], reverse=True)
    items = [item for _, item in all_entries[:MAX_ARTICLES]]
    return items
