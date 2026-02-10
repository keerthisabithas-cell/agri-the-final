from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    return sqlite3.connect("database.db")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form["role"]
        return redirect(f"/{role}")
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/farmer", methods=["GET", "POST"])
def farmer():
    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        crop = request.form["crop"]
        qty = request.form["quantity"]
        price = request.form["price"]
        cur.execute("INSERT INTO crops (crop, quantity, price) VALUES (?, ?, ?)",
                    (crop, qty, price))
        db.commit()

    crops = cur.execute("SELECT * FROM crops").fetchall()
    return render_template("farmer.html", crops=crops)

@app.route("/buyer")
def buyer():
    db = get_db()
    cur = db.cursor()
    crops = cur.execute("SELECT * FROM crops").fetchall()
    return render_template("buyer.html", crops=crops)

@app.route("/admin")
def admin():
    db = get_db()
    cur = db.cursor()
    crops = cur.execute("SELECT * FROM crops").fetchall()
    return render_template("admin.html", crops=crops)

if __name__ == "__main__":
    app.run(debug=True)