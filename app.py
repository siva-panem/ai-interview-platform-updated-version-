from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import *
import time


app = Flask(__name__)

app.config["SECRET_KEY"] = "12345"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///interview.db"

db = SQLAlchemy(app)


SUPER_ADMIN_EMAIL = "panemsiva100@gmail.com"
SUPER_ADMIN_PASSWORD = "Nani@123"


login_manager = LoginManager()
login_manager.init_app(app)


# ===================================
# QUESTIONS
# ===================================

QUESTIONS = {

    "python":{
        "round1":[
            {"question":"What is Python?","options":["Database","Programming Language","Browser","Compiler"]},
            {"question":"Comment symbol?","options":["#","//","$","&"]},
            {"question":"Text datatype?","options":["str","int","bool","float"]},
            {"question":"Function keyword?","options":["def","fun","make","func"]},
            {"question":"List uses?","options":["[]","()","{}","<>"]},
            {"question":"Tuple uses?","options":["()","[]","{}","<>"]},
            {"question":"Dictionary stores?","options":["Key Value","Numbers","Functions","Nothing"]},
            {"question":"Loop keyword?","options":["for","go","run","loop"]},
            {"question":"Boolean values?","options":["True False","Yes No","1 2","High Low"]},
            {"question":"Python extension?","options":[".py",".html",".java",".cpp"]}
        ],

        "round2":[
            "2+8=?","10*5=?","100/4=?","sqrt81=?","20% of200=?",
            "7*8=?","55+45=?","120-50=?","11*11=?","1 day=?"
        ],

        "round3":[
            "Reverse a string",
            "Largest in list",
            "Build calculator"
        ]
    }

}


# ===================================
# DATABASE
# ===================================

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    password = db.Column(db.String(100))


class History(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100))

    email = db.Column(db.String(100))

    role = db.Column(db.String(100))

    time_taken = db.Column(db.String(100))

    answers = db.Column(db.Text)


@login_manager.user_loader
def load_user(user_id):

    return db.session.get(
        User,
        int(user_id)
    )


# ===================================
# ROUTES
# ===================================

@app.route("/")
def home():

    return render_template(
        "role_selection.html"
    )


@app.route("/register", methods=["GET","POST"])
def register():

    if request.method=="POST":

        user = User(

            full_name=request.form["full_name"],

            email=request.form["email"],

            password=request.form["password"]

        )

        db.session.add(user)
        db.session.commit()

        return redirect("/student-login")

    return render_template("register.html")


@app.route("/student-login", methods=["GET","POST"])
def student_login():

    if request.method=="POST":

        user = User.query.filter_by(

            email=request.form["email"],

            password=request.form["password"]

        ).first()

        if user:

            login_user(user)

            return redirect("/student-home")

    return render_template("login.html")


@app.route("/admin-login", methods=["GET","POST"])
def admin_login():

    if request.method=="POST":

        if (

            request.form["email"]==SUPER_ADMIN_EMAIL

            and

            request.form["password"]==SUPER_ADMIN_PASSWORD

        ):

            return redirect("/admin")

    return render_template("admin_login.html")


@app.route("/student-home")
@login_required
def student_home():

    return render_template("index.html")


# ===================================
# ROUND 1
# ===================================

@app.route("/interview/<role>/round1", methods=["GET","POST"])
@login_required
def round1(role):

    questions = QUESTIONS[role]["round1"]

    current = int(
        request.args.get("q",0)
    )


    if current == 0:

        session["start_time"] = time.time()

        session["all_answers"] = ""


    if request.method=="POST":

        answer = request.form.get("answer")

        session["all_answers"] += (

            f"{questions[current]['question']} → {answer}\n"

        )


        current += 1


        if current < len(questions):

            return redirect(

                f"/interview/{role}/round1?q={current}"

            )


        return redirect(

            f"/interview/{role}/round2"

        )


    return render_template(

        "round1.html",

        question=questions[current],

        current=current,

        total=len(questions)

    )


# ===================================
# ROUND 2
# ===================================

@app.route("/interview/<role>/round2", methods=["GET","POST"])
@login_required
def round2(role):

    questions = QUESTIONS[role]["round2"]

    current = int(
        request.args.get("q",0)
    )


    if request.method=="POST":

        answer = request.form.get("answer")

        session["all_answers"] += (

            f"{questions[current]} → {answer}\n"

        )


        current += 1


        if current < len(questions):

            return redirect(

                f"/interview/{role}/round2?q={current}"

            )


        return redirect(

            f"/interview/{role}/round3"

        )


    return render_template(

        "round2.html",

        question=questions[current],

        current=current,

        total=len(questions)

    )


# ===================================
# ROUND 3
# ===================================

@app.route("/interview/<role>/round3", methods=["GET","POST"])
@login_required
def round3(role):

    questions = QUESTIONS[role]["round3"]

    current = int(
        request.args.get("q",0)
    )


    if request.method=="POST":

        answer = request.form.get("answer")

        session["all_answers"] += (

            f"{questions[current]} → {answer}\n"

        )


        current += 1


        if current < len(questions):

            return redirect(

                f"/interview/{role}/round3?q={current}"

            )


        total_seconds = int(

            time.time()

            -

            session["start_time"]

        )


        history = History(

            full_name=current_user.full_name,

            email=current_user.email,

            role=role,

            time_taken=str(total_seconds)+" sec",

            answers=session["all_answers"]

        )


        db.session.add(history)
        db.session.commit()


        session.clear()


        return render_template("result.html")


    return render_template(

        "round3.html",

        question=questions[current],

        current=current,

        total=len(questions)

    )


@app.route("/admin")
def admin():

    students = History.query.all()

    return render_template(

        "admin.html",

        data=students

    )


@app.route("/view-answers/<int:id>")
def view_answers(id):

    student = db.session.get(
        History,
        id
    )

    return render_template(

        "answers.html",

        student=student

    )


if __name__=="__main__":

    with app.app_context():

        db.create_all()

    app.run(debug=False)