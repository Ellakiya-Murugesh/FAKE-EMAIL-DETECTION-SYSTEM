import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from backend.models.db_models import db, bcrypt
from backend.routes.auth import auth_bp
from backend.routes.analysis import analysis_bp
from backend.routes.admin import admin_bp
from backend.routes.email import email_bp

load_dotenv()

def create_app():
    app = Flask(__name__, static_folder='../static', template_folder='../templates')

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///resai.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(analysis_bp, url_prefix='/api')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(email_bp, url_prefix='/api/email')

    frontend_html = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'html')
    frontend_css  = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'css')
    frontend_js   = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'js')

    @app.route('/')
    def index():
        return send_from_directory(frontend_html, 'index.html')

    @app.route('/<page>.html')
    def serve_page(page):
        return send_from_directory(frontend_html, f'{page}.html')

    @app.route('/css/<path:filename>')
    def serve_css(filename):
        return send_from_directory(frontend_css, filename)

    @app.route('/js/<path:filename>')
    def serve_js(filename):
        return send_from_directory(frontend_js, filename)

    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
