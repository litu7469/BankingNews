"""
Bangladesh Banking News Analyzer - FINAL OPTIMIZED VERSION
Based on diagnostic test results - uses only working scrapers
"""

import requests
from datetime import datetime, timedelta
import logging
import yaml
import os
import time
from bs4 import BeautifulSoup

# ReportLab imports
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER

from banking_sentiment import classify_sentiment, get_sentiment_score

# Config
LOG_FILE = "banking_news.log"
CONFIG_PATH = "config/settings.yaml"
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
PDF_OUTPUT = f"Banking_News_Report_{timestamp}.pdf"

# Logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='[%(asctime)s] %(message)s')


def log(msg):
    print(msg)
    logging.info(msg)


def load_config():
    """Load API key from config"""
    try:
        with open(CONFIG_PATH) as f:
            return yaml.safe_load(f)
    except BaseException:
        return {}

# ==================== WORKING WEB SCRAPERS ====================


def scrape_financial_express():
    """Scrape Financial Express - WORKING"""
    articles = []
    try:
        log("  📰 Scraping Financial Express...")
        url = "https://thefinancialexpress.com.bd/stock"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')

            # Get links with /stock/ in URL
            stock_links = soup.find_all(
                'a', href=lambda x: x and '/stock/' in str(x))

            seen_titles = set()
            for link in stock_links:
                text = link.get_text().strip()
                href = link.get('href', '')

                # Skip navigation links and duplicates
                if len(text) < 20 or text in seen_titles:
                    continue

                # Make full URL
                if href and not href.startswith('http'):
                    href = f"https://thefinancialexpress.com.bd{href}"

                # Check for banking/financial keywords
                text_lower = text.lower()
                if any(
                    kw in text_lower for kw in [
                        'bank',
                        'loan',
                        'financial',
                        'dollar',
                        'remittance',
                        'deposit',
                        'credit',
                        'npl',
                        'bb ',
                        'stock',
                        'market',
                        'share']):
                    articles.append({
                        'title': text,
                        'url': href,
                        'source': 'Financial Express BD',
                        'description': '',
                        'publishedAt': datetime.now().isoformat(),
                        'country': 'bangladesh'
                    })
                    seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles


def scrape_tbs():
    """Scrape The Business Standard - WORKING"""
    articles = []
    try:
        log("  📰 Scraping The Business Standard...")
        url = "https://www.tbsnews.net/economy/banking"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')

            # Get all links
            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                # Filter for economy/banking links
                if any(
                    section in href for section in [
                        '/economy/',
                        '/banking/',
                        '/business/']):
                    if len(text) > 20 and text not in seen_titles:
                        # Make full URL
                        if href and not href.startswith('http'):
                            href = f"https://www.tbsnews.net{href}"

                        articles.append({
                            'title': text,
                            'url': href,
                            'source': 'The Business Standard',
                            'description': '',
                            'publishedAt': datetime.now().isoformat(),
                            'country': 'bangladesh'
                        })
                        seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:30]  # Limit to 30


def scrape_daily_star():
    """Scrape The Daily Star - WORKING"""
    articles = []
    try:
        log("  📰 Scraping The Daily Star...")
        url = "https://www.thedailystar.net/business"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')

            # Get all links
            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                # Filter for business section
                if '/business/' in href and len(
                        text) > 20 and text not in seen_titles:
                    # Make full URL
                    if href and not href.startswith('http'):
                        href = f"https://www.thedailystar.net{href}"

                    # Prioritize banking/financial keywords
                    text_lower = text.lower()
                    if any(
                        kw in text_lower for kw in [
                            'bank',
                            'loan',
                            'financial',
                            'economy',
                            'dollar',
                            'remittance',
                            'credit',
                            'bb',
                            'deposit',
                            'business',
                            'market']):
                        articles.append({
                            'title': text,
                            'url': href,
                            'source': 'The Daily Star',
                            'description': '',
                            'publishedAt': datetime.now().isoformat(),
                            'country': 'bangladesh'
                        })
                        seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:20]


