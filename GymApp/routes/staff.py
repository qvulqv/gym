from flask import (
    render_template,
    request,
    redirect,
    flash
)

from flask_login import current_user

from GymApp import app, dao
from GymApp.models import RoleEnum
from GymApp.utils import roles_required


@app.route(
    "/staff/register_package",
    methods=["GET", "POST"]
)
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def staff_register_package():

    if request.method == "GET":
        members = dao.get_members()
        packages = dao.get_package()

        return render_template(
            "staff/register_package.html",
            members=members,
            packages=packages
        )

    member_id = request.form.get(
        "member_id",
        type=int
    )

    package_id = request.form.get(
        "package_id",
        type=int
    )

    if not member_id or not package_id:
        flash(
            "Vui lòng chọn hội viên và gói tập!",
            "danger"
        )

        return redirect("/staff/register_package")

    member_package, error = dao.register_offline_package(
        member_id=member_id,
        package_id=package_id
    )

    if error:
        flash(
            "Đăng ký gói tập thất bại!",
            "danger"
        )
    else:
        flash(
            "Đăng ký gói tập offline thành công!",
            "success"
        )

    return redirect("/staff")


@app.route("/staff/package_requests")
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def staff_package_requests():

    requests = dao.get_pending_package_requests()

    return render_template(
        "staff/package_requests.html",
        requests=requests
    )


@app.route(
    "/staff/package_requests/<int:member_package_id>/confirm",
    methods=["POST"]
)
@roles_required(RoleEnum.ADMIN, RoleEnum.STAFF)
def confirm_package_request(member_package_id):

    member_package, error = dao.confirm_package_request(
        member_package_id=member_package_id,
        confirmed_by_id=current_user.id
    )

    if error:
        flash(
            "Không thể xác nhận yêu cầu!",
            "danger"
        )
    else:
        flash(
            "Đã xác nhận đăng ký gói tập!",
            "success"
        )

    return redirect("/staff/package_requests")