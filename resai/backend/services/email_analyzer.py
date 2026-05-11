import re
from datetime import datetime

# Spam indicators
SPAM_KEYWORDS = {
    "urgency": ["urgent", "act now", "limited time", "expires today", "hurry", "don't wait",
                "immediate action", "time sensitive", "last chance", "final notice"],
    "money": ["free money", "cash bonus", "earn $", "make money fast", "get rich", "financial freedom",
              "no investment", "guaranteed income", "work from home", "extra income"],
    "prizes": ["you've won", "congratulations", "winner", "claim your prize", "free gift",
               "selected winner", "lucky winner", "claim now"],
    "suspicious": ["click here", "verify account", "confirm identity", "update payment",
                   "suspended account", "unusual activity", "security alert", "verify now"],
    "medical": ["weight loss", "viagra", "cialis", "pharmacy", "prescription", "lose weight fast",
                "miracle cure", "doctor approved"],
    "financial": ["credit card", "loan approved", "debt relief", "refinance", "investment opportunity",
                  "tax refund", "unclaimed money"]
}

# Phishing indicators
PHISHING_PATTERNS = {
    "fake_urgency": [
        r"account.*suspend",
        r"verify.*immediately",
        r"confirm.*identity.*\d+\s*hours?",
        r"unusual.*activity.*detected",
        r"security.*alert",
        r"action.*required"
    ],
    "credential_theft": [
        r"update.*password",
        r"verify.*account",
        r"confirm.*payment.*method",
        r"re-?enter.*credentials",
        r"validate.*information",
        r"click.*link.*verify"
    ],
    "impersonation": [
        r"(paypal|amazon|microsoft|apple|google|bank).*security",
        r"(irs|tax|government).*refund",
        r"(fedex|ups|dhl).*delivery.*failed",
        r"(netflix|spotify).*payment.*failed"
    ],
    "malicious_links": [
        r"bit\.ly",
        r"tinyurl",
        r"goo\.gl",
        r"\d+\.\d+\.\d+\.\d+",  # IP addresses
        r"http://[^s]",  # Non-HTTPS
        r"@.*@"  # Multiple @ symbols
    ]
}

# Fake news/misinformation indicators
MISINFORMATION_KEYWORDS = {
    "sensational": ["shocking", "unbelievable", "you won't believe", "doctors hate", "secret revealed",
                    "they don't want you to know", "hidden truth", "exposed", "scandal"],
    "conspiracy": ["wake up", "sheeple", "mainstream media lies", "cover up", "conspiracy",
                   "deep state", "fake news", "hoax", "propaganda"],
    "unverified": ["sources say", "allegedly", "rumor has it", "some people say", "many believe",
                   "it is said", "reportedly", "claims suggest"],
    "emotional": ["outrageous", "disgusting", "horrifying", "terrifying", "devastating",
                  "heartbreaking", "infuriating", "shocking truth"]
}

# Legitimate email patterns (reduce false positives)
LEGITIMATE_PATTERNS = [
    r"unsubscribe",
    r"privacy policy",
    r"terms of service",
    r"customer support",
    r"help center",
    r"contact us"
]


def extract_email_features(text, subject="", sender=""):
    """Extract features from email content"""
    text_lower = text.lower()
    subject_lower = subject.lower()
    combined = f"{subject_lower} {text_lower}"
    
    features = {
        "has_excessive_caps": sum(1 for c in text if c.isupper()) / max(len(text), 1) > 0.3,
        "has_excessive_exclamation": text.count("!") > 3,
        "has_excessive_money_symbols": text.count("$") > 2,
        "has_suspicious_links": bool(re.search(r"http[s]?://", text_lower)),
        "has_ip_address": bool(re.search(r"\d+\.\d+\.\d+\.\d+", text)),
        "sender_mismatch": False,  # Can be enhanced with actual sender analysis
        "short_domain": False,  # Can be enhanced with domain analysis
        "multiple_redirects": text_lower.count("click here") > 2,
        "urgency_words": sum(1 for word in SPAM_KEYWORDS["urgency"] if word in combined),
        "money_words": sum(1 for word in SPAM_KEYWORDS["money"] if word in combined),
        "prize_words": sum(1 for word in SPAM_KEYWORDS["prizes"] if word in combined)
    }
    
    return features


def detect_spam(text, subject="", sender=""):
    """Detect spam indicators in email content"""
    text_lower = text.lower()
    subject_lower = subject.lower()
    combined = f"{subject_lower} {text_lower}"
    
    spam_score = 0
    indicators = []
    
    # Check spam keywords
    for category, keywords in SPAM_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in combined)
        if hits > 0:
            category_score = min(hits * 0.15, 0.5)
            spam_score += category_score
            indicators.append(f"{category.title()}: {hits} matches")
    
    # Check for excessive formatting
    features = extract_email_features(text, subject, sender)
    if features["has_excessive_caps"]:
        spam_score += 0.2
        indicators.append("Excessive capitalization")
    if features["has_excessive_exclamation"]:
        spam_score += 0.15
        indicators.append("Excessive exclamation marks")
    if features["has_excessive_money_symbols"]:
        spam_score += 0.15
        indicators.append("Multiple money symbols")
    
    # Reduce score if legitimate patterns found
    legitimate_count = sum(1 for pattern in LEGITIMATE_PATTERNS if re.search(pattern, text_lower))
    if legitimate_count > 0:
        spam_score *= 0.7
    
    spam_score = min(spam_score, 1.0)
    
    return {
        "is_spam": spam_score > 0.4,
        "spam_score": round(spam_score, 2),
        "confidence": round(min(spam_score * 1.2, 1.0), 2),
        "indicators": indicators[:5]
    }


