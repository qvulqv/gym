from datetime import date

from sqlalchemy import extract, func

from GymApp import db
from GymApp.models import Member, MemberPackage, Payment


def get_member_registrations_by_month(year=None):
    selected_year = year or date.today().year

    rows = (
        db.session.query(
            extract("month", Member.register_date).label("month"),
            func.count(Member.id).label("total")
        )
        .filter(extract("year", Member.register_date) == selected_year)
        .group_by(extract("month", Member.register_date))
        .order_by(extract("month", Member.register_date))
        .all()
    )

    totals_by_month = {
        int(row.month): int(row.total)
        for row in rows
    }

    return [
        {
            "month": month,
            "label": f"Tháng {month}",
            "total": totals_by_month.get(month, 0)
        }
        for month in range(1, 13)
    ]


def get_revenue_by_month(year=None):
    selected_year = year or date.today().year

    rows = (
        db.session.query(
            extract("month", Payment.payment_date).label("month"),
            func.coalesce(func.sum(Payment.total_amount), 0).label("revenue")
        )
        .filter(extract("year", Payment.payment_date) == selected_year)
        .filter(Payment.status == "PAID")
        .group_by(extract("month", Payment.payment_date))
        .order_by(extract("month", Payment.payment_date))
        .all()
    )

    revenue_by_month = {
        int(row.month): float(row.revenue or 0)
        for row in rows
    }

    return [
        {
            "month": month,
            "label": f"Tháng {month}",
            "revenue": revenue_by_month.get(month, 0)
        }
        for month in range(1, 13)
    ]


def get_active_member_count(as_of_date=None):
    selected_date = as_of_date or date.today()

    total = (
        db.session.query(
            func.count(func.distinct(MemberPackage.member_id))
        )
        .filter(MemberPackage.active.is_(True))
        .filter(MemberPackage.status == "ACTIVE")
        .filter(MemberPackage.start_date <= selected_date)
        .filter(MemberPackage.end_date >= selected_date)
        .scalar()
    )

    return int(total or 0)


def get_statistics(year=None, as_of_date=None):
    return {
        "member_registrations": get_member_registrations_by_month(year),
        "revenue": get_revenue_by_month(year),
        "active_members": get_active_member_count(as_of_date)
    }
