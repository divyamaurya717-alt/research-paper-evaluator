"""
===================================================
  analyzer.py  —  NLP Analysis Pipeline
  Modules: PDF Extraction, Preprocessing, Scoring
===================================================
"""

import re
import math
import requests
import PyPDF2
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.probability import FreqDist

# Ensure NLTK data is downloaded (Safe for production)
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt_tab', quiet=True)
except:
    pass
from textblob import TextBlob

# ── Download required NLTK data (first run only) ──
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("averaged_perceptron_tagger", quiet=True)


# ═══════════════════════════════════════════════════
#  MODULE 1: PDF TEXT EXTRACTION
# ═══════════════════════════════════════════════════

def extract_text_from_pdf(filepath: str) -> str:
    """
    Uses PyPDF2 to read each page of the PDF and
    concatenate all text into a single string.
    """
    text = ""
    with open(filepath, "rb") as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        total_pages = len(reader.pages)

        for page_num in range(total_pages):
            page = reader.pages[page_num]
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"

    return text.strip(), total_pages


# ═══════════════════════════════════════════════════
#  MODULE 2: TEXT PREPROCESSING
# ═══════════════════════════════════════════════════

def preprocess_text(raw_text: str) -> dict:
    """
    Cleans the raw text and returns:
    - cleaned text
    - list of sentences
    - list of all words
    - list of meaningful words (stop words removed)
    """

    # Remove special characters, numbers used as references [1], [2]
    cleaned = re.sub(r'\[\d+\]', '', raw_text)         # Remove [1], [23]
    cleaned = re.sub(r'\s+', ' ', cleaned)              # Collapse whitespace
    cleaned = re.sub(r'[^\w\s.,;:!?-]', '', cleaned)   # Keep punctuation
    cleaned = cleaned.strip()

    # Tokenize into sentences and words
    sentences = sent_tokenize(cleaned)
    all_words = word_tokenize(cleaned.lower())

    # Remove stop words and punctuation
    stop_words = set(stopwords.words("english"))
    meaningful_words = [
        w for w in all_words
        if w.isalpha() and w not in stop_words and len(w) > 2
    ]

    return {
        "cleaned_text": cleaned,
        "sentences": sentences,
        "all_words": all_words,
        "meaningful_words": meaningful_words,
    }


# ═══════════════════════════════════════════════════
#  MODULE 3: KEYWORD EXTRACTION (using NLTK + spaCy)
# ═══════════════════════════════════════════════════

def extract_keywords(meaningful_words: list, cleaned_text: str, top_n: int = 10) -> list:
    """
    Combines two strategies:
    1. NLTK FreqDist  → most frequent meaningful words
    2. spaCy NER      → named entities (organizations, tech terms)
    Returns top N keywords.
    """

    # Strategy 1: Frequency Distribution
    freq_dist = FreqDist(meaningful_words)
    freq_keywords = [word for word, _ in freq_dist.most_common(top_n * 2)]

    # Strategy 2: spaCy Named Entity Recognition
    # Disabled due to dll incompatibilities on Windows
    entity_keywords = []

    # Merge both lists and deduplicate
    combined = list(dict.fromkeys(freq_keywords + entity_keywords))
    return combined[:top_n]


# ═══════════════════════════════════════════════════
#  MODULE 4: READABILITY SCORE (Flesch Reading Ease)
# ═══════════════════════════════════════════════════

def count_syllables(word: str) -> int:
    """Approximate syllable count using vowel groups."""
    word = word.lower()
    vowels = "aeiou"
    count = 0
    prev_was_vowel = False
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_was_vowel:
            count += 1
        prev_was_vowel = is_vowel
    return max(1, count)