def scrape_new_age():
    """Scrape New Age Bangladesh"""
    articles = []
    try:
        log("  📰 Scraping New Age Bangladesh...")
        url = "https://www.newagebd.net/latest/business"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')

            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                if '/article/' in href and len(
                        text) > 20 and text not in seen_titles:
                    if href and not href.startswith('http'):
                        href = f"https://www.newagebd.net{href}"

                    articles.append({
                        'title': text,
                        'url': href,
                        'source': 'New Age Bangladesh',
                        'description': '',
                        'publishedAt': datetime.now().isoformat(),
                        'country': 'bangladesh'
                    })
                    seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:15]


def scrape_all_bangladesh():
    """Scrape all working Bangladesh sources - English AND Bangla"""
    log("\n🇧🇩 Scraping Bangladesh News Sources...")
    log("-" * 70)

    all_articles = []

    # English sources
    english_scrapers = [
        scrape_financial_express,
        scrape_tbs,
        scrape_daily_star,
        scrape_new_age
    ]

    for scraper in english_scrapers:
        try:
            articles = scraper()
            all_articles.extend(articles)
            time.sleep(2)
        except Exception as e:
            log(f"    ❌ Error in {scraper.__name__}: {str(e)[:40]}")

    # Bangla sources
    log("\n  🇧🇩 Bangla News Sources:")
    bangla_scrapers = [
        scrape_prothom_alo_bangla,
        scrape_jugantor_bangla,
        scrape_samakal_bangla
    ]

    for scraper in bangla_scrapers:
        try:
            articles = scraper()
            all_articles.extend(articles)
            time.sleep(2)
        except Exception as e:
            log(f"    ❌ Error in {scraper.__name__}: {str(e)[:40]}")

    log("-" * 70)
    log(f"✅ Total scraped: {len(all_articles)} Bangladesh articles (English + Bangla)\n")

    return all_articles


# ==================== BANGLA NEWS SCRAPERS ====================

def scrape_prothom_alo_bangla():
    """Scrape Prothom Alo (প্রথম আলো) - Bangla"""
    articles = []
    try:
        log("  📰 Scraping প্রথম আলো (Prothom Alo - Bangla)...")

        url = "https://www.prothomalo.com"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'}

        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                if any(
                    section in href for section in [
                        '/business/',
                        '/economy/']):
                    if len(text) > 10 and text not in seen_titles:
                        if href and not href.startswith('http'):
                            href = f"https://www.prothomalo.com{href}"

                        articles.append({
                            'title': text,
                            'url': href,
                            'source': 'প্রথম আলো (Prothom Alo)',
                            'description': '',
                            'publishedAt': datetime.now().isoformat(),
                            'country': 'bangladesh'
                        })
                        seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:15]


def scrape_jugantor_bangla():
    """Scrape Jugantor (যুগান্তর) - Bangla"""
    articles = []
    try:
        log("  📰 Scraping যুগান্তর (Jugantor - Bangla)...")

        url = "https://www.jugantor.com/economics"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'}

        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                if '/economics/' in href and len(
                        text) > 10 and text not in seen_titles:
                    if href and not href.startswith('http'):
                        href = f"https://www.jugantor.com{href}"

                    articles.append({
                        'title': text,
                        'url': href,
                        'source': 'যুগান্তর (Jugantor)',
                        'description': '',
                        'publishedAt': datetime.now().isoformat(),
                        'country': 'bangladesh'
                    })
                    seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:20]


