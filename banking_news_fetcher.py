import requests
import yaml
from datetime import datetime, timedelta
import time
import logging
from bs4 import BeautifulSoup

CONFIG_PATH = "config/settings.yaml"

# Bangladesh Banking Sector - Major Banks
BD_BANKS = [
    "Bangladesh Bank",
    "Sonali Bank",
    "Agrani Bank",
    "Janata Bank",
    "Rupali Bank",
    "BRAC Bank",
    "Dutch-Bangla Bank",
    "Eastern Bank",
    "IFIC Bank",
    "National Bank",
    "Prime Bank",
    "Islami Bank Bangladesh",
    "City Bank",
    "Standard Chartered Bangladesh",
    "HSBC Bangladesh",
    "Mutual Trust Bank",
    "United Commercial Bank",
    "Mercantile Bank",
    "Southeast Bank",
    "Bank Asia"
]

# Banking-specific keywords
BANKING_KEYWORDS = [
    "interest rate", "loan", "deposit", "NPL", "non-performing loan",
    "credit", "liquidity", "capital adequacy", "Basel III",
    "merger", "acquisition", "branch", "digital banking",
    "mobile banking", "bKash", "Nagad", "Rocket",
    "remittance", "foreign exchange", "dollar", "reserve",
    "central bank", "monetary policy", "repo rate",
    "default", "writeoff", "provision", "recovery",
    "fraud", "scam", "embezzlement", "irregularity",
    "profit", "loss", "quarterly", "annual results",
    "dividend", "bonus share", "rights issue",
    "ATM", "card", "fraud", "cybersecurity"
]

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s: %(message)s'
    )

def load_config():
    """Load configuration from YAML file"""
    try:
        with open(CONFIG_PATH) as f:
            return yaml.safe_load(f)
    except Exception as e:
        logging.warning(f"Could not load config: {e}")
        return {}

