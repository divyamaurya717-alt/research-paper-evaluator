# 🔬 Research Paper Quality Evaluation System
### Class 12 AI Project — Inspired by Semantic Scholar

---

## 📁 FOLDER STRUCTURE

```
research-evaluator/
│
├── backend/
│   ├── app.py              ← Flask API server (main entry point)
│   ├── analyzer.py         ← Full NLP analysis pipeline
│   ├── requirements.txt    ← Python dependencies
│   ├── setup.sh            ← One-time setup script
│   └── uploads/            ← Temp folder for uploaded PDFs (auto-created)
│
├── frontend/
│   ├── public/
│   │   └── index.html      ← HTML shell
│   ├── src/
│   │   ├── App.js          ← Root React component (page router)
│   │   ├── App.css         ← Global styles & CSS variables
│   │   ├── index.js        ← React entry point
│   │   ├── pages/
│   │   │   ├── UploadPage.js   ← PDF upload interface
│   │   │   ├── UploadPage.css
│   │   │   ├── ResultsPage.js  ← Results dashboard
│   │   │   └── ResultsPage.css
│   │   └── components/
│   │       ├── ScoreGauge.js   ← Circular SVG score gauge
│   │       ├── ScoreBar.js     ← Animated progress bar
│   │       ├── ScoreBar.css
│   │       ├── KeywordCloud.js ← Keyword tag cloud
│   │       └── KeywordCloud.css
│   └── package.json
│
├── docs/
│   ├── README.md           ← This file
│   ├── PROJECT_SUMMARY.md  ← 2-page project summary
│   └── PPT_OUTLINE.md      ← Slide-by-slide PPT outline
```

---

## ⚙️ HOW TO RUN THE PROJECT LOCALLY

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm

---

### STEP 1 — Clone / Download the project
```bash
# If using git:
git clone <your-repo-url>
cd research-evaluator

# Or simply unzip the project folder and navigate into it
```

---

### STEP 2 — Set up the Backend

```bash
# Navigate to backend folder
cd backend

# (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate          # Mac/Linux
venv\Scripts\activate             # Windows

# Install all Python dependencies
pip install -r requirements.txt

# Download the spaCy English model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('averaged_perceptron_tagger'); nltk.download('punkt_tab')"

# Start the Flask server
python app.py
```

✅ Backend will run at: **http://localhost:5000**

---

### STEP 3 — Set up the Frontend

Open a **new terminal window**:

```bash
# Navigate to frontend folder
cd frontend

# Install Node packages
npm install

# Start the React development server
npm start
```

✅ Frontend will open at: **http://localhost:3000**

---

### STEP 4 — Use the Application

1. Open **http://localhost:3000** in your browser
2. Drag and drop a research paper PDF (or click to browse)
3. Click **"Analyze Paper →"**
4. Wait 5–15 seconds for analysis to complete
5. View the full results dashboard

---

## 🌐 SEMANTIC SCHOLAR API INTEGRATION

### What is the Semantic Scholar API?
Semantic Scholar is a free academic search engine by the Allen Institute for AI.
It provides a **free, no-key-required REST API** to look up paper metadata.

### Endpoint Used
```
GET https://api.semanticscholar.org/graph/v1/paper/search
    ?query=<paper title>
    &fields=title,citationCount,year,authors
    &limit=1
```

### How the Integration Works (in `analyzer.py`)

```python
def get_citation_score(title: str) -> dict:
    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": title[:100],
        "fields": "title,citationCount,year,authors",
        "limit": 1,
    }
    response = requests.get(base_url, params=params, timeout=8)
    data = response.json()
    # data["data"][0]["citationCount"] gives the count
```

### Citation → Score Mapping

| Citations | Score |
|-----------|-------|
| 0         | 0     |
| 1–4       | 2     |
| 5–19      | 4     |
| 20–49     | 6     |
| 50–99     | 8     |
| 100+      | 10    |

### Notes
- No API key is required
- Rate limit: ~100 requests/5 minutes
- If the paper is not found, a default score of 3/10 is used

---

## 🧮 QUALITY SCORE FORMULA

```
Quality Score (0–100) =
    (Readability Normalized Score  ×  20)   ← 20% weight
  + (Citation Score                ×  40)   ← 40% weight
  + (Content Score                 ×  40)   ← 40% weight
```

All three input scores are on a **0–10 scale**.

### Sub-score Calculations

**1. Readability Normalized Score (0–10)**
Uses the Flesch Reading Ease formula:
```
Flesch = 206.835 - 1.015(words/sentences) - 84.6(syllables/words)
```
Academic papers score low (0–30) on Flesch → inverted to reward complexity.

