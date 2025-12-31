from flask import Flask, render_template, request, redirect, session, url_for
from database import mongo
from config import MONGO_URI, SECRET_KEY
from datetime import datetime
from bson.objectid import ObjectId
import uuid

app = Flask(__name__)
app.config["MONGO_URI"] = MONGO_URI
app.secret_key = SECRET_KEY
mongo.init_app(app)

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        print("EMAIL:", email)
        print("PASSWORD:", password)

        user = mongo.db.users.find_one({
            "email": email,
            "password": password
        })

        if user:
            session["user"] = user["email"]
            return redirect(url_for("index"))
        else:
            return "Invalid credentials"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/index")
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    subjects = mongo.db.subjects.find()
    return render_template("index.html", subjects=subjects)

@app.route("/exams/<subject_id>")
def exams(subject_id):
    if "user" not in session:
        return redirect(url_for("login"))

    today = datetime.now()

    exams = mongo.db.exams.find({
        "subject_id": subject_id,
        "start_date": {"$lte": today},
        "end_date": {"$gte": today}
    })

    return render_template("exams.html", exams=exams)

@app.route("/start_exam/<exam_id>")
def start_exam(exam_id):
    if "user" not in session:
        return redirect(url_for("login"))

    exam = mongo.db.exams.find_one({
        "_id": ObjectId(exam_id)
    })

    if not exam:
        return "Exam not found"

    questions = list(
        mongo.db.questions.find(
            {"exam_id": exam_id}
        ).limit(exam["total_questions"])
    )

    return render_template(
        "exam_start.html",
        exam=exam,
        questions=questions
    )

@app.route("/submit_exam/<exam_id>", methods=["POST"])
def submit_exam(exam_id):
    if "user" not in session:
        return redirect(url_for("login"))

    exam = mongo.db.exams.find_one({
        "_id": ObjectId(exam_id)
    })

    if not exam:
        return "Exam not found"

    questions = list(
        mongo.db.questions.find(
            {"exam_id": exam_id}
        ).limit(exam["total_questions"])
    )

    score = 0
    for q in questions:
        selected = request.form.get(str(q["_id"]))
        if selected == q["correct_option"]:
            score += 1

    exam_uid = str(uuid.uuid4())[:8]

    mongo.db.results.insert_one({
        "exam_id": exam_id,
        "user": session["user"],
        "score": score,
        "exam_uid": exam_uid,
        "date": datetime.now()
    })

    return render_template(
        "result.html",
        score=score,
        exam_uid=exam_uid
    )

@app.route("/search", methods=["POST"])
def search():
    exam_uid = request.form.get("exam_uid")
    print("SEARCHED EXAM ID:", exam_uid)

    result = mongo.db.results.find_one({
        "exam_uid": exam_uid
    })

    print("FOUND RESULT:", result) 

    return render_template("result.html", result=result)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        mongo.db.subjects.insert_one({
            "name": request.form.get("subject")
        })

    subjects = mongo.db.subjects.find()
    return render_template("admin.html", subjects=subjects)

if __name__ == "__main__":
    app.run(debug=True)