def calculate_readability(sentences: list, all_words: list) -> dict:
    """
    Flesch Reading Ease Formula:
    Score = 206.835
            - 1.015  * (words / sentences)
            - 84.6   * (syllables / words)

    Higher score = easier to read.
    Research papers typically score 0–30 (difficult).

    We normalize this to a 0–10 scale for our quality scoring.
    """
    num_sentences = max(len(sentences), 1)
    word_list = [w for w in all_words if w.isalpha()]
    num_words = max(len(word_list), 1)
    num_syllables = sum(count_syllables(w) for w in word_list)

    # Flesch Formula
    flesch_score = (
        206.835
        - 1.015 * (num_words / num_sentences)
        - 84.6  * (num_syllables / num_words)
    )

    # Clamp between 0 and 100
    flesch_score = max(0, min(100, flesch_score))

    # Interpretation
    if flesch_score >= 60:
        level = "Easy"
    elif flesch_score >= 30:
        level = "Medium"
    else:
        level = "Difficult (Academic)"

    # Normalize to 0–10 for scoring (academic papers get full marks for being complex)
    # A score of 0–30 (hard) means it's likely academic → good
    normalized = round(10 - (flesch_score / 10), 2)
    normalized = max(0, min(10, normalized))

    return {
        "flesch_score": round(flesch_score, 2),
        "level": level,
        "normalized_score": normalized,
        "word_count": num_words,
        "sentence_count": num_sentences,
        "avg_words_per_sentence": round(num_words / num_sentences, 1),
    }


# ═══════════════════════════════════════════════════
#  MODULE 5: CONTENT QUALITY SCORE
# ═══════════════════════════════════════════════════

def calculate_content_score(cleaned_text: str, sentences: list,
                             meaningful_words: list, pages: int) -> dict:
    """
    Content quality based on several heuristics:
    1. Length: Papers should have 1500+ meaningful words
    2. Section detection: Abstract, Introduction, Conclusion, References
    3. Sentiment neutrality: Research should be neutral (TextBlob)
    4. Vocabulary richness: Unique word ratio
    """

    scores = {}
    breakdown = {}

    # --- 1. Length Score (0–10) ---
    word_count = len(meaningful_words)
    if word_count >= 3000:
        scores["length"] = 10
    elif word_count >= 2000:
        scores["length"] = 7
    elif word_count >= 1000:
        scores["length"] = 4
    else:
        scores["length"] = 2

    breakdown["word_count"] = word_count
    breakdown["pages"] = pages

    # --- 2. Section Detection Score (0–10) ---
    text_lower = cleaned_text.lower()
    important_sections = [
        "abstract", "introduction", "methodology", "methods",
        "results", "discussion", "conclusion", "references",
        "literature review", "related work", "experiments"
    ]
    found = [s for s in important_sections if s in text_lower]
    section_score = min(10, len(found) * 1.5)
    scores["sections"] = round(section_score, 1)
    breakdown["sections_found"] = found

    # --- 3. Sentiment Neutrality Score (0–10) ---
    # Research papers should be objective (polarity near 0)
    blob = TextBlob(cleaned_text[:3000])
    polarity = abs(blob.sentiment.polarity)  # 0 = neutral, 1 = very opinionated
    neutrality_score = round((1 - polarity) * 10, 2)
    scores["neutrality"] = neutrality_score
    breakdown["sentiment_polarity"] = round(blob.sentiment.polarity, 3)

    # --- 4. Vocabulary Richness (Type-Token Ratio) ---
    all_words_lower = [w.lower() for w in meaningful_words]
    unique_words = set(all_words_lower)
    ttr = len(unique_words) / max(len(all_words_lower), 1)
    vocab_score = round(min(10, ttr * 20), 2)
    scores["vocabulary"] = vocab_score
    breakdown["unique_words"] = len(unique_words)
    breakdown["ttr"] = round(ttr, 3)

    # --- Combine into Content Score (0–10) ---
    content_score = (
        scores["length"]      * 0.30 +
        scores["sections"]    * 0.35 +
        scores["neutrality"]  * 0.20 +
        scores["vocabulary"]  * 0.15
    )

    return {
        "content_score": round(content_score, 2),
        "sub_scores": scores,
        "breakdown": breakdown,
    }