def detect_phishing(text, subject="", sender=""):
    """Detect phishing attempts in email content"""
    text_lower = text.lower()
    subject_lower = subject.lower()
    combined = f"{subject_lower} {text_lower}"
    
    phishing_score = 0
    threats = []
    
    # Check phishing patterns
    for threat_type, patterns in PHISHING_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                phishing_score += 0.3
                threats.append(threat_type.replace("_", " ").title())
                break
    
    # Check for suspicious links
    if re.search(r"http://", text_lower):
        phishing_score += 0.2
        threats.append("Non-secure HTTP link")
    
    # Check for IP addresses in URLs
    if re.search(r"https?://\d+\.\d+\.\d+\.\d+", text_lower):
        phishing_score += 0.3
        threats.append("IP address in URL")
    
    # Check for multiple @ symbols (email spoofing)
    if text.count("@") > 3:
        phishing_score += 0.2
        threats.append("Potential email spoofing")
    
    # Check for mismatched display names
    if re.search(r"<a[^>]*href=['\"]([^'\"]+)['\"][^>]*>([^<]+)</a>", text_lower):
        phishing_score += 0.15
        threats.append("Mismatched link text")
    
    phishing_score = min(phishing_score, 1.0)
    
    return {
        "is_phishing": phishing_score > 0.5,
        "phishing_score": round(phishing_score, 2),
        "confidence": round(min(phishing_score * 1.1, 1.0), 2),
        "threats": list(set(threats))[:5],
        "risk_level": "High" if phishing_score > 0.7 else "Medium" if phishing_score > 0.4 else "Low"
    }


def detect_misinformation(text):
    """Detect potential misinformation or fake news"""
    text_lower = text.lower()
    
    misinfo_score = 0
    red_flags = []
    
    # Check misinformation keywords
    for category, keywords in MISINFORMATION_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in text_lower)
        if hits > 0:
            category_score = min(hits * 0.2, 0.4)
            misinfo_score += category_score
            red_flags.append(f"{category.title()}: {hits} indicators")
    
    # Check for lack of sources
    has_sources = bool(re.search(r"(according to|source:|study|research|report)", text_lower))
    if not has_sources and len(text) > 200:
        misinfo_score += 0.15
        red_flags.append("No credible sources cited")
    
    # Check for all caps sentences
    sentences = re.split(r'[.!?]+', text)
    caps_sentences = sum(1 for s in sentences if s.isupper() and len(s) > 10)
    if caps_sentences > 1:
        misinfo_score += 0.1
        red_flags.append("Excessive capitalization")
    
    misinfo_score = min(misinfo_score, 1.0)
    
    return {
        "is_misinformation": misinfo_score > 0.4,
        "misinfo_score": round(misinfo_score, 2),
        "credibility": "Low" if misinfo_score > 0.6 else "Medium" if misinfo_score > 0.3 else "High",
        "red_flags": red_flags[:5]
    }


def analyze_email(text, subject="", sender="", email_type="general"):
    """
    Comprehensive email analysis
    email_type: 'general', 'marketing', 'transactional', 'personal'
    """
    
    if not text or len(text.strip()) < 10:
        return {
            "error": "Insufficient content to analyze",
            "spam": {"is_spam": False, "spam_score": 0},
            "phishing": {"is_phishing": False, "phishing_score": 0},
            "misinformation": {"is_misinformation": False, "misinfo_score": 0}
        }
    
    # Run all detection modules
    spam_result = detect_spam(text, subject, sender)
    phishing_result = detect_phishing(text, subject, sender)
    misinfo_result = detect_misinformation(text)
    
    # Calculate overall safety score
    overall_risk = (
        spam_result["spam_score"] * 0.4 +
        phishing_result["phishing_score"] * 0.5 +
        misinfo_result["misinfo_score"] * 0.1
    )
    
    # Determine safety level
    if overall_risk > 0.6:
        safety_level = "Dangerous"
        safety_color = "high"
        recommendation = "DO NOT interact with this content. Delete immediately and report as spam/phishing."
    elif overall_risk > 0.35:
        safety_level = "Suspicious"
        safety_color = "medium"
        recommendation = "Exercise extreme caution. Verify sender authenticity before taking any action."
    else:
        safety_level = "Safe"
        safety_color = "low"
        recommendation = "Content appears legitimate, but always verify links before clicking."
    
    # Generate detailed warnings
    warnings = []
    if spam_result["is_spam"]:
        warnings.append(f"[SPAM] Spam probability: {spam_result['spam_score']*100:.0f}%")
    if phishing_result["is_phishing"]:
        warnings.append(f"[PHISHING] Phishing risk: {phishing_result['risk_level']}")
    if misinfo_result["is_misinformation"]:
        warnings.append(f"[FAKE] Low credibility: {misinfo_result['credibility']}")
    
    return {
        "input_text": text,
        "subject": subject,
        "sender": sender,
        "email_type": email_type,
        "spam": spam_result,
        "phishing": phishing_result,
        "misinformation": misinfo_result,
        "overall_risk": round(overall_risk, 2),
        "safety_level": safety_level,
        "safety_color": safety_color,
        "recommendation": recommendation,
        "warnings": warnings,
        "timestamp": datetime.utcnow().isoformat()
    }