def search_bangladesh_banking_general(api_key, from_date):
    """Search for general Bangladesh banking news"""
    url = "https://newsapi.org/v2/everything"
    
    search_queries = [
        "Bangladesh banking sector",
        "Bangladesh Bank central bank",
        "Bangladesh financial sector",
        "Bangladesh banking crisis",
        "Bangladesh bank NPL",
        "Bangladesh monetary policy",
        "Bangladesh bank merger",
        "Bangladesh digital banking",
        "Bangladesh mobile banking",
        "Bangladesh remittance"
    ]
    
    all_articles = []
    
    for query in search_queries:
        params = {
            "q": query,
            "from": from_date,
            "language": "en",
            "sortBy": "publishedAt",
            "apiKey": api_key,
            "pageSize": 15
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            articles = response.json().get("articles", [])
            
            for article in articles:
                article['search_query'] = query
                article['category'] = 'banking_general'
                article['country'] = 'bangladesh'
            
            all_articles.extend(articles)
            logging.info(f"Found {len(articles)} articles for query: {query}")
            time.sleep(1)
            
        except Exception as e:
            logging.error(f"Error searching for '{query}': {e}")
    
    return all_articles

def search_bank_specific_news(api_key, from_date, banks):
    """Search for news about specific banks"""
    url = "https://newsapi.org/v2/everything"
    all_articles = []
    
    for bank in banks:
        query = f'"{bank}" Bangladesh'
        
        params = {
            "q": query,
            "from": from_date,
            "language": "en",
            "sortBy": "relevancy",
            "apiKey": api_key,
            "pageSize": 8
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            articles = response.json().get("articles", [])
            
            for article in articles:
                article['search_query'] = query
                article['bank'] = bank
                article['category'] = 'bank_specific'
                article['country'] = 'bangladesh'
                
                # Check if article contains banking-sensitive keywords
                text = f"{article.get('title', '')} {article.get('description', '')}".lower()
                article['is_banking_sensitive'] = any(
                    keyword.lower() in text for keyword in BANKING_KEYWORDS
                )
            
            # Prioritize banking-sensitive news
            banking_sensitive = [a for a in articles if a.get('is_banking_sensitive')]
            if banking_sensitive:
                all_articles.extend(banking_sensitive)
                logging.info(f"Found {len(banking_sensitive)} banking-sensitive articles for {bank}")
            elif articles:
                all_articles.extend(articles[:3])
                logging.info(f"Found {len(articles[:3])} general articles for {bank}")
            
            time.sleep(1)
            
        except Exception as e:
            logging.error(f"Error searching for bank '{bank}': {e}")
    
    return all_articles

def search_international_banking_news(api_key, from_date):
    """Search for major international banking news"""
    url = "https://newsapi.org/v2/everything"
    
    # Focus on major international banking topics
    queries = [
        "Federal Reserve interest rate",
        "IMF global banking",
        "World Bank lending",
        "international banking crisis",
        "global banking regulation",
        "central bank policy",
        "international monetary policy",
        "global financial stability"
    ]
    
    all_articles = []
    
    for query in queries:
        params = {
            "q": query,
            "from": from_date,
            "language": "en",
            "sortBy": "relevancy",
            "apiKey": api_key,
            "pageSize": 10,
            "sources": "reuters,bloomberg,financial-times,the-wall-street-journal"
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            articles = response.json().get("articles", [])
            
            for article in articles:
                article['search_query'] = query
                article['category'] = 'international_banking'
                article['country'] = 'international'
            
            # Only take top 3 most relevant international articles per query
            all_articles.extend(articles[:3])
            logging.info(f"Found {len(articles[:3])} international articles for: {query}")
            time.sleep(1)
            
        except Exception as e:
            logging.error(f"Error searching international news '{query}': {e}")
    
    return all_articles

def scrape_financial_express_banking():
    """Scrape Financial Express Bangladesh banking news"""
    articles = []
    
    try:
        logging.info("Scraping Financial Express Banking...")
        url = "https://thefinancialexpress.com.bd/trade-market"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        headlines = soup.find_all(['h2', 'h3', 'h4'], limit=25)
        
        for headline in headlines:
            text = headline.get_text().strip()
            link_tag = headline.find('a') if headline.name != 'a' else headline
            link = link_tag.get('href', '') if link_tag else ''
            
            if link and not link.startswith('http'):
                link = f"https://thefinancialexpress.com.bd{link}"
            
            # Filter for banking-related news
            if text and len(text) > 15:
                text_lower = text.lower()
                if any(kw in text_lower for kw in ['bank', 'loan', 'deposit', 'interest', 'credit', 'financial']):
                    articles.append({
                        "title": text,
                        "description": text,
                        "url": link or url,
                        "source": "Financial Express BD",
                        "category": "scraped_bd",
                        "country": "bangladesh",
                        "publishedAt": datetime.now().isoformat()
                    })
        
        logging.info(f"Scraped {len(articles)} banking articles from Financial Express")
        
    except Exception as e:
        logging.error(f"Error scraping Financial Express: {e}")
    
    return articles

def scrape_tbs_banking():
    """Scrape The Business Standard Bangladesh banking news"""
    articles = []
    
    try:
        logging.info("Scraping The Business Standard Banking...")
        url = "https://www.tbsnews.net/economy/banking"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        article_items = soup.find_all('article', limit=25)
        
        for item in article_items:
            title_tag = item.find(['h1', 'h2', 'h3', 'a'])
            if title_tag:
                text = title_tag.get_text().strip()
                link = title_tag.get('href', '') if title_tag.name == 'a' else ''
                
                if not link:
                    link_tag = item.find('a', href=True)
                    link = link_tag['href'] if link_tag else ''
                
                if link and not link.startswith('http'):
                    link = f"https://www.tbsnews.net{link}"
                
                if text and len(text) > 15:
                    articles.append({
                        "title": text,
                        "description": text,
                        "url": link or url,
                        "source": "The Business Standard",
                        "category": "scraped_bd",
                        "country": "bangladesh",
                        "publishedAt": datetime.now().isoformat()
                    })
        
        logging.info(f"Scraped {len(articles)} articles from TBS Banking")
        
    except Exception as e:
        logging.error(f"Error scraping TBS: {e}")
    
    return articles

def scrape_daily_star_banking():
    """Scrape The Daily Star Bangladesh banking/economy news"""
    articles = []
    
    try:
        logging.info("Scraping The Daily Star Banking...")
        url = "https://www.thedailystar.net/business/economy"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        article_links = soup.find_all('a', href=lambda x: x and '/business/' in x, limit=30)
        
        seen = set()
        for link_tag in article_links:
            text = link_tag.get_text().strip()
            link = link_tag.get('href', '')
            
            if link and not link.startswith('http'):
                link = f"https://www.thedailystar.net{link}"
            
            if text and len(text) > 20 and link not in seen:
                text_lower = text.lower()
                if any(kw in text_lower for kw in ['bank', 'loan', 'deposit', 'interest', 'credit', 'financial', 'bb ', 'bangladesh bank']):
                    articles.append({
                        "title": text,
                        "description": text,
                        "url": link,
                        "source": "The Daily Star",
                        "category": "scraped_bd",
                        "country": "bangladesh",
                        "publishedAt": datetime.now().isoformat()
                    })
                    seen.add(link)
        
        logging.info(f"Scraped {len(articles)} banking articles from The Daily Star")
        
    except Exception as e:
        logging.error(f"Error scraping The Daily Star: {e}")
    
    return articles

def deduplicate_articles(articles):
    """Remove duplicate articles based on title similarity"""
    seen_titles = set()
    unique_articles = []
    
    for article in articles:
        title = article.get('title', '').lower().strip()
        
        if title in seen_titles:
            continue
        
        # Simple similarity check
        is_duplicate = False
        for seen_title in seen_titles:
            title_words = set(title.split())
            seen_words = set(seen_title.split())
            if len(title_words & seen_words) / max(len(title_words), 1) > 0.8:
                is_duplicate = True
                break
        
        if not is_duplicate:
            seen_titles.add(title)
            unique_articles.append(article)
    
    return unique_articles

def rank_articles_by_relevance(articles):
    """Rank articles by banking relevance"""
    scored_articles = []
    
    for article in articles:
        score = 0
        text = f"{article.get('title', '')} {article.get('description', '')}".lower()
        
        # HUGE boost for Bangladesh news
        if article.get('country') == 'bangladesh':
            score += 100
        
        # Higher score for banking-sensitive keywords
        for keyword in BANKING_KEYWORDS:
            if keyword.lower() in text:
                score += 3
        
        # Higher score for bank-specific news
        if article.get('category') == 'bank_specific':
            score += 5
        
        # Higher score if marked as banking sensitive
        if article.get('is_banking_sensitive'):
            score += 10
        
        # Score for Bangladesh Bank mentions
        if 'bangladesh bank' in text or 'bb governor' in text:
            score += 15
        
        article['relevance_score'] = score
        scored_articles.append(article)
    
    # Sort by: 1) Country (Bangladesh first), 2) Relevance score
    return sorted(scored_articles, key=lambda x: (
        0 if x.get('country') == 'bangladesh' else 1,
        -x.get('relevance_score', 0)
    ))

def fetch_banking_news(max_banks=10):
    """
    Fetch comprehensive banking news
    
    Returns:
        List of articles with enhanced metadata
    """
    setup_logging()
    logging.info("="*70)
    logging.info("Starting Bangladesh Banking News Collection")
    logging.info("="*70)
    
    config = load_config()
    api_key = config.get("news_api_key")
    
    if not api_key:
        logging.error("No API key found in config")
        return []
    
    from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    logging.info(f"Searching for news from {from_date} onwards")
    
    all_articles = []
    
    # 1. Search general Bangladesh banking news
    logging.info("\n1. Searching general Bangladesh banking news...")
    general_news = search_bangladesh_banking_general(api_key, from_date)
    all_articles.extend(general_news)
    
    # 2. Search bank-specific news
    logging.info(f"\n2. Searching news for top {max_banks} banks...")
    bank_news = search_bank_specific_news(api_key, from_date, BD_BANKS[:max_banks])
    all_articles.extend(bank_news)
    
    # 3. Search international banking news (limited)
    logging.info("\n3. Searching top international banking news...")
    intl_news = search_international_banking_news(api_key, from_date)
    all_articles.extend(intl_news)
    
    # 4. Scrape Bangladesh newspapers
    logging.info("\n4. Scraping Bangladesh newspapers...")
    scraped_fe = scrape_financial_express_banking()
    scraped_tbs = scrape_tbs_banking()
    scraped_ds = scrape_daily_star_banking()
    
    all_articles.extend(scraped_fe)
    all_articles.extend(scraped_tbs)
    all_articles.extend(scraped_ds)
    
    # Remove duplicates
    logging.info("\n5. Removing duplicates...")
    unique_articles = deduplicate_articles(all_articles)
    logging.info(f"Removed {len(all_articles) - len(unique_articles)} duplicates")
    
    # Rank by relevance
    logging.info("\n6. Ranking articles by banking relevance...")
    ranked_articles = rank_articles_by_relevance(unique_articles)
    
    # Format articles
    formatted_articles = []
    for article in ranked_articles:
        formatted_articles.append({
            'title': article.get('title', 'No title'),
            'description': article.get('description', ''),
            'url': article.get('url', ''),
            'source': article.get('source', {}).get('name', article.get('source', 'Unknown')),
            'publishedAt': article.get('publishedAt', ''),
            'category': article.get('category', 'general'),
            'bank': article.get('bank', ''),
            'is_banking_sensitive': article.get('is_banking_sensitive', False),
            'relevance_score': article.get('relevance_score', 0),
            'country': article.get('country', 'international')
        })
    
    logging.info("="*70)
    logging.info(f"SUMMARY: Collected {len(formatted_articles)} unique articles")
    logging.info(f"  - Bangladesh articles: {sum(1 for a in formatted_articles if a['country'] == 'bangladesh')}")
    logging.info(f"  - International articles: {sum(1 for a in formatted_articles if a['country'] == 'international')}")
    logging.info(f"  - Banking-sensitive: {sum(1 for a in formatted_articles if a['is_banking_sensitive'])}")
    logging.info("="*70)
    
    return formatted_articles

if __name__ == "__main__":
    articles = fetch_banking_news(max_banks=8)
    
    print(f"\n{'='*70}")
    print("TOP 15 MOST RELEVANT BANKING ARTICLES:")
    print(f"{'='*70}\n")
    
    for i, article in enumerate(articles[:15], 1):
        country_flag = "🇧🇩" if article['country'] == 'bangladesh' else "🌍"
        sensitive = "🔴" if article.get('is_banking_sensitive') else ""
        print(f"{i}. {country_flag} [{article['relevance_score']}⭐] {sensitive} {article['title'][:80]}")
        print(f"   Source: {article['source']}")
        print()
