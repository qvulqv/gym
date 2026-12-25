from flask import render_template, request, flash, redirect, url_for

from GymApp.models import RoleEnum
from GymApp import app, dao
from GymApp.utils import roles_required



@app.route("/trainers")
def load_trainers():
    return render_template("trainers.html")


@app.route("/schedule")
def load_schedule():
    return render_template("schedule.html")


@app.route("/reports")
def load_reports():
    return render_template("reports.html")


@app.route("/payment")
def load_payment():
    return render_template("payment.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/admin/staff_management")
@roles_required(RoleEnum.ADMIN)
def staff_management():
    return render_template("admin/staff_management.html")

@app.route("/admin/add/staff")
@roles_required(RoleEnum.ADMIN)
def add_staff_template():
    return render_template("admin/add_staff.html")

@app.route("/admin/add/trainer")
@roles_required(RoleEnum.ADMIN)
def add_trainer_template():
    return render_template("admin/add_trainer.html")

@app.route("/admin/exercises")
@roles_required(RoleEnum.ADMIN)
def load_exercises():
    exercises = dao.get_exercises()
    return render_template(
        "/admin/exercises.html",
        exercises=exercises
    )


@app.route("/admin/exercises/add", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def add_exercise():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("Tên bài tập không được để trống!", "danger")
        return redirect(url_for("load_exercises"))

    dao.add_exercise(name, description)
    flash("Thêm bài tập thành công!", "success")
    return redirect(url_for("load_exercises"))


@app.route("/admin/exercises/<int:exercise_id>/edit", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def edit_exercise(exercise_id):
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("Tên bài tập không được để trống!", "danger")
        return redirect(url_for("load_exercises"))

    exercise = dao.change_exercise_by_id_exercise(
        exercise_id,
        name,
        description
    )

    if exercise is None:
        flash("Không tìm thấy bài tập!", "danger")
    else:
        flash("Cập nhật bài tập thành công!", "success")

    return redirect(url_for("load_exercises"))


@app.route("/admin/exercises/<int:exercise_id>/delete", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def delete_exercise(exercise_id):
    exercise = dao.get_exercises()
    if not any(item.id == exercise_id for item in exercise):
        flash("Không tìm thấy bài tập!", "danger")
        return redirect(url_for("load_exercises"))

    dao.delete_exercise(exercise_id)
    flash("Xóa bài tập thành công!", "success")
    return redirect(url_for("load_exercises"))

@app.route("/admin/packages")
@roles_required(RoleEnum.ADMIN)
def load_packages():
    packages = dao.get_package()
    return render_template("/admin/packages.html", packages=packages)


@app.route("/admin/packages/<int:package_id>/price", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def change_package_price(package_id):
    price = request.form.get("price")

    try:
        new_price = float(price)

        if new_price < 0:
            raise ValueError

    except (TypeError, ValueError):
        flash("Giá gói tập phải là số và không được âm!", "danger")
        return redirect(url_for("load_packages"))

    package = dao.change_price_package_by_id_package(package_id, new_price)

    if package is None:
        flash("Không tìm thấy gói tập!", "danger")
        return redirect(url_for("load_packages"))

    flash("Cập nhật giá thành công!", "success")
    return redirect(url_for("load_packages"))

@app.route("/admin/settings")
@roles_required(RoleEnum.ADMIN)
def load_settings():
    setting = dao.get_setting("Max day per week")
    max_days = setting.setting_value if setting else 7
    return render_template(
        "/admin/settings.html",
        max_days=max_days
    )


@app.route("/admin/settings/max-days", methods=["POST"])
@roles_required(RoleEnum.ADMIN)
def change_max_days():
    value = request.form.get("max_days", "").strip()

    try:
        max_days = int(value)
        if max_days < 1 or max_days > 7:
            raise ValueError
    except (TypeError, ValueError):
        flash("Số ngày tập tối đa phải từ 1 đến 7!", "danger")
        return redirect(url_for("load_settings"))

    setting_key = "Max day per week"
    setting = dao.get_setting(setting_key)

    if setting is None:
        dao.add_setting(
            setting_key,
            str(max_days),
            "Số ngày tập tối đa trong một tuần"
        )
    else:
        dao.change_max_days_per_week(max_days)

    flash("Cập nhật quy định số ngày tập thành công!", "success")
    return redirect(url_for("load_settings"))
