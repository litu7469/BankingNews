"""
Working Bangla News Scrapers - Based on test results
প্রথম আলো (Prothom Alo), যুগান্তর (Jugantor), সমকাল (Samakal)
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time


def scrape_prothom_alo():
    """Scrape Prothom Alo (প্রথম আলো) - WORKING"""
    articles = []
    try:
        print("  📰 Scraping প্রথম আলো (Prothom Alo - Bangla)...")
        
        url = "https://www.prothomalo.com"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            all_links = soup.find_all('a', href=True)
            
            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()
                
                # Filter for business/economy
                if any(section in href for section in ['/business/', '/economy/']):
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
            
            print(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            print(f"    ⚠️ Status {response.status_code}")
            
    except Exception as e:
        print(f"    ❌ Error: {str(e)[:50]}")
    
    return articles[:15]


def scrape_jugantor():
    """Scrape Jugantor (যুগান্তর) - WORKING"""
    articles = []
    try:
        print("  📰 Scraping যুগান্তর (Jugantor - Bangla)...")
        
        url = "https://www.jugantor.com/economics"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            all_links = soup.find_all('a', href=True)
            
            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()
                
                if '/economics/' in href and len(text) > 10 and text not in seen_titles:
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
            
            print(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            print(f"    ⚠️ Status {response.status_code}")
            
    except Exception as e:
        print(f"    ❌ Error: {str(e)[:50]}")
    
    return articles[:20]


def scrape_samakal():
    """Scrape Samakal (সমকাল) - WORKING"""
    articles = []
    try:
        print("  📰 Scraping সমকাল (Samakal - Bangla)...")
        
        url = "https://samakal.com/economics"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'bn,en;q=0.9'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            all_links = soup.find_all('a', href=True)
            
            seen_titles = set()
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()
                
                if any(section in href for section in ['/economics/', '/bank-insurance', '/stock-market', '/industry-trade']):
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
            
            print(f"    ✅ Found {len(articles)} Bangla articles")
        else:
            print(f"    ⚠️ Status {response.status_code}")
            
    except Exception as e:
        print(f"    ❌ Error: {str(e)[:50]}")
    
    return articles[:15]


def scrape_all_bangla_sources():
    """Scrape all working Bangla sources"""
    all_articles = []
    
    scrapers = [scrape_prothom_alo, scrape_jugantor, scrape_samakal]
    
    for scraper in scrapers:
        try:
            articles = scraper()
            all_articles.extend(articles)
            time.sleep(2)
        except Exception as e:
            print(f"    ❌ Error: {str(e)[:40]}")
    
    return all_articles
