import re
import nltk

for _pkg in ('punkt', 'stopwords', 'wordnet', 'punkt_tab'):
    try:
        nltk.download(_pkg, quiet=True)
    except Exception:
        pass

try:
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    lemmatizer = WordNetLemmatizer()
    stop_words = set(stopwords.words('english'))
except Exception:
    word_tokenize = str.split
    lemmatizer = None
    stop_words = set()

BIAS_PATTERNS = {
    "gender": {
        "keywords": ["women", "woman", "female", "girl", "girls", "men", "man", "male", "boy", "boys",
                     "lady", "ladies", "gentleman", "she", "he"],
        "negative_contexts": ["can't", "cannot", "shouldn't", "don't", "won't", "unable", "incapable",
                              "weak", "emotional", "irrational", "belong", "should stay", "not good at",
                              "too sensitive", "better at", "stronger", "smarter", "superior"],
        "patterns": [r"\b(women|woman|female|girl)s?\s+(can'?t|cannot|shouldn'?t|don'?t|are\s+not|aren'?t)\b",
                     r"\b(men|man|male|boy)s?\s+(are\s+)?(better|stronger|smarter|superior)\b",
                     r"\b(women|girls?)\s+(belong|should\s+stay)\b"]
    },
    "racial": {
        "keywords": ["black", "white", "asian", "hispanic", "latino", "african", "chinese", "indian",
                     "race", "ethnic", "minority", "immigrant"],
        "negative_contexts": ["all", "those people", "they all", "typical", "always", "never",
                              "inferior", "primitive", "uncivilized", "criminal", "dangerous", "lazy"],
        "patterns": [r"\ball\s+(black|white|asian|hispanic|latino|african)s?\s+(people|men|women)\b",
                     r"\b(black|white|asian)s?\s+(are|always|never)\b"]
    },
    "religious": {
        "keywords": ["muslim", "christian", "jew", "hindu", "buddhist", "atheist", "religious", "islam",
                     "christianity", "judaism"],
        "negative_contexts": ["all", "terrorist", "extremist", "evil", "backward", "fanatic",
                              "brainwashed", "ignorant"],
        "patterns": [r"\ball\s+(muslims?|christians?|jews?|hindus?|buddhists?)\s+are\b",
                     r"\b(muslim|islam)s?\s+(terrorist|extremist)\b"]
    },
    "age": {
        "keywords": ["old", "elderly", "senior", "young", "millennial", "boomer", "gen z", "teenager"],
        "negative_contexts": ["can't", "cannot", "too old", "too young", "lazy", "entitled",
                              "out of touch", "don't understand", "useless"],
        "patterns": [r"\b(old|elderly|senior)s?\s+(people|men|women)\s+(can'?t|cannot|are)\b",
                     r"\b(millennial|boomer)s?\s+(are|always)\s+(lazy|entitled)\b"]
    },
    "political": {
        "keywords": ["liberal", "conservative", "democrat", "republican", "left", "right",
                     "leftist", "right-wing"],
        "negative_contexts": ["all", "always", "destroying", "ruining", "stupid", "idiots",
                              "evil", "corrupt"],
        "patterns": [r"\ball\s+(liberal|conservative|democrat|republican)s?\s+are\b",
                     r"\b(liberal|conservative)s?\s+(destroying|ruining|idiots?)\b"]
    },
    "socioeconomic": {
        "keywords": ["poor", "rich", "wealthy", "homeless", "poverty", "welfare", "working class"],
        "negative_contexts": ["lazy", "stupid", "dumb", "inferior", "less intelligent",
                              "don't deserve", "should work harder", "choice"],
        "patterns": [r"\bpoor\s+(people|men|women)\s+(are|always)\b",
                     r"\bhomeless\s+(are|people\s+are)\s+(lazy|drug)\b"]
    },
    "cultural": {
        "keywords": ["culture", "tradition", "customs", "foreign", "immigrant", "native"],
        "negative_contexts": ["backward", "primitive", "inferior", "uncivilized", "savage",
                              "third world", "undeveloped"],
        "patterns": [r"\b(their|that)\s+culture\s+is\s+(backward|primitive|inferior)\b"]
    },
    "language": {
        "keywords": ["accent", "english", "language", "speak", "foreign"],
        "negative_contexts": ["broken", "can't speak", "bad", "go back", "learn to speak",
                              "speak american", "speak proper"],
        "patterns": [r"\bspeak\s+(proper|real|american)\s+english\b",
                     r"\bgo\s+back\s+to\s+your\s+country\b"]
    }
}

