from GymApp import db, app
import hashlib

from GymApp.models import User, RoleEnum, Trainer


def get_user_by_id(user_id):
    return User.query.get(user_id)


def get_user():
    return User.query.get(1)


def get_user_by_username(username):
    return User.query.filter_by(username=username).first()


from datetime import datetime
import hashlib

from GymApp import db
from GymApp.models import User, Member, RoleEnum


def add_user_with_member(
    name,
    username,
    password,
    gender,
    birth_date,
    phone,
    email
):
    if User.query.filter_by(username=username).first():
        return None, "USERNAME_EXISTS"

    if Member.query.filter_by(phone=phone).first():
        return None, "PHONE_EXISTS"

    try:
        member = Member(
            name=name,
            gender=gender,
            birth_date=birth_date,
            phone=phone,
            email=email
        )

        db.session.add(member)
        db.session.flush()

        user = User(
            name=name,
            username=username,
            password=hashlib.md5(
                password.encode("utf-8")
            ).hexdigest(),
            role=RoleEnum.USER,
            member_id=member.id
        )

        db.session.add(user)
        db.session.commit()

        return user, None

    except Exception:
        db.session.rollback()
        raise

def add_trainer(
    name,
    username,
    password,
    phone=None,
    email=None,
    specialization=None,
    max_members_per_day=10
):
    user_exists = User.query.filter_by(username=username).first()

    if user_exists:
        return None

    password_hash = hashlib.md5(
        password.encode("utf-8")
    ).hexdigest()

    trainer_user = User(
        name=name,
        username=username,
        password=password_hash,
        role=RoleEnum.TRAINER
    )

    trainer = Trainer(
        name=name,
        phone=phone,
        email=email,
        specialization=specialization,
        max_members_per_day=max_members_per_day,
        user=trainer_user
    )

    try:
        db.session.add(trainer)
        db.session.commit()

        return trainer_user, trainer

    except IntegrityError:
        db.session.rollback()
        raise




def auth_user(username, password):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()

    return User.query.filter(
        User.username == username,
        User.password == password
    ).first()