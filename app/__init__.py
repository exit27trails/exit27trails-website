from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    # Import models to register them with SQLAlchemy
    from app import models
    
    # Register blueprints
    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)
    
    # Initialize admin panel
    from app.admin import init_admin
    init_admin(app, db)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

