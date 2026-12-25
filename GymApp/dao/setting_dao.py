from GymApp import db, app

from GymApp.models import Setting


def get_setting(setting_key):
    return Setting.query.filter_by(setting_key=setting_key).first()


def add_setting(setting_key, setting_value, description):
    u = Setting(
        setting_key=setting_key,
        setting_value=setting_value,
        description=description
    )

    db.session.add(u)
    db.session.commit()


def change_max_days_per_week(max_days):
    u = Setting.query.filter_by(
        setting_key="Max day per week"
    ).first()

    if u is None:
        return None

    u.setting_value = max_days
    db.session.commit()