**2. Citation Score (0–10)**
Direct lookup from Semantic Scholar API, mapped logarithmically.

**3. Content Score (0–10)**
Weighted average of:
- Length score (30%) — word count
- Section detection (35%) — abstract, intro, methods, etc.
- Sentiment neutrality (20%) — research should be objective
- Vocabulary richness (15%) — type-token ratio

### Classification
| Score   | Class          |
|---------|----------------|
| 80–100  | ✅ Good Paper   |
| 50–79   | ⚠️ Average Paper |
| 0–49    | ❌ Poor Paper   |

---

## 🧠 MODULE EXPLANATIONS

### Module 1: PDF Extraction (`PyPDF2`)
Reads each page of the uploaded PDF and extracts raw text.
Limitation: Cannot read scanned/image-based PDFs (needs OCR).

### Module 2: Text Preprocessing (`NLTK`)
- Removes reference markers like [1], [23]
- Tokenizes into sentences (`sent_tokenize`) and words (`word_tokenize`)
- Removes stop words ("the", "is", "and") to get meaningful words

### Module 3: Keyword Extraction (`NLTK` + `spaCy`)
- **NLTK FreqDist**: Finds most frequent meaningful words
- **spaCy NER**: Extracts named entities (organizations, products, events)
- Merges both for comprehensive keyword list

### Module 4: Readability (`Custom Formula`)
Implements the Flesch Reading Ease formula using syllable counting.
Academic papers typically score 0–30 (very difficult) — which is expected and good.

### Module 5: Content Scoring (`TextBlob` + heuristics)
Multi-factor scoring: document length, section structure detection,
sentiment neutrality (via TextBlob), and vocabulary richness (type-token ratio).

### Module 6: Citation Lookup (`Semantic Scholar API`)
HTTP GET request to the free Semantic Scholar REST API.
Returns citation count, year, and author names.

### Module 7: Summary Generation (`NLTK`)
Extractive summarization: scores sentences by frequency of top-30 keywords,
returns the top 5 highest-scoring sentences in original order.

### Module 8: Final Scoring
Weighted combination of all three scores into a 0–100 quality score
with automatic classification.

---

## 📊 SAMPLE OUTPUT (JSON from API)

```json
{
  "title": "Attention Is All You Need",
  "pages": 15,
  "summary": "We propose the Transformer architecture based solely on attention mechanisms...",
  "keywords": ["attention", "transformer", "encoder", "decoder", "model", "neural"],
  "readability": {
    "flesch_score": 18.4,
    "level": "Difficult (Academic)",
    "normalized_score": 8.2,
    "word_count": 5823,
    "sentence_count": 312,
    "avg_words_per_sentence": 18.7
  },
  "content": {
    "content_score": 7.8,
    "sub_scores": {
      "length": 10,
      "sections": 9.0,
      "neutrality": 8.6,
      "vocabulary": 7.2
    },
    "breakdown": {
      "sections_found": ["abstract", "introduction", "methodology", "results", "conclusion", "references"],
      "word_count": 5823,
      "unique_words": 2104,
      "ttr": 0.361
    }
  },
  "citations": {
    "found": true,
    "citation_count": 82341,
    "year": 2017,
    "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
    "citation_score": 10
  },
  "final_score": {
    "total_score": 87.6,
    "classification": "Good Paper",
    "badge": "✅",
    "color": "green",
    "message": "This paper meets high academic quality standards.",
    "score_breakdown": {
      "readability_contribution": 16.4,
      "citation_contribution": 40.0,
      "content_contribution": 31.2
    }
  }
}
```

---

## ❓ VIVA QUESTIONS & ANSWERS

**Q1. What is the purpose of your project?**
A: This project automatically evaluates the quality of research papers using NLP techniques. It extracts text from PDFs, analyzes readability, content structure, and retrieves real citation data from Semantic Scholar to produce a 0–100 quality score.

**Q2. What is NLP? How is it used here?**
A: NLP stands for Natural Language Processing — a branch of AI that enables computers to understand human language. We use it for tokenization (splitting text into words/sentences), stop word removal, keyword extraction using frequency analysis, named entity recognition using spaCy, sentiment analysis using TextBlob, and extractive text summarization.

**Q3. What is tokenization?**
A: Tokenization is the process of splitting text into smaller units called tokens. Word tokenization splits "Hello World" into ["Hello", "World"]. Sentence tokenization splits a paragraph into individual sentences. NLTK's `word_tokenize` and `sent_tokenize` functions do this.

