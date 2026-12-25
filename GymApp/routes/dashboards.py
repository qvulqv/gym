from flask import render_template

from GymApp import app
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route("/admin")
@roles_required(RoleEnum.ADMIN)
def admin():
    return render_template("/admin/index.html")


@app.route("/staff")
@roles_required(RoleEnum.STAFF, RoleEnum.ADMIN)
def staff():
    return render_template("/staff/index.html")


@app.route("/user")
@roles_required(RoleEnum.USER)
def user():
    return render_template("/user/index.html")


@app.route("/trainer")
@roles_required(RoleEnum.TRAINER)
def trainer():
    return render_template("/trainer/index.html")