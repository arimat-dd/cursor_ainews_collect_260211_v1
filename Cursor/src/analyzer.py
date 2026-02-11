"""
収集したニュースをClaudeで分析し、リード文・背景・論点・影響を抽出する。
ANTHROPIC_API_KEY が未設定の場合は簡易要約のみ行う。
"""
import os
import re
from typing import NamedTuple
from dotenv import load_dotenv

load_dotenv()

from src.feed_collector import NewsItem


class AnalyzedNews(NamedTuple):
    """分析済みニュース（PPTX用）"""
    title: str
    link: str
    source: str
    lead: str       # リード文
    background: str # 背景
    points: str     # 論点
    impact: str     # 影響


def _fallback_analyze(item: NewsItem) -> AnalyzedNews:
    """APIキーなし時の簡易要約（リード文は要約、他は簡易説明）。"""
    lead = (item.summary or item.title)[:500].strip() or item.title
    background = "（Claude APIキーを設定すると、背景の自動分析が有効になります。）"
    points = "（Claude APIキーを設定すると、論点の自動抽出が有効になります。）"
    impact = "（Claude APIキーを設定すると、影響の自動分析が有効になります。）"
    return AnalyzedNews(
        title=item.title,
        link=item.link,
        source=item.source,
        lead=lead,
        background=background,
        points=points,
        impact=impact,
    )


def _analyze_with_claude(item: NewsItem) -> AnalyzedNews:
    """Claude APIでリード文・背景・論点・影響を分析する。"""
    try:
        import anthropic
    except ImportError:
        return _fallback_analyze(item)

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return _fallback_analyze(item)

    text = f"タイトル: {item.title}\n\n概要/本文抜粋:\n{item.summary or '(なし)'}"
    prompt = """以下のAI関連ニュースについて、次の4項目を日本語で整理してください。
出力は必ず以下の見出しとその直後の内容だけにし、余計な前置きは書かないでください。

## リード文
（1〜3文で要点を伝える導入文）

## 背景
（なぜこの話題が重要か、関連する状況や経緯）

## 論点
（議論のポイント・争点・注目すべき主張を箇条書きまたは短文で）

## 影響
（業界・社会・技術への影響や今後の見通し）

ニュース原文:
"""
    try:
        client = anthropic.Anthropic(api_key=api_key)
        msg = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt + text}],
        )
        content = msg.content[0].text if msg.content else ""
        return _parse_claude_response(item, content)
    except Exception as e:
        print(f"Claude API error for '{item.title[:40]}...': {e}")
        return _fallback_analyze(item)


def _parse_claude_response(item: NewsItem, content: str) -> AnalyzedNews:
    """Claudeの返答テキストからリード文・背景・論点・影響をパースする。"""
    def section(name: str) -> str:
        # "## リード文" のような見出しの直後から次の ## まで
        pattern = rf"##\s*{re.escape(name)}\s*\n(.*?)(?=##\s|\Z)"
        m = re.search(pattern, content, re.DOTALL)
        if m:
            return m.group(1).strip()
        return ""

    lead = section("リード文") or (item.summary or item.title)[:400]
    background = section("背景")
    points = section("論点")
    impact = section("影響")

    return AnalyzedNews(
        title=item.title,
        link=item.link,
        source=item.source,
        lead=lead or "（要約なし）",
        background=background or "（記載なし）",
        points=points or "（記載なし）",
        impact=impact or "（記載なし）",
    )


def analyze_items(items: list[NewsItem]) -> list[AnalyzedNews]:
    """複数ニュースを順に分析する。"""
    return [_analyze_with_claude(item) for item in items]
