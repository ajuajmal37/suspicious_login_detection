import datetime
import pickle
import random

import pandas as pd
from flask import Flask, render_template, request, url_for
from werkzeug.utils import redirect

app = Flask(__name__)
user_cred = {
    "user_1": {
        'password': "user_1"
    }
}
session = {}

def is_suspicious_login(current_time, is_login_succeeded):
    hours = current_time.hour
    minutes = current_time.minute
    seconds = current_time.second
    df = pd.DataFrame({
        'Login_Success': [is_login_succeeded],
        'hour': [hours],
        'minute': [minutes],
        'second': [seconds]
    })
    return ml_object.predict(df)[0] == 1

def load_ml_object(object_file):
    try:
        with open(object_file, 'rb') as file:
            ml_object = pickle.load(file)
        print("Successfully loaded object")
    except Exception as e:
        print(f"An error occurred: {e}")
    else:
        return ml_object


@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", user=session['user'], login_time=session['login_time'])


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/suspicious_login_detected")
def suspicious():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("warning page.html", user=session['user'], login_time=session['login_time'])


@app.route("/login", methods=["POST"])
def is_login():
    username = request.form["username"]
    password = request.form["password"]
    is_login_succeeded = user_cred[username]["password"] == password
    curr_datetime = datetime.datetime.now()

    if is_login_succeeded:
        session["user"] = username
        session['login_time'] = curr_datetime
        if is_suspicious_login(curr_datetime, is_login_succeeded):
            return redirect("/suspicious_login_detected")
        else:
            return redirect("/")
    else:
        return "Login Failed!"


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    ml_object = load_ml_object('master.data')
    app.run(debug=True)
