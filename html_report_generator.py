"""
HTML Report Generator - Perfect Bangla Support
Alternative to PDF - displays Bangla perfectly in any browser
"""

from datetime import datetime
import os


def generate_html_report(results, output_file="banking_news_report.html"):
    """Generate HTML report with perfect Bangla text support"""
    
    # Separate Bangladesh and Global
    bd_articles = [a for a in results if a['country'] == 'bangladesh']
    global_articles = [a for a in results if a['country'] == 'global']
    
    # Stats
    total = len(bd_articles)
    pos = sum(1 for a in bd_articles if a['sentiment'] == 'positive')
    neg = sum(1 for a in bd_articles if a['sentiment'] == 'negative')
    neu = sum(1 for a in bd_articles if a['sentiment'] == 'neutral')
    sens = sum(1 for a in bd_articles if a['is_banking_sensitive'])
    
    # Count Bangla articles
    bangla_sources = ['প্রথম আলো', 'যুগান্তর', 'সমকাল']
    bangla_count = sum(1 for a in bd_articles if any(src in a['source'] for src in bangla_sources))
    english_count = total - bangla_count
    
    # Market mood
    if pos > neg:
        mood = "📈 OPTIMISTIC (Bullish)"
        mood_color = "#27ae60"
    elif neg > pos:
        mood = "📉 CAUTIOUS (Bearish)"
        mood_color = "#e74c3c"
    else:
        mood = "⚖️ BALANCED (Neutral)"
        mood_color = "#f39c12"
    
    # Generate HTML
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Bangladesh Banking News Report - {datetime.now().strftime('%Y-%m-%d')}</title>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;700&family=Roboto:wght@400;700&display=swap');
            
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Roboto', 'Noto Sans Bengali', sans-serif;
                line-height: 1.6;
                color: #333;
                background: #f5f5f5;
                padding: 20px;
            }}
            
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            
            .header {{
                background: linear-gradient(135deg, #006a4e 0%, #00a86b 100%);
                color: white;
                padding: 30px;
                border-radius: 10px;
                text-align: center;
                margin-bottom: 30px;
            }}
            
            .header h1 {{
                font-size: 28px;
                margin-bottom: 10px;
            }}
            
            .header .date {{
                font-size: 14px;
                opacity: 0.9;
            }}
            
            .stats {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}
            
            .stat-box {{
                background: #ecf0f1;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
            }}
            
            .stat-number {{
                font-size: 32px;
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 5px;
            }}
            
            .stat-label {{
                font-size: 14px;
                color: #7f8c8d;
            }}
            
            .mood {{
                background: {mood_color};
                color: white;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
                font-size: 20px;
                font-weight: bold;
                margin-bottom: 30px;
            }}
            
            .section {{
                margin: 30px 0;
            }}
            
            .section-title {{
                background: #34495e;
                color: white;
                padding: 15px;
                border-radius: 5px;
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 15px;
            }}
            
            .subsection {{
                font-size: 14px;
                color: #7f8c8d;
                margin-bottom: 10px;
                font-style: italic;
            }}
            
            .article {{
                padding: 15px;
                margin: 10px 0;
                background: #f8f9fa;
                border-left: 4px solid #3498db;
                border-radius: 5px;
                transition: all 0.3s;
            }}
            
            .article:hover {{
                background: #e8f4f8;
                transform: translateX(5px);
            }}
            
            .article.positive {{
                border-left-color: #27ae60;
            }}
            
            .article.negative {{
                border-left-color: #e74c3c;
            }}
            
            .article.sensitive {{
                border-left-color: #e74c3c;
                border-left-width: 6px;
                background: #fff5f5;
            }}
            
            .article-title {{
                font-size: 16px;
                margin-bottom: 5px;
            }}
            
            .article-title a {{
                color: #2c3e50;
                text-decoration: none;
                font-weight: 500;
            }}
            
            .article-title a:hover {{
                color: #3498db;
                text-decoration: underline;
            }}
            
            .article-meta {{
                font-size: 13px;
                color: #7f8c8d;
            }}
            
            .badge {{
                display: inline-block;
                padding: 3px 8px;
                border-radius: 3px;
                font-size: 11px;
                margin-right: 5px;
                font-weight: bold;
            }}
            
            .badge-positive {{
                background: #d4edda;
                color: #155724;
            }}
            
            .badge-negative {{
                background: #f8d7da;
                color: #721c24;
            }}
            
            .badge-neutral {{
                background: #e2e3e5;
                color: #383d41;
            }}
            
            .badge-sensitive {{
                background: #ff0000;
                color: white;
            }}
            
            .badge-bangla {{
                background: #006a4e;
                color: white;
            }}
            
            .footer {{
                margin-top: 40px;
                padding: 20px;
                background: #ecf0f1;
                border-radius: 5px;
                text-align: center;
                font-size: 12px;
                color: #7f8c8d;
            }}
            
            .bangla {{
                font-family: 'Noto Sans Bengali', sans-serif;
            }}
            
            @media print {{
                body {{
                    background: white;
                    padding: 0;
                }}
                .container {{
                    box-shadow: none;
                }}
                .article:hover {{
                    transform: none;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🇧🇩 Bangladesh Banking News Report</h1>
                <div class="date">বাংলাদেশ ব্যাংকিং নিউজ রিপোর্ট | {datetime.now().strftime('%B %d, %Y')}</div>
            </div>
            
            <div class="stats">
                <div class="stat-box">
                    <div class="stat-number">{total}</div>
                    <div class="stat-label">Total Bangladesh News</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #27ae60;">{pos}</div>
                    <div class="stat-label">Positive ({pos/max(total,1)*100:.0f}%)</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #e74c3c;">{neg}</div>
                    <div class="stat-label">Negative ({neg/max(total,1)*100:.0f}%)</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #95a5a6;">{neu}</div>
                    <div class="stat-label">Neutral ({neu/max(total,1)*100:.0f}%)</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #e74c3c;">{sens}</div>
                    <div class="stat-label">Banking-Sensitive</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #006a4e;">{bangla_count}</div>
                    <div class="stat-label">Bangla News (বাংলা)</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #3498db;">{english_count}</div>
                    <div class="stat-label">English News</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #7f8c8d;">{len(global_articles)}</div>
                    <div class="stat-label">Global News</div>
                </div>
            </div>
            
            <div class="mood">
                {mood}
            </div>
    """
    
    # Banking-Sensitive News
    sensitive = [a for a in bd_articles if a['is_banking_sensitive']][:5]
    if sensitive:
        html += """
            <div class="section">
                <div class="section-title">🔴 BANKING-SENSITIVE NEWS (Priority Alert)</div>
        """
        for i, a in enumerate(sensitive, 1):
            sentiment_class = a['sentiment']
            sentiment_badge = f'<span class="badge badge-{sentiment_class}">{sentiment_class.upper()}</span>'
            is_bangla = any(src in a['source'] for src in bangla_sources)
            bangla_badge = '<span class="badge badge-bangla">বাংলা</span>' if is_bangla else ''
            
            html += f"""
                <div class="article sensitive {sentiment_class}">
                    <div class="article-title">
                        {i}. {sentiment_badge}<span class="badge badge-sensitive">SENSITIVE</span>{bangla_badge}
                        <a href="{a['url']}" target="_blank" class="{'bangla' if is_bangla else ''}">{a['title']}</a>
                    </div>
                    <div class="article-meta">{a['source']}</div>
                </div>
            """
        html += "</div>"
    
    # All Bangladesh News
    if bd_articles:
        html += f"""
            <div class="section">
                <div class="section-title">📰 BANGLADESH BANKING NEWS ({len(bd_articles)})</div>
                <div class="subsection">English: {english_count} | বাংলা (Bangla): {bangla_count}</div>
        """
        
        for i, a in enumerate(bd_articles[:50], 1):
            sentiment_class = a['sentiment']
            sentiment_badge = f'<span class="badge badge-{sentiment_class}">{sentiment_class[:3].upper()}</span>'
            is_bangla = any(src in a['source'] for src in bangla_sources)
            bangla_badge = '<span class="badge badge-bangla">বাংলা</span>' if is_bangla else ''
            sensitive_badge = '<span class="badge badge-sensitive">SENSITIVE</span>' if a['is_banking_sensitive'] else ''
            
            html += f"""
                <div class="article {sentiment_class} {'sensitive' if a['is_banking_sensitive'] else ''}">
                    <div class="article-title">
                        {i}. {sentiment_badge}{sensitive_badge}{bangla_badge}
                        <a href="{a['url']}" target="_blank" class="{'bangla' if is_bangla else ''}">{a['title']}</a>
                    </div>
                    <div class="article-meta">{a['source']}</div>
                </div>
            """
        
        html += "</div>"
    
    # Global News
    if global_articles:
        html += f"""
            <div class="section">
                <div class="section-title">🌍 TOP GLOBAL BANKING NEWS ({len(global_articles)})</div>
        """
        
        for i, a in enumerate(global_articles, 1):
            sentiment_class = a['sentiment']
            sentiment_badge = f'<span class="badge badge-{sentiment_class}">{sentiment_class[:3].upper()}</span>'
            
            html += f"""
                <div class="article {sentiment_class}">
                    <div class="article-title">
                        {i}. {sentiment_badge}
                        <a href="{a['url']}" target="_blank">{a['title']}</a>
                    </div>
                    <div class="article-meta">{a['source']}</div>
                </div>
            """
        
        html += "</div>"
    
    # Footer
    html += f"""
            <div class="footer">
                <p><strong>💡 Click any headline to open the full article</strong></p>
                <p>Total Articles: {total} | English: {english_count} | বাংলা (Bangla): {bangla_count} | Global: {len(global_articles)}</p>
                <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                <p>Powered by NewsAPI + Web Scraping | English & Bangla News Sources</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Save HTML file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"\n✅ HTML Report: {output_file}")
    print(f"📁 Location: {os.path.abspath(output_file)}")
    print(f"🌐 Open in browser: file:///{os.path.abspath(output_file).replace(os.sep, '/')}")
    print("\n✅ Bangla text will display PERFECTLY in any web browser!")
    
    return output_file
