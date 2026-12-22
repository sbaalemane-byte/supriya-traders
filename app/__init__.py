import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=None):
    app = Flask(__name__)
    app.config.from_object(config_class or "config.Config")

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "admin.login"
    login_manager.login_message_category = "warning"

    from app import models

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.Admin, int(user_id))

    from app.routes.main import main_bp
    from app.routes.products import products_bp
    from app.routes.services import services_bp
    from app.routes.enquiries import enquiries_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(enquiries_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.context_processor
    def inject_settings():
        from datetime import datetime
        info = db.session.get(models.BusinessInformation, 1)
        return {"business": info, "now": datetime.utcnow()}

    with app.app_context():
        db.create_all()
        seed_database()

    return app


def seed_database():
    from app.models import Admin, Brand, Category, BusinessInformation, Product
    import os
    from werkzeug.security import generate_password_hash

    if not db.session.get(BusinessInformation, 1):
        db.session.add(BusinessInformation(
            id=1,
            business_name="Supriya Traders",
            tagline="Building Trust. Delivering Quality.",
            address="BH Road, Shivamogga, Karnataka",
            phone=os.getenv("BUSINESS_PHONE", ""),
            whatsapp=os.getenv("BUSINESS_WHATSAPP", ""),
            email=os.getenv("BUSINESS_EMAIL", ""),
            maps_url=os.getenv("GOOGLE_MAPS_URL", ""),
            opening_hours="Please contact us for current opening hours.",
        ))

    brands = ["UltraTech Cement", "Birla Super Cement", "Turbo Steel", "Sri Rama TMT", "Berger Paints", "AAC Blocks", "Wall Care Putty"]
    for name in brands:
        if not Brand.query.filter_by(name=name).first():
            db.session.add(Brand(name=name))

    categories = ["Cement", "Steel and TMT", "Paints", "Construction Blocks", "Waterproofing", "Wall Preparation"]
    for name in categories:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name))

    if Product.query.count() == 0:
        cement = Category.query.filter_by(name="Cement").first()
        steel = Category.query.filter_by(name="Steel and TMT").first()
        paints = Category.query.filter_by(name="Paints").first()
        blocks = Category.query.filter_by(name="Construction Blocks").first()
        waterproof = Category.query.filter_by(name="Waterproofing").first()
        wall = Category.query.filter_by(name="Wall Preparation").first()
        for name, brand_name, category, description in [
            ("UltraTech Cement", "UltraTech Cement", cement, "Trusted cement for foundation, masonry and general construction requirements."),
            ("Birla Super Cement", "Birla Super Cement", cement, "Quality cement for structural and finishing applications."),
            ("Turbo Steel TMT", "Turbo Steel", steel, "TMT steel for reinforced concrete construction."),
            ("Sri Rama TMT", "Sri Rama TMT", steel, "TMT reinforcement steel for project requirements."),
            ("Berger Paint", "Berger Paints", paints, "Interior and exterior paint solutions; variants available on request."),
            ("AAC Blocks", "AAC Blocks", blocks, "Lightweight masonry blocks for efficient construction."),
            ("UltraTech Waterproofing", "UltraTech Cement", waterproof, "Waterproofing products for terraces, bathrooms and damp-prone areas."),
            ("Wall Care Putty", "Wall Care Putty", wall, "Wall preparation putty for smoother paint finishes."),
        ]:
            brand = Brand.query.filter_by(name=brand_name).first()
            slug = name.lower().replace(" ", "-").replace("/", "-")
            db.session.add(Product(name=name, slug=slug, brand=brand, category=category,
                                   description=description, price="Request Price",
                                   available=True, featured=True))

    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD")
    if password and not Admin.query.filter_by(username=username).first():
        db.session.add(Admin(username=username, password_hash=generate_password_hash(password)))

    db.session.commit()
