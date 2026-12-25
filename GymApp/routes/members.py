from flask import render_template, request, flash, redirect, url_for
from flask_login import current_user
from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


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

@app.route("/register_package", methods=["GET", "POST"])
@roles_required(RoleEnum.USER)
def register_package():
    if request.method == "GET":
        packages = dao.get_package()

        return render_template(
            "staff/register_package.html",
            packages=packages
        )

    package_id = request.form.get(
        "package_id",
        type=int
    )

    if not package_id:
        flash("Vui lòng chọn gói tập!", "danger")
        return redirect("/register_package")

    member_package, error = dao.register_package(
        member_id=current_user.member.id,
        package_id=package_id,
        payment_method="ONLINE"
    )

    if error:
        flash("Không thể tạo yêu cầu đăng ký!", "danger")
        return redirect("/register_package")

    flash(
        "Đã gửi yêu cầu đăng ký. Vui lòng chờ nhân viên xác nhận thanh toán.",
        "info"
    )

    return redirect("/user")

# @app.route("add/members", methods=["POST"])
# @roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
# def add_members():
#     name = request.form.get("name")
#     gender = request.form.get("gender")
#     birth_date = request.form.get("birth_date")
#     phone = request.form.get("phone")
#     email = request.form.get("email")
#     register_date = request.form.get("register_date")