def scrape_samakal_bangla():
    """Scrape Samakal (সমকাল) - Bangla"""
    articles = []
    try:
        log("  📰 Scraping সমকাল (Samakal - Bangla)...")

        url = "https://samakal.com/economics"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'}

        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            all_links = soup.find_all('a', href=True)

            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()

                if any(
                    section in href for section in [
                        '/economics/',
                        '/bank-insurance',
                        '/stock-market']):
                    if len(text) > 10 and text not in seen_titles:
                        if not href.startswith('http'):
                            href = f"https://samakal.com{href}"

                        articles.append({
                            'title': text,
                            'url': href,
                            'source': 'সমকাল (Samakal)',
                            'description': '',
                            'publishedAt': datetime.now().isoformat(),
                            'country': 'bangladesh'
                        })
                        seen_titles.add(text)

            log(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            log(f"    ⚠️ Status {response.status_code}")

    except Exception as e:
        log(f"    ❌ Error: {str(e)[:50]}")

    return articles[:15]


# ==================== NEWS FETCHING (NewsAPI) ====================

def fetch_bangladesh_banking_news(api_key):
    """Fetch Bangladesh banking news using NewsAPI"""
    log("🔍 Fetching Bangladesh Banking News (NewsAPI)...")

    url = "https://newsapi.org/v2/everything"
    today = datetime.now()
    from_date = today - timedelta(days=7)  # 7 days for better coverage

    # Focused queries
    queries = [
        "Bangladesh bank",
        "Bangladesh banking",
        "Bangladesh dollar",
        "Bangladesh remittance"
    ]

    all_articles = []

    for query in queries:
        try:
            params = {
                "q": query,
                "from": from_date.strftime("%Y-%m-%d"),
                "language": "en",
                "sortBy": "publishedAt",
                "apiKey": api_key,
                "pageSize": 10
            }

            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 429:
                log(f"  ⚠️ API rate limit reached")
                break

            if response.status_code == 401:
                log(f"  ❌ Invalid API key")
                return []

            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])

                for article in articles:
                    all_articles.append(
                        {
                            'title': article.get(
                                'title', ''), 'url': article.get(
                                'url', ''), 'source': article.get(
                                'source', {}).get(
                                'name', 'Unknown'), 'description': article.get(
                                'description', ''), 'publishedAt': article.get(
                                'publishedAt', ''), 'country': 'bangladesh'})

                log(f"  {query}: {len(articles)} articles")

            time.sleep(1)

        except Exception as e:
            log(f"  Error with '{query}': {str(e)[:40]}")

    log(f"  Total from NewsAPI: {len(all_articles)}\n")
    return all_articles


def fetch_global_banking_news(api_key):
    """Fetch top 2 global banking news"""
    log("🌍 Fetching Global Banking News...")

    url = "https://newsapi.org/v2/everything"
    today = datetime.now()
    from_date = today - timedelta(days=3)

    queries = ["Federal Reserve", "IMF banking"]
    all_articles = []

    for query in queries[:1]:  # Just 1 query to save API calls
        try:
            params = {
                "q": query,
                "from": from_date.strftime("%Y-%m-%d"),
                "language": "en",
                "sortBy": "relevancy",
                "apiKey": api_key,
                "pageSize": 2
            }

            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])

                for article in articles:
                    all_articles.append(
                        {
                            'title': article.get(
                                'title', ''), 'url': article.get(
                                'url', ''), 'source': article.get(
                                'source', {}).get(
                                'name', 'Unknown'), 'description': article.get(
                                'description', ''), 'publishedAt': article.get(
                                'publishedAt', ''), 'country': 'global'})

                log(f"  {query}: {len(articles)} articles")

            time.sleep(1)

        except Exception as e:
            log(f"  Error: {str(e)[:40]}")

    log(f"  Returning {len(all_articles[:2])} global articles\n")
    return all_articles[:2]