# ═══════════════════════════════════════════════════
#  MODULE 6: CITATION LOOKUP (Semantic Scholar API)
# ═══════════════════════════════════════════════════

def get_citation_score(title: str) -> dict:
    """
    Searches the FREE Semantic Scholar API for the paper title.
    If found, retrieves the citation count.
    Returns a score from 0–10 based on citation count.

    Semantic Scholar API docs:
    https://api.semanticscholar.org/graph/v1/paper/search
    """

    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": title[:100],  # Limit query length
        "fields": "title,citationCount,year,authors",
        "limit": 1,
    }

    try:
        response = requests.get(base_url, params=params, timeout=8)
        data = response.json()

        if "data" in data and len(data["data"]) > 0:
            paper = data["data"][0]
            citation_count = paper.get("citationCount", 0) or 0
            year = paper.get("year", "N/A")
            authors = [a.get("name", "") for a in paper.get("authors", [])]

            # Score: logarithmic scale (50+ citations = 10/10)
            if citation_count == 0:
                score = 0
            elif citation_count < 5:
                score = 2
            elif citation_count < 20:
                score = 4
            elif citation_count < 50:
                score = 6
            elif citation_count < 100:
                score = 8
            else:
                score = 10

            return {
                "found": True,
                "citation_count": citation_count,
                "year": year,
                "authors": authors[:4],
                "citation_score": score,
            }
        else:
            return {
                "found": False,
                "citation_count": 0,
                "citation_score": 2,  # Stricter default score for unknown papers
                "note": "Paper not found on Semantic Scholar. Using baseline score.",
            }

    except Exception as e:
        return {
            "found": False,
            "citation_count": 0,
            "citation_score": 2,
            "note": f"API unavailable: {str(e)}",
        }


# ═══════════════════════════════════════════════════
#  MODULE 7: SUMMARY GENERATION
# ═══════════════════════════════════════════════════

def generate_summary(sentences: list, meaningful_words: list, top_n: int = 5) -> str:
    """
    Extractive summarization using sentence scoring.
    """

    # Build word frequency dictionary
    freq_dist = FreqDist(meaningful_words)
    top_words = set([w for w, _ in freq_dist.most_common(30)])

    # Score each sentence
    sentence_scores = {}
    for i, sentence in enumerate(sentences):
        words_in_sent = word_tokenize(sentence.lower())
        score = sum(1 for w in words_in_sent if w in top_words)
        if 10 <= len(words_in_sent) <= 50:
            score *= 1.2
        sentence_scores[i] = score

    # Pick top N sentence indices, sorted by original position
    top_indices = sorted(
        sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:top_n]
    )

    summary = " ".join(sentences[i] for i in top_indices if i < len(sentences))
    return summary if summary else "Unable to generate summary."


# ═══════════════════════════════════════════════════
#  MODULE 8: TITLE EXTRACTION
# ═══════════════════════════════════════════════════

def extract_title(text: str) -> str:
    """
    Heuristic: Title is usually in the first few lines.
    """
    lines = text.split("\n")
    for line in lines[:15]:
        line = line.strip()
        if 15 < len(line) < 200 and not line.startswith("http"):
            return line
    return "Unknown Title"


# ═══════════════════════════════════════════════════
#  MODULE 9: FINAL QUALITY SCORE & CLASSIFICATION
# ═══════════════════════════════════════════════════

