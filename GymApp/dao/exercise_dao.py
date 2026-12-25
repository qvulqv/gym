from GymApp import db, app

from GymApp.models import Exercise


def get_exercises():
    return Exercise.query.order_by(Exercise.id).all()


def add_exercise(name, description):
    u = Exercise(
        name=name,
        description=description
    )

    db.session.add(u)
    db.session.commit()


def change_exercise_by_id_exercise(
    exercise_id,
    new_name,
    new_description
):
    u = Exercise.query.get(exercise_id)

    if u is None:
        return None

    if new_name == None:
        new_name = u.name

    if new_description == None:
        new_description = u.description

    u.name = new_name
    u.description = new_description

    db.session.commit()

    return u


def delete_exercise(exercise_id):
    u = Exercise.query.get(exercise_id)

    if u is None:
        return None

    db.session.delete(u)
    db.session.commit()
