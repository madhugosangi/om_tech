from flask import Flask, request, jsonify
from models import db, User, Blog
from flask_cors import CORS


#for pdf uploads
import os
from werkzeug.utils import secure_filename

#for summary
import PyPDF2
from transformers import pipeline

#for search
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Backend is running!"


app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Create tables once
with app.app_context():
    db.create_all()

# ---------------- SIGNUP API ---------------- #

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 400

    user = User(name=name, email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Signup successful"}), 200


# ---------------- LOGIN API ---------------- #

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if not user or not user.verify_password(password):
        return jsonify({"error": "Invalid email or password"}), 400

    return jsonify({"message": "Login successful", "user": {"id": user.id, "name": user.name}}), 200

@app.route("/api/login", methods=["POST"])
def login_user():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    # Check if user exists
    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({"error": "User not found"}), 400

    # Verify password
    if not user.verify_password(password):
        return jsonify({"error": "Incorrect password"}), 400

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }), 200

# ---------------- BLOG APIS ---------------- #

@app.route("/api/blogs", methods=["POST"])
def create_blog():
    data = request.json
    title = data.get("title")
    content = data.get("content")
    user_id = data.get("user_id")

    blog = Blog(title=title, content=content, author_id=user_id)
    db.session.add(blog)
    db.session.commit()

    return jsonify({"message": "Blog created!"})

@app.route("/api/blogs", methods=["GET"])
def get_blogs():
    blogs = Blog.query.all()
    result = []
    for b in blogs:
        result.append({
            "id": b.id,
            "title": b.title,
            "content": b.content,
            "user_id": b.author_id
        })
    return jsonify(result)

@app.route("/api/blogs/<int:id>", methods=["DELETE"])
def delete_blog(id):
    blog = Blog.query.get(id)
    if not blog:
        return jsonify({"error": "Blog not found"}), 404

    db.session.delete(blog)
    db.session.commit()

    return jsonify({"message": "Blog deleted!"})

@app.route("/api/blogs/<int:id>", methods=["GET"])
def get_single_blog(id):
    blog = Blog.query.get(id)
    if not blog:
        return jsonify({"error": "Blog not found"}), 404

    return jsonify({
        "id": blog.id,
        "title": blog.title,
        "content": blog.content,
        "created_at": blog.created_at.strftime("%Y-%m-%d")
    })

@app.route("/api/blogs/<int:id>", methods=["PUT"])
def update_blog(id):
    blog = Blog.query.get(id)
    if not blog:
        return jsonify({"error": "Blog not found"}), 404

    data = request.json
    blog.title = data.get("title", blog.title)
    blog.content = data.get("content", blog.content)

    db.session.commit()

    return jsonify({"message": "Blog updated!"})



#--------pdf_uploads--------#

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

@app.route("/api/upload_pdf", methods=["POST"])
def upload_pdf():
    if "pdf" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["pdf"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    return jsonify({"message": "PDF uploaded", "filename": filename})

#----------------pdf Summary----------------#

# Load summarizer once


summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

@app.route("/api/pdf_summary", methods=["GET"])
def pdf_summary():
    try:
        # Get last uploaded file
        files = os.listdir(app.config["UPLOAD_FOLDER"])
        if not files:
            return jsonify({"error": "No PDF uploaded"}), 400

        latest_pdf = max(
            [os.path.join(app.config["UPLOAD_FOLDER"], f) for f in files],
            key=os.path.getctime
        )

        # Extract text
        text = ""
        with open(latest_pdf, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted

        # If no text extracted
        if len(text.strip()) < 50:
            return jsonify({"error": "PDF has no readable text"}), 400

        # Limit text length to avoid model crash
        text = text[:3000]

        # Summarize
        summary = summarizer(
            text,
            max_length=150,
            min_length=40,
            do_sample=False
        )

        return jsonify({"summary": summary[0]["summary_text"]})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
# -------------Load QA model---------#

qa_model = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")

@app.route("/api/pdf_qa", methods=["POST"])
def pdf_qa():
    try:
        data = request.json
        question = data.get("question")

        if not question:
            return jsonify({"error": "Question is required"}), 400

        # Get latest PDF
        files = os.listdir(app.config["UPLOAD_FOLDER"])
        if not files:
            return jsonify({"error": "No PDF uploaded"}), 400

        latest_pdf = max(
            [os.path.join(app.config["UPLOAD_FOLDER"], f) for f in files],
            key=os.path.getctime
        )

        # Extract text
        with open(latest_pdf, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""

        if len(text.strip()) < 50:
            return jsonify({"error": "PDF has no readable text"}), 400

        # QA model
        answer = qa_model(question=question, context=text[:4000])

        return jsonify({"answer": answer['answer']})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

#----------------search operation------------------#
@app.route("/api/google_search", methods=["POST"])
def google_search_bs():
    data = request.json
    query = data.get("query")

    if not query:
        return jsonify({"error": "Keyword is required"}), 400

    url = f"https://duckduckgo.com/html/?q={query}"
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    results = []

    # Extract top search results
    for item in soup.select(".result__body")[:4]:
        title_tag = item.select_one(".result__title")
        link_tag = title_tag.select_one("a") if title_tag else None

        if title_tag and link_tag:
            title = title_tag.get_text(strip=True)
            link = link_tag["href"]
            results.append({"title": title, "link": link})

    return jsonify({"results": results})




if __name__ == "__main__":
    app.run(debug=True)
