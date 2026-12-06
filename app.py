from flask import Flask, request, render_template
from parser import extract_text, parse_branches, parse_grades, count_fails
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("upload.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files["pdf_file"]
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    text = extract_text(filepath)
    branches = parse_branches(text)

    results = {}
    for branch, students in branches.items():
        buckets = {}
        for s in students:
            grades = parse_grades(s["raw"])
            fails = count_fails(grades)
            buckets.setdefault(fails, []).append(s["reg_no"])

        # sort buckets by fail count
        sorted_buckets = dict(sorted(buckets.items()))
        results[branch] = {"total": len(students), "data": sorted_buckets}

    return render_template("results.html", results=results)

if __name__ == "__main__":
    app.run(debug=True)