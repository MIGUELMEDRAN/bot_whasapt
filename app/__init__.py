from flask import Flask
from .webhook import webhook_bp

def create_app():
	app = Flask(__name__)

	@app.get("/")
	def health():
		return "Vet Bot OK", 200

	app.register_blueprint(webhook_bp, url_prefix="/meta")
	return app