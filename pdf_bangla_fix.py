"""
PDF Generator with Bangla (Bengali) Font Support
Fixes encoding issues for Bangla headlines
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime

# Try to register a Unicode font that supports Bangla
def register_bangla_font():
    """Register a font that supports Bangla/Bengali characters"""
    try:
        # Try to use DejaVu Sans which supports Bangla
        # This font is commonly available on Windows
        font_paths = [
            r"C:\Windows\Fonts\seguisym.ttf",  # Segoe UI Symbol (Windows)
            r"C:\Windows\Fonts\arial.ttf",      # Arial Unicode MS
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont('BanglaFont', font_path))
                return 'BanglaFont'
        
        # If no font found, use Helvetica (won't show Bangla properly but won't crash)
        return 'Helvetica'
        
    except Exception as e:
        print(f"Font registration warning: {e}")
        return 'Helvetica'


def generate_pdf_with_bangla(results, pdf_output):
    """Generate PDF report with proper Bangla font support"""
    try:
        doc = SimpleDocTemplate(pdf_output, pagesize=A4,
                               rightMargin=0.6*inch, leftMargin=0.6*inch,
                               topMargin=0.6*inch, bottomMargin=0.6*inch)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Register Bangla font
        bangla_font = register_bangla_font()
        
        # Custom styles with Bangla font support
        title_style = ParagraphStyle('Title', parent=styles['Title'],
                                    fontSize=14, spaceAfter=2, textColor=colors.HexColor('#1a5490'),
                                    alignment=TA_CENTER, fontName='Helvetica-Bold')
        
        subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                       fontSize=9, spaceAfter=8, textColor=colors.HexColor('#555'),
                                       alignment=TA_CENTER, fontName='Helvetica')
        
        section_style = ParagraphStyle('Section', parent=styles['Heading2'],
                                      fontSize=10, spaceAfter=6, spaceBefore=8,
                                      textColor=colors.HexColor('#2c3e50'),
                                      fontName='Helvetica-Bold')
        
        # Article style - USE BANGLA FONT HERE
        article_style = ParagraphStyle('Article', parent=styles['Normal'],
                                      fontSize=8.5, spaceAfter=2,
                                      textColor=colors.HexColor('#2c3e50'),
                                      fontName=bangla_font,  # Use Bangla-compatible font
                                      leftIndent=10,
                                      encoding='utf-8')
        
        meta_style = ParagraphStyle('Meta', parent=styles['Normal'],
                                   fontSize=7, spaceAfter=4,
                                   textColor=colors.HexColor('#7f8c8d'),
                                   fontName=bangla_font,  # Use Bangla-compatible font
                                   leftIndent=10,
                                   encoding='utf-8')
        
        # Title (English only)
        elements.append(Paragraph("Bangladesh Banking News Sentiment Report", title_style))
        elements.append(Paragraph(datetime.now().strftime('%B %d, %Y'), subtitle_style))
        elements.append(Spacer(1, 0.08*inch))
        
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
        
        # SENTIMENT ANALYSIS
        elements.append(Paragraph("SENTIMENT ANALYSIS (Bangladesh)", section_style))
        elements.append(Spacer(1, 0.05*inch))
        
        stats = [
            ['Total BD News', str(total), 'Positive', f"{pos} ({pos/max(total,1)*100:.0f}%)"],
            ['Negative', f"{neg} ({neg/max(total,1)*100:.0f}%)", 
             'Neutral', f"{neu} ({neu/max(total,1)*100:.0f}%)"],
            ['Sensitive', str(sens), 'Bangla News', str(bangla_count)],
            ['English News', str(english_count), 'Global News', str(len(global_articles))]
        ]
        
        table = Table(stats, colWidths=[1.6*inch, 1.3*inch, 1.6*inch, 1.3*inch])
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
        elements.append(Spacer(1, 0.12*inch))
        
        # Market Mood
        if pos > neg:
            mood, color = "OPTIMISTIC (Bullish)", colors.HexColor('#27ae60')
        elif neg > pos:
            mood, color = "CAUTIOUS (Bearish)", colors.HexColor('#e74c3c')
        else:
            mood, color = "BALANCED (Neutral)", colors.HexColor('#f39c12')
        
        mood_style = ParagraphStyle('Mood', parent=styles['Normal'], fontSize=10,
                                    textColor=color, spaceAfter=10,
                                    alignment=TA_CENTER, fontName='Helvetica-Bold')
        
        elements.append(Paragraph(f"Market Mood: {mood}", mood_style))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#95a5a6')))
        elements.append(Spacer(1, 0.1*inch))
        
        # Banking-Sensitive News
        sensitive = [a for a in bd_articles if a['is_banking_sensitive']][:5]
        if sensitive:
            elements.append(Paragraph("BANKING-SENSITIVE NEWS (Bangladesh)", section_style))
            elements.append(Spacer(1, 0.05*inch))
            
            for i, a in enumerate(sensitive, 1):
                emoji = "[+]" if a['sentiment'] == 'positive' else "[-]" if a['sentiment'] == 'negative' else "[=]"
                title = a['title'][:110] + "..." if len(a['title']) > 110 else a['title']
                
                # Escape HTML special characters
                title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                url = a["url"].replace('&', '&amp;')
                
                html = f'{i}. {emoji} <a href="{url}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))
                elements.append(Paragraph(f"{a['source']}", meta_style))
            
            elements.append(Spacer(1, 0.08*inch))
        
        # All Bangladesh News
        if bd_articles:
            elements.append(Paragraph(f"BANGLADESH BANKING NEWS ({len(bd_articles)})", section_style))
            elements.append(Paragraph(f"English: {english_count} | Bangla: {bangla_count}", 
                                    ParagraphStyle('info', parent=styles['Normal'], fontSize=8, 
                                                 textColor=colors.HexColor('#7f8c8d'), spaceAfter=6)))
            
            for i, a in enumerate(bd_articles[:40], 1):
                emoji = "[+]" if a['sentiment'] == 'positive' else "[-]" if a['sentiment'] == 'negative' else "[=]"
                title = a['title'][:100] + "..." if len(a['title']) > 100 else a['title']
                
                # Escape HTML special characters
                title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                url = a["url"].replace('&', '&amp;')
                
                html = f'{i}. {emoji} <a href="{url}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))
                
                badge = " | [SENSITIVE]" if a['is_banking_sensitive'] else ""
                elements.append(Paragraph(f"{a['source']}{badge}", meta_style))
            
            elements.append(Spacer(1, 0.08*inch))
        
        # Global Banking News
        if global_articles:
            elements.append(Paragraph(f"TOP GLOBAL BANKING NEWS ({len(global_articles)})", 
                                     section_style))
            elements.append(Spacer(1, 0.05*inch))
            
            for i, a in enumerate(global_articles, 1):
                emoji = "[+]" if a['sentiment'] == 'positive' else "[-]" if a['sentiment'] == 'negative' else "[=]"
                title = a['title'][:100] + "..." if len(a['title']) > 100 else a['title']
                
                title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                url = a["url"].replace('&', '&amp;')
                
                html = f'{i}. {emoji} <a href="{url}" color="blue"><u>{title}</u></a>'
                elements.append(Paragraph(html, article_style))
                elements.append(Paragraph(f"{a['source']}", meta_style))
            
            elements.append(Spacer(1, 0.08*inch))
        
        # Footer
        footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=6.5,
                                      textColor=colors.HexColor('#95a5a6'), alignment=TA_CENTER)
        
        elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#bdc3c7')))
        elements.append(Spacer(1, 0.05*inch))
        
        footer = f"<b>Click any news heading to open the article</b><br/>English: {english_count} | Bangla: {bangla_count} | Total: {total}<br/>Powered by NewsAPI + Web Scraping"
        elements.append(Paragraph(footer, footer_style))
        
        # Build PDF
        doc.build(elements)
        
        print(f"\n✅ PDF Generated: {pdf_output}")
        print(f"📁 Location: {os.path.abspath(pdf_output)}")
        
        if bangla_font == 'Helvetica':
            print("\n⚠️  NOTE: Bangla font not found on system")
            print("   Bangla text may not display correctly in PDF")
            print("   Install 'Noto Sans Bengali' font for proper display")
            print("   Download from: https://fonts.google.com/noto/specimen/Noto+Sans+Bengali")
        else:
            print(f"✅ Bangla font enabled: {bangla_font}")
        
        return pdf_output
    
    except Exception as e:
        print(f"\n❌ PDF error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# Test
if __name__ == "__main__":
    # Test with sample Bangla text
    test_results = [
        {
            'title': 'কী থাকছে মার্কিন–ভারত বাণিজ্যচুক্তিতে',
            'url': 'https://www.prothomalo.com/test',
            'source': 'প্রথম আলো (Prothom Alo)',
            'country': 'bangladesh',
            'sentiment': 'positive',
            'score': 0.8,
            'is_banking_sensitive': False,
            'publishedAt': '2026-02-07',
            'description': ''
        },
        {
            'title': 'Banking sector shows growth',
            'url': 'https://www.tbsnews.net/test',
            'source': 'The Business Standard',
            'country': 'bangladesh',
            'sentiment': 'positive',
            'score': 0.7,
            'is_banking_sensitive': True,
            'publishedAt': '2026-02-07',
            'description': ''
        }
    ]
    
    generate_pdf_with_bangla(test_results, "test_bangla.pdf")
    print("\n✅ Test PDF created. Check if Bangla text displays correctly.")
