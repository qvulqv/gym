from GymApp.dao.member_dao import (
    register_package,
    confirm_package_registration,
    Trainer
)

from GymApp.models import MemberPackage


def register_offline_package(member_id, package_id):
    return register_package(
        member_id=member_id,
        package_id=package_id,
        payment_method="OFFLINE"
    )


def get_pending_package_requests():
    return MemberPackage.query.filter_by(
        status="PENDING"
    ).order_by(
        MemberPackage.id.desc()
    ).all()


def confirm_package_request(
    member_package_id,
    confirmed_by_id
):
    return confirm_package_registration(
        member_package_id=member_package_id,
        confirmed_by_id=confirmed_by_id
    )

def get_trainers():
    return Trainer.query.filter_by(
        active=True
    ).order_by(
        Trainer.name
    ).all()