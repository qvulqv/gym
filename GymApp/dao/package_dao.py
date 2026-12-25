from GymApp import db, app

from GymApp.models import Package


def get_package():
    return Package.query.all()


def add_package(name, duration_months, price):
    u = Package(
        name=name,
        duration_months=duration_months,
        price=price
    )

    db.session.add(u)
    db.session.commit()

def change_price_package_by_id_package(package_id, new_price):
    u = Package.query.get(package_id)

    if u is None:
        return None

    if new_price < 0:
        raise ValueError("giá gói tập không được âm!")

    u.price = new_price
    db.session.commit()

    return u

