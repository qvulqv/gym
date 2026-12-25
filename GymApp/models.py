import hashlib
from datetime import date, datetime

from sqlalchemy import (Column, Integer, String, ForeignKey, Enum, Boolean, Date, DateTime, Time, Numeric, Text)
from sqlalchemy.orm import relationship
from enum import Enum as UserEnum
from flask_login import UserMixin
from GymApp import app, db


class RoleEnum(UserEnum):
    USER = 1
    STAFF = 2
    ADMIN = 3
    TRAINER = 4


class Base(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __str__(self):
        if hasattr(self, "name"):
            return self.name
        return str(self.id)


class User(Base, UserMixin):
    __tablename__ = "users"

    name = Column(String(250), nullable=False)
    username = Column(String(100), nullable=False, unique=True)
    password = Column(String(255), nullable=False)

    role = Column(
        Enum(RoleEnum),
        default=RoleEnum.USER,
        nullable=False
    )

    member_id = Column(
        Integer,
        ForeignKey("members.id", ondelete="SET NULL"),
        unique=True,
        nullable=True
    )

    member = relationship(
        "Member",
        back_populates="user",
        uselist=False
    )
    trainer = relationship(
        "Trainer",
        back_populates="user",
        uselist=False
    )


class Member(Base):
    __tablename__ = "members"

    name = Column(String(250), nullable=False)
    gender = Column(String(20))
    birth_date = Column(Date)
    phone = Column(String(20), nullable=False, unique=True)
    email = Column(String(150))
    register_date = Column(Date, default=date.today, nullable=False)

    user = relationship(
        "User",
        back_populates="member",
        uselist=False
    )

    @property
    def membership_status(self):
        today = date.today()

        for package in self.member_packages:
            if (
                    package.status == "ACTIVE"
                    and package.start_date
                    and package.end_date
                    and package.start_date <= today
                    and package.end_date >= today
            ):
                return "ĐANG LÀ HỘI VIÊN"

        if not self.member_packages:
            return "CHƯA LÀ HỘI VIÊN"

        return "HẾT HẠN"


class Trainer(Base):
    __tablename__ = "trainers"

    name = Column(String(250), nullable=False)
    phone = Column(String(20))
    email = Column(String(150))
    specialization = Column(String(250))
    max_members_per_day = Column(
        Integer,
        default=10,
        nullable=False
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )
    user = relationship(
        "User",
        back_populates="trainer",
        uselist=False
    )


class Package(Base):
    __tablename__ = "packages"

    name = Column(String(100), nullable=False, unique=True)
    duration_months = Column(Integer, nullable=False)
    price = Column(Numeric(12, 2), nullable=False)


class Exercise(Base):
    __tablename__ = "exercises"

    name = Column(String(150), nullable=False, unique=True)
    description = Column(Text)


class MemberPackage(Base):
    __tablename__ = "member_packages"

    member_id = Column(
        Integer,
        ForeignKey("members.id"),
        nullable=False
    )

    package_id = Column(
        Integer,
        ForeignKey("packages.id"),
        nullable=False
    )

    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)

    status = Column(
        Enum("PENDING", "ACTIVE", "EXPIRED", "CANCELLED"),
        default="PENDING",
        nullable=False
    )

    payment_method = Column(
        Enum("ONLINE", "OFFLINE"),
        nullable=False
    )

    member = relationship(
        "Member",
        backref="member_packages"
    )

    package = relationship(
        "Package",
        backref="member_packages"
    )
    trainer_id = Column(
        Integer,
        ForeignKey("trainers.id", ondelete="SET NULL"),
        nullable=True
    )

    trainer = relationship(
        "Trainer",
        backref="member_packages"
    )

class WorkoutSchedule(Base):
    __tablename__ = "workout_schedules"

    member_id = Column(
        Integer,
        ForeignKey("members.id"),
        nullable=False
    )

    trainer_id = Column(
        Integer,
        ForeignKey("trainers.id"),
        nullable=False
    )

    exercise_id = Column(
        Integer,
        ForeignKey("exercises.id"),
        nullable=False
    )

    workout_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    sets_count = Column(Integer, default=1)
    reps_count = Column(Integer, default=1)

    status = Column(
        Enum("SCHEDULED", "COMPLETED", "CANCELLED"),
        default="SCHEDULED",
        nullable=False
    )

    note = Column(String(500))

    member = relationship(
        "Member",
        backref="workout_schedules"
    )

    trainer = relationship(
        "Trainer",
        backref="workout_schedules"
    )

    exercise = relationship(
        "Exercise",
        backref="workout_schedules"
    )


class Payment(Base):
    __tablename__ = "payments"

    member_id = Column(
        Integer,
        ForeignKey("members.id"),
        nullable=False
    )

    payment_date = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    total_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    status = Column(
        Enum("PAID", "PENDING", "CANCELLED"),
        default="PAID",
        nullable=False
    )
    payment_method = Column(
        Enum("ONLINE", "OFFLINE"),
        default="ONLINE",
        nullable=False
    )

    note = Column(String(500))

    member = relationship(
        "Member",
        backref="payments"
    )


class PaymentDetail(Base):
    __tablename__ = "payment_details"

    payment_id = Column(
        Integer,
        ForeignKey("payments.id"),
        nullable=False
    )

    member_package_id = Column(
        Integer,
        ForeignKey("member_packages.id"),
        nullable=False
    )

    amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    payment = relationship(
        "Payment",
        backref="payment_details"
    )

    member_package = relationship(
        "MemberPackage",
        backref="payment_details"
    )


class Setting(Base):
    __tablename__ = "settings"

    setting_key = Column(
        String(100),
        nullable=False,
        unique=True
    )

    setting_value = Column(
        String(255),
        nullable=False
    )

    description = Column(String(500))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        admin = User.query.filter_by(
            username="admin"
        ).first()
        password = "1234"

        if not admin:
            admin = User(
                name="Quản trị viên",
                username="admin",
                password=hashlib.md5(password.encode("utf-8")).hexdigest(),
                role=RoleEnum.ADMIN
            )
            db.session.add(admin)

        trainer = User(
            name="Huấn luyện viên 1",
            username="trainer1",
            password=hashlib.md5(password.encode("utf-8")).hexdigest(),
            role=RoleEnum.TRAINER
        )
        db.session.add(trainer)
        staff = User(
            name="Nhân viên 1",
            username="staff1",
            password=hashlib.md5(password.encode("utf-8")).hexdigest(),
            role=RoleEnum.STAFF
        )
        db.session.add(staff)

        packages = [
            Package(
                name="Gói 1 tháng",
                duration_months=1,
                price=500000
            ),
            Package(
                name="Gói 3 tháng",
                duration_months=3,
                price=1200000
            ),
            Package(
                name="Gói 6 tháng",
                duration_months=6,
                price=2000000
            ),
            Package(
                name="Gói 12 tháng",
                duration_months=12,
                price=3500000
            )
        ]

        for package in packages:
            exists = Package.query.filter_by(
                name=package.name
            ).first()

            if not exists:
                db.session.add(package)

        exercises = [
            Exercise(
                name="Squat",
                description="Bài tập cơ chân"
            ),
            Exercise(
                name="Bench Press",
                description="Bài tập cơ ngực"
            ),
            Exercise(
                name="Deadlift",
                description="Bài tập cơ lưng"
            )
        ]

        for exercise in exercises:
            exists = Exercise.query.filter_by(
                name=exercise.name
            ).first()

            if not exists:
                db.session.add(exercise)

        db.session.commit()