def deduplicate_articles(articles):
    """Remove duplicate articles"""
    seen_urls = set()
    seen_titles = {}
    unique = []

    for art in articles:
        title = art['title'].lower()
        url = art['url']

        if url in seen_urls or len(title) < 20:
            continue

        # Check title similarity
        duplicate = False
        title_words = set(title.split())

        for seen_title, seen_words in seen_titles.items():
            similarity = len(title_words & seen_words) / \
                max(len(title_words | seen_words), 1)
            if similarity > 0.7:
                duplicate = True
                break

        if not duplicate:
            seen_urls.add(url)
            seen_titles[title] = title_words
            unique.append(art)

    return unique


def analyze_sentiment(articles):
    """Analyze sentiment for all articles"""
    results = []

    for article in articles:
        try:
            text = f"{article['title']} {article.get('description', '')}"
            sentiment = classify_sentiment(text)
            score = get_sentiment_score(text)

            # Check if banking-sensitive
            sensitive_keywords = [
                'loan', 'npl', 'default', 'crisis', 'collapse', 'fraud',
                'bailout', 'rescue', 'liquidity', 'capital', 'merger',
                'acquisition', 'profit', 'loss', 'rate hike', 'rate cut',
                'reserve', 'regulation', 'license', 'bb ', 'central bank',
                'interest', 'deposit', 'remittance', 'dollar'
            ]

            is_sensitive = any(kw in text.lower() for kw in sensitive_keywords)

            results.append({
                'title': article['title'],
                'url': article['url'],
                'source': article['source'],
                'description': article.get('description', ''),
                'publishedAt': article.get('publishedAt', ''),
                'country': article.get('country', 'bangladesh'),
                'sentiment': sentiment,
                'score': score,
                'is_banking_sensitive': is_sensitive
            })

        except Exception as e:
            log(f"  Error analyzing: {str(e)[:30]}")

    return results


