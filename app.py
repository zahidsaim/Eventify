from flask import Flask
from routes.auth import auth
from routes.dashboard import dashboard
from routes.events import events

from routes.browse import browse

from routes.registrations import registrations
from flask import Flask, render_template
app = Flask(__name__)

app.secret_key = "eventify-development-secret-key"

app.register_blueprint(auth)
app.register_blueprint(dashboard)
app.register_blueprint(events)
app.register_blueprint(browse)
app.register_blueprint(registrations)


@app.route('/')
def home():
    return render_template('home.html')


if __name__ == '__main__':
    app.run(debug=True)