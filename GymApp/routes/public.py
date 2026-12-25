from flask import render_template

from GymApp import app, dao


@app.route("/")
def index():
    packages=dao.get_package()
    return render_template("index.html", packages=packages)