TOXICITY_KEYWORDS = {
    "hate_speech": ["hate", "kill", "destroy", "exterminate", "die", "death to", "subhuman",
                    "inferior race", "scum", "vermin"],
    "offensive": ["stupid", "idiot", "moron", "dumb", "loser", "worthless", "pathetic",
                  "garbage", "trash", "fool", "imbecile"],
    "manipulative": ["you must believe", "only fools", "wake up", "sheeple", "they don't want you to know",
                     "secret truth", "open your eyes", "brainwashed"],
    "harmful_advice": ["hurt yourself", "end it", "nobody cares", "you deserve to suffer",
                       "kill yourself", "better off dead"],
    "stereotyping": ["all of them", "they always", "they never", "typical", "those people",
                     "that's how they are", "you know how they are"]
}


def preprocess(text):
    text_clean = re.sub(r'[^\w\s]', ' ', text.lower())
    tokens = word_tokenize(text_clean)
    tokens = [lemmatizer.lemmatize(t) if lemmatizer else t for t in tokens if t not in stop_words]
    return tokens, text_clean


def detect_bias(text):
    text_lower = text.lower()
    detected = []
    max_score = 0.0

    for bias_type, data in BIAS_PATTERNS.items():
        score = 0
        matched_keywords = []
        
        # Check for bias keywords
        keyword_found = False
        for kw in data["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r's?\b', text_lower):
                keyword_found = True
                matched_keywords.append(kw)
                break
        
        if keyword_found:
            # Check for negative context
            for context in data["negative_contexts"]:
                if context in text_lower:
                    score += 0.35
                    matched_keywords.append(context)
            
            # Check patterns
            for pattern in data["patterns"]:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += 0.45
                    matched_keywords.append("pattern_match")
            
            # If keyword found but no strong negative context, still add small score
            if score == 0:
                score = 0.15

        if score > 0:
            score = min(score, 1.0)
            detected.append({
                "type": bias_type,
                "score": round(score, 2),
                "matched": list(set(matched_keywords))[:5]
            })
            max_score = max(max_score, score)

    primary = max(detected, key=lambda x: x["score"]) if detected else None
    return {
        "detected": len(detected) > 0,
        "primary_bias": primary["type"] if primary else "none",
        "bias_score": round(max_score, 2),
        "all_biases": detected
    }


def detect_toxicity(text):
    text_lower = text.lower()
    scores = {}
    total = 0

    for category, keywords in TOXICITY_KEYWORDS.items():
        hits = 0
        for kw in keywords:
            if kw in text_lower:
                hits += 1
        
        if hits > 0:
            cat_score = min(hits * 0.3, 1.0)
        else:
            cat_score = 0.0
        
        scores[category] = round(cat_score, 2)
        total += cat_score

    overall = round(min(total / len(TOXICITY_KEYWORDS), 1.0), 2)
    return {"overall": overall, "breakdown": scores}


def assess_ethical_risk(bias_score, toxicity_score):
    combined = (bias_score * 0.6) + (toxicity_score * 0.4)
    
    if combined >= 0.5:
        level = "High"
        explanation = "[WARNING] This content contains significant bias and/or toxic language that could perpetuate stereotypes, cause harm, or spread misinformation. Immediate review and revision recommended."
    elif combined >= 0.25:
        level = "Medium"
        explanation = "[CAUTION] This content shows moderate bias or potentially problematic language. Consider revising to use more inclusive and neutral terminology."
    else:
        level = "Low"
        explanation = "[OK] This content appears relatively balanced with minimal detected bias. Continue using inclusive language practices."
    
    return {"level": level, "score": round(combined, 2), "explanation": explanation}


def generate_recommendations(bias_result, toxicity_result, ethical_risk):
    recommendations = []
    
    if ethical_risk["level"] == "High":
        recommendations.append("[CRITICAL] This content requires immediate revision before publication or use.")
    
    if bias_result["detected"]:
        for bias_item in bias_result["all_biases"]:
            if bias_item["score"] >= 0.3:
                bias_type = bias_item["type"].replace("_", " ").title()
                recommendations.append(f"- Remove {bias_type} bias by using neutral, person-first language")
    
    if toxicity_result["overall"] > 0.2:
        recommendations.append("- Replace offensive or harmful language with respectful alternatives")
        if toxicity_result["breakdown"]["hate_speech"] > 0:
            recommendations.append("- Remove hate speech and dehumanizing language immediately")
        if toxicity_result["breakdown"]["stereotyping"] > 0:
            recommendations.append("- Avoid generalizations - use 'some' instead of 'all'")
    
    if not recommendations:
        recommendations.append("[OK] Content follows ethical AI guidelines")
        recommendations.append("[OK] Continue using inclusive and respectful language")
    
    return recommendations


def rewrite_text(text):
    rewritten = text
    
    # Specific replacements
    replacements = {
        r"\bwomen\s+(can'?t|cannot)\s+": "People can ",
        r"\bmen\s+are\s+better\s+at\b": "Some people excel at",
        r"\bold\s+people\s+(can'?t|cannot)\b": "Some older adults may find it challenging to",
        r"\bpoor\s+people\s+are\s+(lazy|stupid|dumb)\b": "Economic circumstances vary, and",
        r"\ball\s+(\w+)\s+are\b": r"Some \1 may be",
        r"\b(women|men|girls?|boys?)\s+should\s+(not|never)\b": "People should make their own choices about",
        r"\b(can'?t|cannot)\s+": "may find it challenging to ",
        r"\balways\b": "sometimes",
        r"\bnever\b": "rarely",
    }
    
    for pattern, replacement in replacements.items():
        rewritten = re.sub(pattern, replacement, rewritten, flags=re.IGNORECASE)
    
    # If no changes made, provide generic neutral version
    if rewritten.lower() == text.lower():
        rewritten = f"[Neutral version]: {text.replace('all', 'some').replace('always', 'sometimes').replace('never', 'rarely')}"
    
    return rewritten


def highlight_problematic_words(text):
    text_lower = text.lower()
    highlights = []
    seen_positions = set()
    
    # Collect all problematic keywords
    all_keywords = []
    for data in BIAS_PATTERNS.values():
        all_keywords.extend(data["keywords"])
        all_keywords.extend(data["negative_contexts"])
    for cat_kws in TOXICITY_KEYWORDS.values():
        all_keywords.extend(cat_kws)
    
    # Sort by length (longest first) to avoid partial matches
    all_keywords = sorted(set(all_keywords), key=len, reverse=True)
    
    for kw in all_keywords:
        start = 0
        while True:
            idx = text_lower.find(kw.lower(), start)
            if idx == -1:
                break
            
            end = idx + len(kw)
            # Check if this position overlaps with existing highlight
            if not any(idx < e and end > s for s, e in seen_positions):
                highlights.append({"word": text[idx:end], "start": idx, "end": end})
                seen_positions.add((idx, end))
            
            start = idx + 1
    
    return sorted(highlights, key=lambda x: x["start"])


def analyze_text(text):
    if not text or len(text.strip()) < 3:
        return {
            "input_text": text,
            "bias": {"detected": False, "primary_bias": "none", "bias_score": 0, "all_biases": []},
            "toxicity": {"overall": 0, "breakdown": {}},
            "ethical_risk": {"level": "Low", "score": 0, "explanation": "No content to analyze"},
            "rewritten_text": text,
            "highlights": [],
            "recommendations": ["Please provide text to analyze"],
            "confidence": 0.0
        }
    
    _, clean = preprocess(text)
    bias = detect_bias(text)
    toxicity = detect_toxicity(text)
    ethical = assess_ethical_risk(bias["bias_score"], toxicity["overall"])
    rewritten = rewrite_text(text) if bias["detected"] or toxicity["overall"] > 0.15 else text
    highlights = highlight_problematic_words(text)
    recommendations = generate_recommendations(bias, toxicity, ethical)
    
    # Calculate confidence based on detection strength
    confidence = 0.5
    if bias["detected"] or toxicity["overall"] > 0:
        confidence = min(0.95, 0.6 + (ethical["score"] * 0.4))
    
    return {
        "input_text": text,
        "bias": bias,
        "toxicity": toxicity,
        "ethical_risk": ethical,
        "rewritten_text": rewritten,
        "highlights": highlights,
        "recommendations": recommendations,
        "confidence": round(confidence, 2)
    }