def compute_final_score(readability_norm: float,
                        citation_score: float,
                        content_score: float) -> dict:
    """
    Final Quality Score Formula:
    Quality Score = (Readability * 2) + (Citations * 4) + (Content * 4)
    """

    readability_contribution = readability_norm * 2
    citation_contribution    = citation_score   * 4
    content_contribution     = content_score    * 4

    total = readability_contribution + citation_contribution + content_contribution
    total = round(min(100, max(0, total)), 1)

    if total >= 75:
        classification = "Good Paper"
        badge = "✅"
        color = "green"
        message = "This paper meets professional academic standards."
    elif total >= 45:
        classification = "Average Paper"
        badge = "⚠️"
        color = "orange"
        message = "This paper is informative but lacks depth or authority."
    else:
        classification = "Poor Paper"
        badge = "❌"
        color = "red"
        message = "This paper needs significant rework in structure and content."

    return {
        "total_score": total,
        "classification": classification,
        "badge": badge,
        "color": color,
        "message": message,
        "score_breakdown": {
            "readability_contribution": round(readability_contribution, 1),
            "citation_contribution":    round(citation_contribution, 1),
            "content_contribution":     round(content_contribution, 1),
        },
    }



# ═══════════════════════════════════════════════════
#  MODULE 10: WRITING STYLE ANALYSIS
# ═══════════════════════════════════════════════════

def analyze_writing_style(sentences: list) -> dict:
    """
    Analyzes sentence variety and complexity.
    """
    sentence_lengths = [len(word_tokenize(s)) for s in sentences]
    avg_len = sum(sentence_lengths) / max(len(sentence_lengths), 1)
    
    # Calculate variance for "variety"
    variance = sum((l - avg_len) ** 2 for l in sentence_lengths) / max(len(sentence_lengths), 1)
    variety_score = min(10, math.sqrt(variance) / 2)
    
    # Heuristic for "Academic Tone"
    long_sentences = sum(1 for l in sentence_lengths if l > 25)
    academic_tone = min(10, (long_sentences / max(len(sentences), 1)) * 40)
    
    return {
        "avg_sentence_length": round(avg_len, 1),
        "sentence_variety": round(variety_score, 1),
        "academic_tone": round(academic_tone, 1),
        "style_notes": "Sophisticated" if academic_tone > 7 else "Standard"
    }


# ═══════════════════════════════════════════════════
#  MAIN PIPELINE: analyze_paper()
# ═══════════════════════════════════════════════════

def analyze_paper(filepath: str) -> dict:
    """
    Master function that runs the full analysis pipeline.
    """

    print(f"\nAnalyzing: {filepath}")

    # Step 1: Extract text
    raw_text, pages = extract_text_from_pdf(filepath)
    if len(raw_text) < 100:
        raise ValueError("Could not extract meaningful text from this PDF. It may be scanned/image-based.")

    # Step 2: Preprocess
    preprocessed = preprocess_text(raw_text)

    # Step 3: Extract title
    title = extract_title(raw_text)
    
    # Step 4: Keywords
    keywords = extract_keywords(
        preprocessed["meaningful_words"],
        preprocessed["cleaned_text"]
    )

    # Step 5: Readability
    readability = calculate_readability(
        preprocessed["sentences"],
        preprocessed["all_words"]
    )

    # Step 6: Content score
    content = calculate_content_score(
        preprocessed["cleaned_text"],
        preprocessed["sentences"],
        preprocessed["meaningful_words"],
        pages
    )

    # Step 7: Citations
    citations = get_citation_score(title)

    # Step 8: Summary
    summary = generate_summary(
        preprocessed["sentences"],
        preprocessed["meaningful_words"]
    )
    
    # Step 9: Writing Style
    style = analyze_writing_style(preprocessed["sentences"])

    # Step 11: Originality Check (Heuristic)
    if citations["found"]:
        originality_score = 45  # Already published somewhere
        originality_status = "High Risk (Already Published)"
    else:
        originality_score = 95
        originality_status = "High (Likely Original)"

    # Step 12: Final score
    final = compute_final_score(
        readability_norm=readability["normalized_score"],
        citation_score=citations["citation_score"],
        content_score=content["content_score"],
    )

    return {
        "title": title,
        "pages": pages,
        "summary": summary,
        "keywords": keywords,
        "readability": readability,
        "content": content,
        "citations": citations,
        "style": style,
        "originality": {
            "score": originality_score,
            "status": originality_status
        },
        "final_score": final,
    }
