from GymApp import app

from GymApp.routes import auth, dashboards, members, pages, public, staff


if __name__ == '__main__':
    app.run(debug=True)