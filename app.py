import os
from datetime import datetime, date, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "student_life360.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
os.makedirs(app.instance_path, exist_ok=True)
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    tasks = db.relationship("Task", backref="user", cascade="all, delete-orphan")
    subjects = db.relationship("Subject", backref="user", cascade="all, delete-orphan")
    habits = db.relationship("Habit", backref="user", cascade="all, delete-orphan")
    expenses = db.relationship("Expense", backref="user", cascade="all, delete-orphan")
    events = db.relationship("Event", backref="user", cascade="all, delete-orphan")
    health_logs = db.relationship("HealthLog", backref="user", cascade="all, delete-orphan")

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(40), default="Personal")
    priority = db.Column(db.String(20), default="Medium")
    due_date = db.Column(db.Date, nullable=True)
    done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    target_hours = db.Column(db.Float, default=5)
    completed_hours = db.Column(db.Float, default=0)

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.Date, default=date.today)

class HabitLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey("habit.id"), nullable=False)
    log_date = db.Column(db.Date, nullable=False, default=date.today)
    completed = db.Column(db.Boolean, default=True)
    habit = db.relationship("Habit", backref=db.backref("logs", cascade="all, delete-orphan"))

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(40), default="Other")
    amount = db.Column(db.Float, nullable=False)
    spent_on = db.Column(db.Date, default=date.today)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    start = db.Column(db.DateTime, nullable=False)
    end = db.Column(db.DateTime, nullable=True)
    category = db.Column(db.String(40), default="Study")

class HealthLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    log_date = db.Column(db.Date, default=date.today, nullable=False)
    water_glasses = db.Column(db.Integer, default=0)
    sleep_hours = db.Column(db.Float, default=0)
    exercise_minutes = db.Column(db.Integer, default=0)

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def current_user():
    return db.session.get(User, session.get("user_id"))

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("user_id") else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=name, email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            flash("Welcome to Student Life360. Your account is ready!", "success")
            return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, request.form.get("password", "")):
            session.clear()
            session["user_id"] = user.id
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    u = current_user()
    today = date.today()
    tasks = Task.query.filter_by(user_id=u.id).order_by(Task.done, Task.due_date).limit(8).all()
    all_today = Task.query.filter_by(user_id=u.id, due_date=today).all()
    total = len(all_today)
    completed = sum(1 for t in all_today if t.done)
    progress = round(completed / total * 100) if total else 0
    upcoming = Task.query.filter(Task.user_id == u.id, Task.done == False, Task.due_date >= today).order_by(Task.due_date).limit(4).all()
    subjects = Subject.query.filter_by(user_id=u.id).all()
    health = HealthLog.query.filter_by(user_id=u.id, log_date=today).first()
    if not health:
        health = HealthLog(user_id=u.id, log_date=today)
        db.session.add(health); db.session.commit()
    return render_template("dashboard.html", user=u, tasks=tasks, progress=progress, upcoming=upcoming,
                           subjects=subjects, health=health, today=today, section="dashboard")

@app.route("/<section>")
@login_required
def section_page(section):
    allowed = {"study", "tasks", "health", "habits", "finance", "calendar", "analytics", "profile"}
    if section not in allowed:
        abort(404)
    u = current_user()
    context = {"user": u, "section": section, "today": date.today()}
    if section == "study": context["subjects"] = Subject.query.filter_by(user_id=u.id).all()
    if section == "tasks": context["tasks"] = Task.query.filter_by(user_id=u.id).order_by(Task.due_date).all()
    if section == "health":
        context["health"] = HealthLog.query.filter_by(user_id=u.id).order_by(HealthLog.log_date.desc()).limit(14).all()
    if section == "habits":
        context["habits"] = Habit.query.filter_by(user_id=u.id).all()
        context["today_logs"] = {x.habit_id for x in HabitLog.query.filter_by(log_date=date.today(), completed=True).join(Habit).filter(Habit.user_id==u.id).all()}
    if section == "finance":
        context["expenses"] = Expense.query.filter_by(user_id=u.id).order_by(Expense.spent_on.desc()).limit(30).all()
        context["month_total"] = db.session.query(func.sum(Expense.amount)).filter(Expense.user_id==u.id, func.strftime("%Y-%m", Expense.spent_on)==date.today().strftime("%Y-%m")).scalar() or 0
    if section == "calendar": context["events"] = Event.query.filter_by(user_id=u.id).all()
    if section == "analytics":
        context["subjects"] = Subject.query.filter_by(user_id=u.id).all()
        context["health"] = HealthLog.query.filter_by(user_id=u.id).order_by(HealthLog.log_date.desc()).limit(7).all()
        context["expenses"] = Expense.query.filter_by(user_id=u.id).all()
    return render_template("section.html", **context)

