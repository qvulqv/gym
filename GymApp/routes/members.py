from flask import render_template, request, flash, redirect, current_app
from flask_login import current_user
from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required
from urllib.parse import quote


@app.route("/members", methods=["GET"])
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def load_members():
    members = dao.get_members()
    return render_template("members.html", members=members)

@app.route("/member-dt", methods=["GET"])
@roles_required(RoleEnum.USER)
def load_memberdt():
    member = current_user.member
    return render_template("user/member-details.html", member=member)

@app.route(
    "/user/register_package",
    methods=["GET", "POST"]
)
@roles_required(RoleEnum.USER)
def user_register_package():

    packages = dao.get_package()
    trainers = dao.get_trainers()

    if request.method == "GET":
        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    package_id = request.form.get(
        "package_id",
        type=int
    )

    trainer_id = request.form.get(
        "trainer_id",
        type=int
    )

    if not package_id:
        flash("Vui lòng chọn gói tập!", "danger")

        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    if not current_user.member:
        flash(
            "Tài khoản chưa có thông tin hội viên!",
            "danger"
        )

        return redirect("/user")

    member_package, error = dao.register_package(
        member_id=current_user.member.id,
        package_id=package_id,
        trainer_id=trainer_id,
        payment_method="ONLINE"
    )

    if error:
        flash(
            "Không thể tạo yêu cầu đăng ký!",
            "danger"
        )

        return render_template(
            "user/register_package.html",
            packages=packages,
            trainers=trainers
        )

    package = member_package.package
    payment_code = f"GYM{member_package.id}"

    bank_bin = current_app.config["QR_BANK_BIN"]
    account_no = current_app.config["QR_ACCOUNT_NO"]
    account_name = current_app.config["QR_ACCOUNT_NAME"]

    qr_url = (
        f"https://img.vietqr.io/image/"
        f"{bank_bin}-{account_no}-compact2.png"
        f"?amount={int(package.price)}"
        f"&addInfo={quote(payment_code)}"
        f"&accountName={quote(account_name)}"
    )

    return render_template(
        "user/register_package.html",
        packages=packages,
        trainers=trainers,
        qr_url=qr_url,
        payment_code=payment_code,
        package=package,
        member_package=member_package
    )

# @app.route("add/members", methods=["POST"])
# @roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
# def add_members():
#     name = request.form.get("name")
#     gender = request.form.get("gender")
#     birth_date = request.form.get("birth_date")
#     phone = request.form.get("phone")
#     email = request.form.get("email")
#     register_date = request.form.get("register_date")