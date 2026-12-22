from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Admin(TimestampMixin, UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Brand(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    products = db.relationship("Product", back_populates="brand")


class Category(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    products = db.relationship("Product", back_populates="category")


class Product(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand.id"))
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    brand = db.relationship("Brand", back_populates="products")
    category = db.relationship("Category", back_populates="products")
    image = db.Column(db.String(255))
    description = db.Column(db.Text)
    specifications = db.Column(db.Text)
    applications = db.Column(db.Text)
    variants = db.Column(db.String(255))
    price = db.Column(db.String(120))
    available = db.Column(db.Boolean, default=True, nullable=False)
    featured = db.Column(db.Boolean, default=False, nullable=False)


class Enquiry(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(180))
    category = db.Column(db.String(80), nullable=False)
    project_type = db.Column(db.String(100))
    product_requirements = db.Column(db.Text)
    location = db.Column(db.String(255))
    quantity = db.Column(db.String(100))
    message = db.Column(db.Text)
    status = db.Column(db.String(30), default="New", nullable=False)
    notes = db.relationship("EnquiryNote", back_populates="enquiry", cascade="all, delete-orphan")


class EnquiryNote(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    enquiry_id = db.Column(db.Integer, db.ForeignKey("enquiry.id"), nullable=False)
    enquiry = db.relationship("Enquiry", back_populates="notes")
    note = db.Column(db.Text, nullable=False)


class Quotation(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    enquiry_id = db.Column(db.Integer, db.ForeignKey("enquiry.id"), nullable=False)
    amount = db.Column(db.String(120))
    details = db.Column(db.Text)
    status = db.Column(db.String(40), default="Draft", nullable=False)
    enquiry = db.relationship("Enquiry")


class BusinessInformation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    business_name = db.Column(db.String(120), nullable=False)
    tagline = db.Column(db.String(180))
    address = db.Column(db.String(255))
    phone = db.Column(db.String(30))
    whatsapp = db.Column(db.String(30))
    email = db.Column(db.String(180))
    maps_url = db.Column(db.String(500))
    opening_hours = db.Column(db.String(255))
    about = db.Column(db.Text)


class Service(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    description = db.Column(db.Text)
    enabled = db.Column(db.Boolean, default=True, nullable=False)