@app.route("/api/<kind>", methods=["POST"])
@login_required
def create_item(kind):
    u = current_user()
    data = request.get_json(silent=True) or request.form
    try:
        if kind == "task":
            title = str(data.get("title", "")).strip()
            if not title: return jsonify(error="Task title is required"), 400
            due = date.fromisoformat(data["due_date"]) if data.get("due_date") else None
            item = Task(user_id=u.id, title=title, category=data.get("category","Personal"),
                        priority=data.get("priority","Medium"), due_date=due)
        elif kind == "subject":
            name = str(data.get("name","")).strip()
            if not name: return jsonify(error="Subject name is required"), 400
            item = Subject(user_id=u.id, name=name, target_hours=max(0,float(data.get("target_hours",5))))
        elif kind == "habit":
            name = str(data.get("name","")).strip()
            if not name: return jsonify(error="Habit name is required"), 400
            item = Habit(user_id=u.id, name=name)
        elif kind == "expense":
            title = str(data.get("title","")).strip()
            amount = float(data.get("amount",0))
            if not title or amount <= 0: return jsonify(error="Enter a description and an amount greater than zero"), 400
            item = Expense(user_id=u.id, title=title, category=data.get("category","Other"), amount=amount,
                           spent_on=date.fromisoformat(data.get("spent_on",date.today().isoformat())))
        elif kind == "event":
            title = str(data.get("title","")).strip()
            if not title or not data.get("start"): return jsonify(error="Event title and start time are required"), 400
            start = datetime.fromisoformat(data["start"].replace("Z","+00:00")).replace(tzinfo=None)
            end = datetime.fromisoformat(data["end"].replace("Z","+00:00")).replace(tzinfo=None) if data.get("end") else None
            item = Event(user_id=u.id, title=title, start=start, end=end, category=data.get("category","Study"))
        elif kind == "health":
            item = HealthLog.query.filter_by(user_id=u.id, log_date=date.today()).first()
            if not item: item = HealthLog(user_id=u.id, log_date=date.today())
            item.water_glasses = max(0,int(data.get("water_glasses",0)))
            item.sleep_hours = max(0,float(data.get("sleep_hours",0)))
            item.exercise_minutes = max(0,int(data.get("exercise_minutes",0)))
        else: return jsonify(error="Unknown item type"), 404
        db.session.add(item); db.session.commit()
        return jsonify(ok=True, id=item.id)
    except (ValueError, TypeError):
        db.session.rollback()
        return jsonify(error="Please check the values you entered."), 400

@app.route("/api/<kind>/<int:item_id>", methods=["PATCH", "DELETE"])
@login_required
def update_item(kind, item_id):
    u = current_user()
    model = {"task":Task, "subject":Subject, "habit":Habit, "expense":Expense, "event":Event}.get(kind)
    if not model: return jsonify(error="Unknown item type"), 404
    item = model.query.filter_by(id=item_id, user_id=u.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(item); db.session.commit()
        return jsonify(ok=True)
    data = request.get_json(silent=True) or {}
    try:
        if kind == "task":
            if "title" in data: item.title = str(data["title"]).strip()
            if "priority" in data: item.priority = data["priority"]
            if "done" in data: item.done = bool(data["done"])
            if "due_date" in data: item.due_date = date.fromisoformat(data["due_date"]) if data["due_date"] else None
        elif kind == "subject":
            if "name" in data: item.name = str(data["name"]).strip()
            if "target_hours" in data: item.target_hours = max(0,float(data["target_hours"]))
            if "completed_hours" in data: item.completed_hours = max(0,float(data["completed_hours"]))
        elif kind == "habit":
            if "name" in data: item.name = str(data["name"]).strip()
        elif kind == "expense":
            if "title" in data: item.title = str(data["title"]).strip()
            if "amount" in data: item.amount = max(0,float(data["amount"]))
            if "category" in data: item.category = data["category"]
        elif kind == "event":
            if "title" in data: item.title = str(data["title"]).strip()
        db.session.commit()
        return jsonify(ok=True)
    except (ValueError, TypeError):
        db.session.rollback()
        return jsonify(error="Invalid value"), 400

@app.route("/api/habit/<int:habit_id>/check", methods=["POST"])
@login_required
def check_habit(habit_id):
    habit = Habit.query.filter_by(id=habit_id, user_id=session["user_id"]).first_or_404()
    log = HabitLog.query.filter_by(habit_id=habit.id, log_date=date.today()).first()
    if log: db.session.delete(log)
    else: db.session.add(HabitLog(habit_id=habit.id, log_date=date.today(), completed=True))
    db.session.commit()
    return jsonify(done=log is None)

@app.route("/api/events")
@login_required
def event_feed():
    start = request.args.get("start")
    end = request.args.get("end")
    query = Event.query.filter_by(user_id=session["user_id"])
    if start: query = query.filter(Event.start >= datetime.fromisoformat(start[:19]))
    if end: query = query.filter(Event.start <= datetime.fromisoformat(end[:19]))
    return jsonify([{"id":e.id,"title":e.title,"start":e.start.isoformat(),"end":e.end.isoformat() if e.end else None,
                     "extendedProps":{"category":e.category}} for e in query.all()])

@app.route("/api/summary")
@login_required
def summary():
    u = current_user()
    subjects = Subject.query.filter_by(user_id=u.id).all()
    health = HealthLog.query.filter_by(user_id=u.id).order_by(HealthLog.log_date.desc()).limit(7).all()
    return jsonify({"subjects":[{"name":s.name,"hours":s.completed_hours,"target":s.target_hours} for s in subjects],
                    "health":[{"date":h.log_date.strftime("%a"),"sleep":h.sleep_hours,"water":h.water_glasses,
                               "exercise":h.exercise_minutes} for h in reversed(health)]})

@app.route("/profile/update", methods=["POST"])
@login_required
def profile_update():
    u = current_user()
    name = request.form.get("name","").strip()
    if name: u.name = name
    db.session.commit()
    flash("Profile updated.", "success")
    return redirect(url_for("section_page", section="profile"))

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Database tables created.")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
