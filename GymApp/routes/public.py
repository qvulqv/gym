from flask import render_template

from GymApp import app, dao


@app.route("/")
def index():
    package=dao.get_package()
    return render_template("index.html", package=package)