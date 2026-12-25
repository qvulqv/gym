from functools import wraps
from flask import abort
from flask_login import current_user

def roles_required(*roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)

            if current_user.role not in roles:
                abort(403)

            return func(*args, **kwargs)

        return wrapper
    return decorator
import smtplib

from email.message import EmailMessage
from flask import current_app


def send_registration_email(email, name, username):
    if not email:
        return False

    message = EmailMessage()
    message["Subject"] = "Đăng ký tài khoản Gym thành công"
    message["From"] = current_app.config["MAIL_USERNAME"]
    message["To"] = email

    message.set_content(
        f"""
Xin chào {name},

Bạn đã đăng ký tài khoản Gym thành công.

Tên tài khoản: {username}
Tình trạng hội viên: CHƯA LÀ HỘI VIÊN

Bạn cần đăng ký và thanh toán gói tập để trở thành hội viên chính thức.

Trân trọng,
Gym Management
"""
    )

    try:
        with smtplib.SMTP(
            current_app.config["MAIL_SERVER"],
            current_app.config["MAIL_PORT"]
        ) as server:
            server.starttls()
            server.login(
                current_app.config["MAIL_USERNAME"],
                current_app.config["MAIL_PASSWORD"]
            )
            server.send_message(message)

        return True

    except Exception as ex:
        print("Lỗi gửi email:", ex)
        return False

def send_package_confirmation_email(
    email,
    name,
    package_name,
    start_date,
    end_date
):
    if not email:
        return False

    message = EmailMessage()
    message["Subject"] = "Đăng ký gói tập thành công"
    message["From"] = current_app.config["MAIL_USERNAME"]
    message["To"] = email

    message.set_content(
        f"""
Xin chào {name},

Bạn đã đăng ký gói tập thành công.

Tên gói: {package_name}
Ngày bắt đầu: {start_date.strftime("%d/%m/%Y")}
Ngày kết thúc: {end_date.strftime("%d/%m/%Y")}

Cảm ơn bạn đã sử dụng dịch vụ của Gym Super Stars.

Trân trọng,
Gym Super Stars
"""
    )

    try:
        with smtplib.SMTP(
            current_app.config["MAIL_SERVER"],
            current_app.config["MAIL_PORT"]
        ) as server:
            server.starttls()

            server.login(
                current_app.config["MAIL_USERNAME"],
                current_app.config["MAIL_PASSWORD"]
            )

            server.send_message(message)

        return True

    except Exception as ex:
        print("Lỗi gửi email:", ex)
        return False