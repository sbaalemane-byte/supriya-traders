from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import StringField, TextAreaField, SelectField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Email, Optional, Length


class EnquiryForm(FlaskForm):
    customer_name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Phone", validators=[DataRequired(), Length(min=7, max=30)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=180)])
    project_type = StringField("Project Type", validators=[Optional(), Length(max=100)])
    product_requirements = TextAreaField("Product Requirements", validators=[Optional(), Length(max=2000)])
    location = StringField("Project / Delivery Location", validators=[Optional(), Length(max=255)])
    quantity = StringField("Quantity", validators=[Optional(), Length(max=100)])
    message = TextAreaField("Additional Details", validators=[Optional(), Length(max=3000)])


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])


class ProductForm(FlaskForm):
    name = StringField("Product Name", validators=[DataRequired(), Length(max=180)])
    brand_id = SelectField("Brand", coerce=int, validators=[Optional()])
    category_id = SelectField("Category", coerce=int, validators=[Optional()])
    image = FileField("Product Image", validators=[FileAllowed({"png", "jpg", "jpeg", "webp"}, "Images only")])
    description = TextAreaField("Description")
    specifications = TextAreaField("Specifications")
    applications = TextAreaField("Applications")
    variants = StringField("Available Variants")
    price = StringField("Price or Request Price")
    available = BooleanField("Available")
    featured = BooleanField("Featured")
