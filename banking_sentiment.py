"""
Simple keyword-based sentiment analysis for banking news
"""

# Positive banking keywords
POSITIVE_KEYWORDS = [
    "profit", "growth", "increase", "rise", "gain", "surge", "boom",
    "expansion", "strong", "robust", "recovery", "improved", "positive",
    "success", "milestone", "achievement", "record", "high", "upward",
    "strengthen", "stable", "confidence", "approved", "launched",
    "innovation", "digital transformation", "advancement", "upgrade",
    "excellent", "outstanding", "breakthrough", "efficient", "boost",
    "dividend", "bonus", "reward", "investment", "opportunity",
    "compliance", "transparent", "good governance", "rating upgrade",
    "deposits surge", "remittance growth", "loan recovery"
]

# Negative banking keywords
NEGATIVE_KEYWORDS = [
    "loss", "decline", "fall", "drop", "crisis", "default", "fraud",
    "scam", "scandal", "corruption", "embezzlement", "irregularity",
    "penalty", "fine", "sanction", "investigation", "probe", "arrest",
    "npl", "non-performing", "bad loan", "writeoff", "provision",
    "liquidity crisis", "insolvency", "bankruptcy", "collapse", "failure",
    "downgrade", "warning", "concern", "worry", "fear", "panic",
    "lawsuit", "legal action", "violation", "breach", "mismanagement",
    "weak", "poor", "struggling", "trouble", "difficulty", "challenge",
    "risk", "threat", "pressure", "stress", "uncertainty", "volatile",
    "layoff", "job cut", "closure", "suspension", "restriction",
    "dollar crisis", "reserve fall", "inflation"
]

def classify_sentiment(text):
    """
    Classify sentiment of banking news article
    
    Args:
        text: Article title and description combined
    
    Returns:
        str: 'positive', 'negative', or 'neutral'
    """
    if not text:
        return 'neutral'
    
    text_lower = text.lower()
    
    # Count positive and negative keywords
    positive_count = sum(1 for word in POSITIVE_KEYWORDS if word in text_lower)
    negative_count = sum(1 for word in NEGATIVE_KEYWORDS if word in text_lower)
    
    # Special banking rules
    # Strong negative indicators
    if any(word in text_lower for word in ['fraud', 'scam', 'embezzlement', 'default', 'crisis', 'collapse']):
        negative_count += 3
    
    # Strong positive indicators
    if any(word in text_lower for word in ['profit surge', 'record profit', 'strong growth', 'expansion']):
        positive_count += 2
    
    # NPL is always negative in banking context
    if 'npl' in text_lower or 'non-performing' in text_lower:
        negative_count += 2
    
    # Loan recovery is positive
    if 'loan recovery' in text_lower or 'debt recovery' in text_lower:
        positive_count += 2
    
    # Classify based on counts
    if positive_count > negative_count:
        return 'positive'
    elif negative_count > positive_count:
        return 'negative'
    else:
        return 'neutral'

def get_sentiment_score(text):
    """
    Get numerical sentiment score
    
    Returns:
        float: Score from -1 (very negative) to 1 (very positive)
    """
    if not text:
        return 0.0
    
    text_lower = text.lower()
    
    positive_count = sum(1 for word in POSITIVE_KEYWORDS if word in text_lower)
    negative_count = sum(1 for word in NEGATIVE_KEYWORDS if word in text_lower)
    
    total = positive_count + negative_count
    if total == 0:
        return 0.0
    
    score = (positive_count - negative_count) / total
    return max(-1.0, min(1.0, score))
