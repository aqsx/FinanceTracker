from flask import Flask
from .db import init_db
from .routes import bp as main_bp
from .forms import csrf
from flask_wtf.csrf import generate_csrf


def create_app():
	app = Flask(__name__, instance_relative_config=False)
	app.config.from_object('config.Config')
	csrf.init_app(app)
	init_db(app)
	app.register_blueprint(main_bp)

	@app.context_processor
	def inject_csrf_token():
		return dict(csrf_token=generate_csrf)
	return app
