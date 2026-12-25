import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)

app.secret_key = "sdbajsdajksdbbjhr3r2342343"
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://root:1234@localhost/gymdb?charset=utf8mb4"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USERNAME"] = os.getenv("GYM_MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("GYM_MAIL_PASSWORD")
db = SQLAlchemy(app)
login = LoginManager(app)