def generate_pdf_report(results):
    """Generate PDF report with clickable links"""
    try:
        doc = SimpleDocTemplate(PDF_OUTPUT, pagesize=A4,
                                rightMargin=0.6 * inch, leftMargin=0.6 * inch,
                                topMargin=0.6 * inch, bottomMargin=0.6 * inch)

        elements = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Title'],
            fontSize=14,
            spaceAfter=2,
            textColor=colors.HexColor('#1a5490'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold')

        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=9,
            spaceAfter=8,
            textColor=colors.HexColor('#555'),
            alignment=TA_CENTER)

        section_style = ParagraphStyle(
            'Section',
            parent=styles['Heading2'],
            fontSize=10,
            spaceAfter=6,
            spaceBefore=8,
            textColor=colors.HexColor('#2c3e50'),
            fontName='Helvetica-Bold')

        article_style = ParagraphStyle('Article', parent=styles['Normal'],
                                       fontSize=8.5, spaceAfter=2,
                                       textColor=colors.HexColor('#2c3e50'),
                                       leftIndent=10)

        meta_style = ParagraphStyle('Meta', parent=styles['Normal'],
                                    fontSize=7, spaceAfter=4,
                                    textColor=colors.HexColor('#7f8c8d'),
                                    leftIndent=10)

        # Title
        elements.append(
            Paragraph(
                "🏦 বাংলাদেশ ব্যাংকিং নিউজ রিপোর্ট",
                title_style))
        elements.append(
            Paragraph(
                "Bangladesh Banking News Sentiment Report",
                title_style))
        elements.append(
            Paragraph(
                datetime.now().strftime('%B %d, %Y'),
                subtitle_style))
        elements.append(Spacer(1, 0.08 * inch))

        # Separate Bangladesh and Global
        bd_articles = [a for a in results if a['country'] == 'bangladesh']
        global_articles = [a for a in results if a['country'] == 'global']

        # Stats
        total = len(bd_articles)
        pos = sum(1 for a in bd_articles if a['sentiment'] == 'positive')
        neg = sum(1 for a in bd_articles if a['sentiment'] == 'negative')
        neu = sum(1 for a in bd_articles if a['sentiment'] == 'neutral')
        sens = sum(1 for a in bd_articles if a['is_banking_sensitive'])

        # SENTIMENT ANALYSIS
        elements.append(
            Paragraph(
                "📊 SENTIMENT ANALYSIS (Bangladesh)",
                section_style))
        elements.append(Spacer(1, 0.05 * inch))

        stats = [
            ['Total BD News', str(total), '✅ Positive', f"{pos} ({pos / max(total, 1) * 100:.0f}%)"],
            ['❌ Negative', f"{neg} ({neg / max(total, 1) * 100:.0f}%)",
             '⚪ Neutral', f"{neu} ({neu / max(total, 1) * 100:.0f}%)"],
            ['🔴 Sensitive', str(sens), 'Global News', str(len(global_articles))]
        ]

        table = Table(
            stats,
            colWidths=[
                1.6 * inch,
                1.3 * inch,
                1.6 * inch,
                1.3 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7'))
        ]))

        elements.append(table)
        elements.append(Spacer(1, 0.12 * inch))

        # Market Mood
        if pos > neg:
            mood, color = "📈 OPTIMISTIC (আশাবাদী)", colors.HexColor('#27ae60')
        elif neg > pos:
            mood, color = "📉 CAUTIOUS (সতর্ক)", colors.HexColor('#e74c3c')
        else:
            mood, color = "⚖️ BALANCED (সুষম)", colors.HexColor('#f39c12')

        mood_style = ParagraphStyle(
            'Mood',
            parent=styles['Normal'],
            fontSize=10,
            textColor=color,
            spaceAfter=10,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold')

        elements.append(Paragraph(f"Market Mood: {mood}", mood_style))
        elements.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=colors.HexColor('#95a5a6')))
        elements.append(Spacer(1, 0.1 * inch))

        # Banking-Sensitive News
        sensitive = [a for a in bd_articles if a['is_banking_sensitive']][:5]
        if sensitive:
            elements.append(
                Paragraph(
                    "🔴 BANKING-SENSITIVE NEWS (Bangladesh)",
                    section_style))
            elements.append(Spacer(1, 0.05 * inch))

            for i, a in enumerate(sensitive, 1):
                emoji = "✅" if a['sentiment'] == 'positive' else "❌" if a['sentiment'] == 'negative' else "⚪"
                title = a['title'][:110] + \
                    "..." if len(a['title']) > 110 else a['title']

                html = f'{i}. {emoji} <a href="{
                    a["url"]}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))
                elements.append(Paragraph(f"{a['source']}", meta_style))

            elements.append(Spacer(1, 0.08 * inch))

        # All Bangladesh News
        if bd_articles:
            elements.append(
                Paragraph(
                    f"📰 BANGLADESH BANKING NEWS ({
                        len(bd_articles)})",
                    section_style))
            elements.append(Spacer(1, 0.05 * inch))

            for i, a in enumerate(bd_articles[:30], 1):
                emoji = "✅" if a['sentiment'] == 'positive' else "❌" if a['sentiment'] == 'negative' else "⚪"
                title = a['title'][:100] + \
                    "..." if len(a['title']) > 100 else a['title']

                html = f'{i}. {emoji} <a href="{
                    a["url"]}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))

                badge = " | 🔴" if a['is_banking_sensitive'] else ""
                elements.append(Paragraph(f"{a['source']}{badge}", meta_style))

            elements.append(Spacer(1, 0.08 * inch))

        # Global Banking News
        if global_articles:
            elements.append(
                Paragraph(
                    f"🌍 TOP GLOBAL BANKING NEWS ({
                        len(global_articles)})",
                    section_style))
            elements.append(Spacer(1, 0.05 * inch))

            for i, a in enumerate(global_articles, 1):
                emoji = "✅" if a['sentiment'] == 'positive' else "❌" if a['sentiment'] == 'negative' else "⚪"
                title = a['title'][:100] + \
                    "..." if len(a['title']) > 100 else a['title']

                html = f'{i}. {emoji} <a href="{
                    a["url"]}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))
                elements.append(Paragraph(f"{a['source']}", meta_style))

            elements.append(Spacer(1, 0.08 * inch))

        # Footer
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=6.5,
            textColor=colors.HexColor('#95a5a6'),
            alignment=TA_CENTER)

        elements.append(
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.HexColor('#bdc3c7')))
        elements.append(Spacer(1, 0.05 * inch))

        footer = "<b>💡 Click any news heading to open the article</b><br/>Powered by NewsAPI + Web Scraping"
        elements.append(Paragraph(footer, footer_style))

        # Build PDF
        doc.build(elements)
        log(f"\n✅ PDF: {PDF_OUTPUT}")
        log(f"📁 Location: {os.path.abspath(PDF_OUTPUT)}")

        return PDF_OUTPUT

    except Exception as e:
        log(f"\n❌ PDF error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def generate_whatsapp_summary(results, report_url):
    """Generate WhatsApp-friendly text summary"""
    bd = [r for r in results if r['country'] == 'bangladesh']
    global_news = [r for r in results if r['country'] == 'global']

    pos = sum(1 for r in bd if r['sentiment'] == 'positive')
    neg = sum(1 for r in bd if r['sentiment'] == 'negative')
    neu = sum(1 for r in bd if r['sentiment'] == 'neutral')
    sensitive = sum(1 for r in bd if r['is_banking_sensitive'])

    top_news = bd[:3]

    lines = []
    lines.append("🏦 Weekly Banking News Sentiment")
    lines.append(f"📅 Week Ending: {datetime.now().strftime('%d %b %Y')}\n")

    lines.append("🇧🇩 Bangladesh Banking News")
    lines.append(f"• Total News: {len(bd)}")
    lines.append(f"• Sentiment: 🟢 {pos} | 🔴 {neg} | 🟡 {neu}")
    lines.append(f"• Banking-Sensitive: {sensitive}\n")

    lines.append("📰 Key Headlines:")
    for n in top_news:
        emoji = "🟢" if n['sentiment'] == 'positive' else "🔴" if n['sentiment'] == 'negative' else "🟡"
        lines.append(f"{emoji} {n['title'][:90]}")

    lines.append("\n🌍 Global Banking News")
    lines.append(f"• Total: {len(global_news)}")

    lines.append("\n📄 Full Report:")
    lines.append(report_url)

    return "\n".join(lines)


def generate_html_report(results, output_file):
    """Generate compact HTML report with clickable links"""
    rows = []
    for i, r in enumerate(results, 1):
        cls = r['sentiment']
        rows.append(f"""
        <tr>
          <td>{i}</td>
          <td><a href="{r['url']}" target="_blank">{r['title']}</a></td>
          <td>{r['source']}</td>
          <td class="{cls}">{cls.capitalize()}</td>
        </tr>
        """)

    html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Weekly Banking News Sentiment</title>
<style>
body {{
  font-family: Arial, sans-serif;
  background: #ffffff;
  color: #2c3e50;
}}
h1 {{
  color: #0B3C5D;
}}
table {{
  width: 100%;
  border-collapse: collapse;
}}
th {{
  background: #0B3C5D;
  color: white;
  padding: 8px;
}}
td {{
  padding: 8px;
  border-bottom: 1px solid #ddd;
}}
.positive {{ color: #1E8449; font-weight: bold; }}
.negative {{ color: #C0392B; font-weight: bold; }}
.neutral  {{ color: #7F8C8D; font-weight: bold; }}
a {{ text-decoration: none; color: #154360; }}
</style>
</head>
<body>

<h1>Weekly Banking News Sentiment – Bangladesh</h1>
<p>Week ending: {datetime.now().strftime('%d %B %Y')}</p>

<table>
<tr>
  <th>#</th><th>Headline</th><th>Source</th><th>Sentiment</th>
</tr>
{''.join(rows)}
</table>

</body>
</html>
"""
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)


# ==================== MAIN ====================

if __name__ == "__main__":
    log("\n" + "=" * 70)
    log("🏦 BANGLADESH BANKING NEWS ANALYZER (Optimized)")
    log(f"📅 Date: {datetime.now().strftime('%B %d, %Y')}")
    log("=" * 70)

    # Load API key
    config = load_config()
    api_key = config.get("news_api_key")

    # Combine NewsAPI + Web Scraping
    all_articles = []

    # Web scraping (always works, no API needed)
    scraped_articles = scrape_all_bangladesh()
    all_articles.extend(scraped_articles)

    # Try NewsAPI
    if api_key and api_key != "YOUR_NEWSAPI_KEY_HERE":
        bd_articles_api = fetch_bangladesh_banking_news(api_key)
        global_articles = fetch_global_banking_news(api_key)
        all_articles.extend(bd_articles_api)
        all_articles.extend(global_articles)
    else:
        log("⚠️ No NewsAPI key - using web scraping only\n")
        global_articles = []

    # Deduplicate
    log("🔄 Removing duplicates...")
    unique_articles = deduplicate_articles(all_articles)
    log(f"  Removed {len(all_articles) - len(unique_articles)} duplicates")
    log(f"  Total unique: {len(unique_articles)}\n")

    if len(unique_articles) == 0:
        log("⚠️ No articles found")
        log("💡 Check network connection and try again")
    else:
        # Analyze
        log("📊 Analyzing sentiment...")
        results = analyze_sentiment(unique_articles)

        bd_count = sum(1 for a in results if a['country'] == 'bangladesh')
        global_count = sum(1 for a in results if a['country'] == 'global')

        log(f"  Bangladesh: {bd_count} articles")
        log(f"  Global: {global_count} articles\n")

        # Generate PDF
        log("📄 Generating PDF...")
        pdf = generate_pdf_report(results)

        # ==================== HTML REPORT ====================
        html_path = "reports/weekly_report.html"
        generate_html_report(results, html_path)
        log(f"🌐 HTML report created: {html_path}")

        # ==================== WHATSAPP SUMMARY ====================
        report_url = "https://litu7469.github.io/BankingNews/reports/weekly_report.html"
        wa_text = generate_whatsapp_summary(results, report_url)

        wa_path = "reports/whatsapp_summary.txt"
        with open(wa_path, "w", encoding="utf-8") as f:
            f.write(wa_text)
            log(f"📱 WhatsApp summary created: {wa_path}")


        # Summary
        print("\n" + "=" * 70)
        print("📊 FINAL SUMMARY")
        print("=" * 70)
        print(f"Total: {len(results)} articles")
        print(f"  🇧🇩 Bangladesh: {bd_count}")
        print(f"  🌍 Global: {global_count}")

        bd_results = [a for a in results if a['country'] == 'bangladesh']
        if bd_results:
            pos = sum(1 for a in bd_results if a['sentiment'] == 'positive')
            neg = sum(1 for a in bd_results if a['sentiment'] == 'negative')
            neu = sum(1 for a in bd_results if a['sentiment'] == 'neutral')
            sens = sum(1 for a in bd_results if a['is_banking_sensitive'])

            print(f"\nBangladesh Sentiment:")
            print(f"  ✅ Positive: {pos} ({pos / len(bd_results) * 100:.0f}%)")
            print(f"  ❌ Negative: {neg} ({neg / len(bd_results) * 100:.0f}%)")
            print(f"  ⚪ Neutral: {neu} ({neu / len(bd_results) * 100:.0f}%)")
            print(f"  🔴 Banking-Sensitive: {sens}")

        if pdf:
            print(f"\n✅ PDF: {pdf}")
            print("💡 Click news headings to open articles!")

        print("=" * 70)

    log("\n✅ COMPLETED\n")
