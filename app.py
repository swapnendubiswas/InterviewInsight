from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

# Utility functions
from utils.graph_generator import generate_score_graph
from utils.email_service import send_email, send_email_with_pdf
from utils.pdf_generator import generate_pdf

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SECRET_KEY"] = "12345"

from models import db
db.init_app(app)


# ---------------- REGISTER ---------------- #
@app.route("/register", methods=["GET", "POST"])
def register():
    from models.user import User

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------- LOGIN ---------------- #
@app.route("/", methods=["GET", "POST"])
def login():
    from models.user import User

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            return redirect(url_for("dashboard", user_id=user.id))
        else:
            return "Invalid credentials!"

    return render_template("login.html")


# ---------------- LOGOUT ---------------- #
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- DASHBOARD ---------------- #
@app.route("/dashboard/<int:user_id>")
def dashboard(user_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    from models.interview import Interview

    interviews = Interview.query.filter_by(user_id=user_id).all()
    scores = [s.final_score for i in interviews for s in i.scores]

    total = len(interviews)
    avg_score = sum(scores) / len(scores) if scores else 0
    best_score = max(scores) if scores else 0
    last_date = interviews[-1].date if interviews else "--"

    graph = generate_score_graph(scores)

    return render_template(
        "dashboard.html",
        interviews=interviews,
        graph=graph,
        total=total,
        avg_score=round(avg_score, 2),
        best_score=best_score,
        last_date=last_date
    )


# ---------------- ADD INTERVIEW ---------------- #
@app.route("/add_interview/<int:user_id>", methods=["GET", "POST"])
def add_interview(user_id):
    from models.interview import Interview

    if request.method == "POST":
        date = request.form["date"]
        remarks = request.form["remarks"]

        interview = Interview(date=date, remarks=remarks, user_id=user_id)
        db.session.add(interview)
        db.session.commit()

        return redirect(url_for("dashboard", user_id=user_id))

    return render_template("add_interview.html", user_id=user_id)


# ---------------- EDIT INTERVIEW ---------------- #
@app.route("/edit_interview/<int:interview_id>", methods=["GET", "POST"])
def edit_interview(interview_id):
    from models.interview import Interview

    interview = Interview.query.get_or_404(interview_id)

    if request.method == "POST":
        interview.date = request.form["date"]
        interview.remarks = request.form["remarks"]

        db.session.commit()
        return redirect(url_for("dashboard", user_id=interview.user_id))

    return render_template("edit_interview.html", interview=interview)


# ---------------- DELETE INTERVIEW ---------------- #
@app.route("/delete_interview/<int:interview_id>")
def delete_interview(interview_id):
    from models.interview import Interview
    from models.score import Score

    interview = Interview.query.get(interview_id)

    for s in interview.scores:
        db.session.delete(s)

    user_id = interview.user_id

    db.session.delete(interview)
    db.session.commit()

    return redirect(url_for("dashboard", user_id=user_id))


# ---------------- ADD SCORE ---------------- #
@app.route("/add_score/<int:interview_id>", methods=["GET", "POST"])
def add_score(interview_id):
    from models.score import Score
    from models.interview import Interview

    interview = Interview.query.get(interview_id)

    if request.method == "POST":
        communication = int(request.form["communication"])
        technical = int(request.form["technical"])
        confidence = int(request.form["confidence"])

        final_score = (communication + technical + confidence) // 3

        score = Score(
            communication=communication,
            technical=technical,
            confidence=confidence,
            final_score=final_score,
            interview_id=interview_id
        )

        db.session.add(score)
        db.session.commit()

        return redirect(url_for("dashboard", user_id=interview.user_id))

    return render_template("add_score.html", interview_id=interview_id)


# ---------------- SEND PDF REPORT ---------------- #
@app.route("/send_report/<int:user_id>")
def send_report(user_id):
    from models.user import User
    from models.interview import Interview

    user = User.query.get(user_id)
    interviews = Interview.query.filter_by(user_id=user_id).all()

    scores = [s.final_score for i in interviews for s in i.scores]
    graph_img = generate_score_graph(scores)

    pdf_file = generate_pdf(user.name, interviews, graph_img)

    send_email_with_pdf(user.email, pdf_file)

    return f"PDF Report successfully sent to {user.email}!"
# ---------------- DOWNLOAD PDF REPORT ---------------- #
@app.route("/download_report/<int:user_id>")
def download_report(user_id):
    from models.user import User
    from models.interview import Interview

    user = User.query.get(user_id)
    interviews = Interview.query.filter_by(user_id=user_id).all()

    # Generate graph scores
    scores = [s.final_score for i in interviews for s in i.scores]
    graph_img = generate_score_graph(scores)

    # Generate PDF file
    pdf_file = generate_pdf(user.name, interviews, graph_img)

    # Send PDF as download
    return (
        pdf_file.getvalue(),
        200,
        {
            "Content-Type": "application/pdf",
            "Content-Disposition": f"attachment; filename={user.name}_Report.pdf"
        }
    )


# ---------------- MAIN ---------------- #
if __name__ == "__main__":
    from models.user import User
    from models.interview import Interview
    from models.score import Score

    with app.app_context():
        db.create_all()

    app.run(debug=True)
