"""Starts the Flask API. Business logic lives in controllers/."""
from flask import Flask, jsonify
from flask_cors import CORS
from pymongo.errors import PyMongoError, WriteError

from config import settings
from config.bootstrap import bootstrap
from config.db import db, supports_transactions
from routes import ai_routes, auth_routes, booking_routes, car_routes, report_routes
from utils.helpers import fail
from utils.realtime import socketio


def register_errors(app):
    @app.errorhandler(WriteError)
    def on_write_error(e):
        if e.code == 11000:
            return fail("That value already exists", 409)
        if e.code == 121:
            return fail("The data failed the database validation rules")
        return fail("The database could not save that", 400)

    @app.errorhandler(PyMongoError)
    def on_mongo_error(e):
        app.logger.exception(e)
        return fail("Database problem, please try again", 503)


def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": settings.ORIGINS}})
    socketio.init_app(app, cors_allowed_origins=settings.ORIGINS, async_mode="threading")
    for module in (auth_routes, car_routes, booking_routes, report_routes, ai_routes):
        app.register_blueprint(module.bp)
    register_errors(app)

    @app.get("/api/health")
    def health():
        db.command("ping")
        return jsonify({"status": "ok", "transactions": supports_transactions()})

    return app


app = create_app()

if __name__ == "__main__":
    bootstrap()
    mode = "ON" if supports_transactions() else "OFF (standalone MongoDB, see README)"
    print(f"Transactions: {mode}")
    socketio.run(app, host="0.0.0.0", port=settings.PORT, debug=settings.DEBUG,
                 allow_unsafe_werkzeug=True)
