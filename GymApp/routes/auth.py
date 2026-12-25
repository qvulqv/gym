from flask import render_template, request, redirect, jsonify, flash, url_for
from flask_login import current_user, login_user, logout_user

from GymApp import app, login, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required, send_registration_email


@app.route("/login", methods=['get', 'post'])
def login_my_user():

    if current_user.is_authenticated:
        return redirect("/")

    err_msg = None
    if request.method.__eq__("POST"):
        username = request.form.get("username")
        password = request.form.get("password")

        user = dao.auth_user(username, password)

        if user is None:
            err_msg = "Tài khoản hoặc mật khẩu không đúng"
        elif not user.active:
            err_msg = "Tài khoản đã bị khóa"
        else:
            login_user(user)

            if user.role == RoleEnum.ADMIN:
                return redirect("/admin")
            elif user.role == RoleEnum.STAFF:
                return redirect("/staff")
            elif user.role == RoleEnum.USER:
                return redirect("/user")
            elif user.role == RoleEnum.TRAINER:
                return redirect("/trainer")

    return render_template("login.html", err_msg=err_msg)


from datetime import datetime
from flask import request, jsonify

@app.route("/add/user", methods=["POST"])
def add_users():
    name = request.form.get("name")
    username = request.form.get("username")
    password = request.form.get("password")

    gender = request.form.get("gender")
    birth_date_text = request.form.get("birth_date")
    phone = request.form.get("phone")
    email = request.form.get("email")

    if not name or not username or not password or not phone:
        return jsonify({
            "message": "Vui lòng nhập họ tên, username, password và số điện thoại!"
        })

    birth_date = None

    if birth_date_text:
        try:
            birth_date = datetime.strptime(
                birth_date_text,
                "%Y-%m-%d"
            ).date()
        except ValueError:
            return jsonify({
                "message": "Ngày sinh phải có định dạng YYYY-MM-DD!"
            })

    user, error = dao.add_user_with_member(
        name=name,
        username=username,
        password=password,
        gender=gender,
        birth_date=birth_date,
        phone=phone,
        email=email
    )

    if error == "USERNAME_EXISTS":
        flash("Username đã tồn tại!", "danger")
        return redirect("/register")

    if error == "PHONE_EXISTS":
        flash("Số điện thoại đã tồn tại!", "danger")
        return redirect("/register")

    send_registration_email(
        email=email,
        name=name,
        username=username
    )

    flash(
        "Đăng ký thành công! Vui lòng đăng nhập.",
        "success"
    )

    return redirect("/login")

@app.route("/add/staff", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def add_staff():
    name = request.form.get("name")
    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role")

    if not name or not username or not password or role != "STAFF" or not role:
        return jsonify({
            "message": "Vui lòng nhập đầy đủ thông tin!"
        })

    user = dao.add_user(name, username, password, role)

    return jsonify({
        "message": "Tạo tài khoảnh thành công!",
        "user_id": user.id
    })


@app.route("/add/trainer", methods=["GET", "POST"])
@roles_required(RoleEnum.ADMIN)
def add_trainer():
    if request.method == "GET":
        return render_template("admin/add-trainer.html")

    name = request.form.get("name")
    username = request.form.get("username")
    password = request.form.get("password")
    phone = request.form.get("phone")
    email = request.form.get("email")
    specialization = request.form.get("specialization")

    max_members_per_day = request.form.get(
        "max_members_per_day",
        type=int
    )

    if not name or not username or not password:
        return render_template(
            "admin/add-trainer.html",
            err_msg="Vui lòng nhập đầy đủ họ tên, tài khoản và mật khẩu!"
        )

    if max_members_per_day is None or max_members_per_day < 1:
        return render_template(
            "admin/add-trainer.html",
            err_msg="Số hội viên tối đa phải lớn hơn 0!"
        )

    result = dao.add_trainer(
        name=name,
        username=username,
        password=password,
        phone=phone,
        email=email,
        specialization=specialization,
        max_members_per_day=max_members_per_day
    )

    if result is None:
        return render_template(
            "admin/add_trainer.html",
            err_msg="Tên tài khoản đã tồn tại!"
        )

    flash(
        "Tạo tài khoản huấn luyện viên thành công",
        "success"
    )
    return redirect("/admin/add/trainer")

@app.route("/logout")
def logout_my_user():
    logout_user()
    return redirect("/")


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)