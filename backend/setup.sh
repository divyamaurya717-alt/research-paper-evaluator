#!/bin/bash
# ─────────────────────────────────────────────
#  setup.sh  —  One-time backend setup script
# ─────────────────────────────────────────────
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo "📥 Downloading spaCy English model..."
python -m spacy download en_core_web_sm

echo "📥 Downloading NLTK data..."
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('averaged_perceptron_tagger'); nltk.download('punkt_tab')"

echo "✅ Setup complete! Run: python app.py"