**Q4. What are stop words?**
A: Stop words are common words like "the", "is", "and", "in" that appear frequently but carry little meaning. We remove them so our keyword extraction focuses on meaningful, content-bearing words.

**Q5. Explain the Flesch Reading Ease formula.**
A: Flesch Reading Ease = 206.835 − 1.015×(words/sentences) − 84.6×(syllables/words). A score of 0–30 means very difficult text (typical for academic papers), 60–100 means easy text (like children's books). Higher sentence complexity and longer words reduce the score.

**Q6. What is spaCy used for in your project?**
A: spaCy is a powerful NLP library used for Named Entity Recognition (NER). It identifies entities like organization names, product names, and events in the text. We use these as additional keywords beyond simple frequency counting.

**Q7. What is the Semantic Scholar API?**
A: Semantic Scholar is a free academic search engine by the Allen Institute for AI. Their API lets us search for any paper by title and retrieve metadata like citation count, publication year, and author names — all for free without an API key.

**Q8. Why is citation count weighted at 40%?**
A: Citations are the most widely accepted measure of academic impact. A paper cited hundreds of times has been validated by many researchers. It's the strongest single signal of quality, so we give it the highest weight.

**Q9. What is TextBlob and what does it do here?**
A: TextBlob is a simple NLP library that provides sentiment analysis. It returns a polarity score from -1 (very negative) to +1 (very positive). Research papers should be neutral (close to 0), so we use 1 − |polarity| as a neutrality score.

**Q10. What is extractive summarization?**
A: Extractive summarization selects the most important existing sentences from the original text rather than generating new text. We score each sentence based on how many high-frequency keywords it contains, then return the top 5 sentences in their original order.

**Q11. What is BERT and why didn't you use it?**
A: BERT (Bidirectional Encoder Representations from Transformers) is a deep learning model by Google that understands context in text. It could improve summarization and keyword extraction but requires significant computational resources (GPU) and is complex to implement. Our project uses classical NLP techniques that run on any laptop without a GPU.

**Q12. What is the type-token ratio?**
A: Type-Token Ratio (TTR) = unique words ÷ total words. A higher TTR means richer vocabulary. Academic papers typically have high TTR because they use domain-specific terminology. TTR of 0.3–0.5 is normal for longer texts.

**Q13. What is Flask and why did you choose it?**
A: Flask is a lightweight Python web framework for building APIs. We chose it because it's simple, beginner-friendly, and perfectly suited for serving a single-endpoint analysis API. The `/analyze` endpoint accepts PDF uploads and returns JSON results.

**Q14. How does the React frontend communicate with Flask?**
A: React uses the `axios` library to send an HTTP POST request to `http://localhost:5000/analyze` with the PDF file in a FormData object. Flask receives the file, processes it, and returns a JSON response. CORS (Cross-Origin Resource Sharing) is enabled on Flask so React can call it from a different port.

**Q15. What are the limitations of your project?**
A: (1) Cannot process scanned/image PDFs (needs OCR). (2) Citation lookup depends on paper being indexed in Semantic Scholar. (3) Summary is extractive, not abstractive. (4) Readability formula works best for English text. (5) Content scoring is heuristic-based, not ML-based.

---

## 🚧 LIMITATIONS & FUTURE SCOPE

### Current Limitations
1. **Scanned PDFs**: PyPDF2 cannot extract text from image-based PDFs. Solution: integrate Tesseract OCR.
2. **English only**: NLP models (NLTK, spaCy) are trained on English. Non-English papers will give poor results.
3. **Citation accuracy**: Title matching is fuzzy; slightly different titles may not be found.
4. **Extractive summary**: Cannot paraphrase or generate new sentences like a human.
5. **No persistent storage**: Results are not saved anywhere after analysis.
6. **Local only**: Not deployed to a cloud server.

### Future Scope
1. **BERT/Transformers**: Use `sentence-transformers` for semantic similarity, better summarization with `facebook/bart-large-cnn`.
2. **OCR Integration**: Add Tesseract OCR to handle scanned PDFs.
3. **Multi-language support**: Use multilingual spaCy models.
4. **PDF Metadata**: Extract DOI, journal name, abstract section precisely.
5. **Graph Visualization**: Show citation network using D3.js.
6. **User Accounts**: Save analysis history with a database (SQLite/PostgreSQL).
7. **Plagiarism Detection**: Compare paper sections against a corpus.
8. **Cloud Deployment**: Deploy Flask on Render/Railway and React on Vercel.
9. **Batch Processing**: Allow uploading multiple papers for comparison.
10. **Export Report**: Generate a PDF report of the evaluation.
