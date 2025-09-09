from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from sentence_transformers import SentenceTransformer, util
from utils import extract_text
import os

app = Flask(__name__ , static_folder="static", template_folder="templates")
CORS(app)

# Load model once
model_path = "model/model/fine_tune_resume_matcher"
model = SentenceTransformer(model_path)


UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def home():
    return render_template("index.html")

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "API is working"})

@app.route('/match', methods=['POST'])
def match_resume():
    if 'resume' not in request.files or 'job_description' not in request.files:
        return jsonify({"error": "Please upload both PDFs."}), 400

    resume_file = request.files['resume']
    jd_file = request.files['job_description']

    # Save temporarily
    resume_path = os.path.join(UPLOAD_FOLDER, resume_file.filename)
    jd_path = os.path.join(UPLOAD_FOLDER, jd_file.filename)
    resume_file.save(resume_path)
    jd_file.save(jd_path)

    # Extract text
    resume_text = extract_text(resume_path)
    jd_text = extract_text(jd_path)

    # Compute similarity
    resume_vec = model.encode(resume_text, convert_to_tensor=True)
    jd_vec = model.encode(jd_text, convert_to_tensor=True)
    similarity = util.cos_sim(resume_vec, jd_vec).item() * 100

    # Remove temp files
    os.remove(resume_path)
    os.remove(jd_path)

    return jsonify({"match_percentage": round(similarity, 2)})


if __name__ == "__main__":
    app.run(debug=True)
