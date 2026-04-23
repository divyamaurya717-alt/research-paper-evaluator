"""
===================================================
  Research Paper Quality Evaluation System
  Backend: Flask API
  Author: Class 12 AI Project
===================================================
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import time
import analyzer
import database

# ── Initialize Flask app ──────────────────────────
app = Flask(__name__, static_folder="../frontend/build", static_url_path="/")
CORS(app)  # Allow React frontend to call this API

@app.route("/", defaults={'path': ''})
@app.route("/<path:path>")
def serve(path):
    if path != "" and os.path.exists(app.static_folder + "/" + path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

# Initialize SQLite Database
database.init_db()

# Folder where uploaded PDFs are temporarily stored
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ── Health Check Route ────────────────────────────
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Research Evaluator API is running ✅"})


# ── Main Upload & Analyze Route ───────────────────
@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Accepts a PDF file upload, runs all NLP analyses,
    and returns a structured JSON result.
    """

    # Step 1: Check if a file was included in the request
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    # Step 2: Validate it's a PDF
    if file.filename == "" or not file.filename.endswith(".pdf"):
        return jsonify({"error": "Please upload a valid PDF file"}), 400

    # Step 3: Save the file temporarily on the server
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    try:
        # Step 4: Run the full analysis pipeline
        result = analyzer.analyze_paper(filepath)
        
        # Step 5: Save to Database
        database.save_analysis(
            title=result.get("title", "Untitled"),
            filename=file.filename,
            score=result.get("final_score", {}).get("total_score", 0),
            classification=result.get("final_score", {}).get("classification", "N/A"),
            result_dict=result
        )
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        # Step 6: Delete the PDF after processing (saves disk space)
        if os.path.exists(filepath):
            os.remove(filepath)


# ── History Routes ────────────────────────────────
@app.route('/history', methods=['GET'])
def get_history():
    try:
        history = database.get_history(limit=20)
        return jsonify(history)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/history/<int:item_id>', methods=['DELETE'])
def delete_history(item_id):
    try:
        database.delete_history_item(item_id)
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Run the server ────────────────────────────────
if __name__ == "__main__":
    print("Starting Research Evaluator Backend on http://localhost:5000")
    app.run(port=5000)
