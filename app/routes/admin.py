import os
from pathlib import Path
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import Admin, Product, Brand, Category, Enquiry, EnquiryNote, BusinessInformation
from app.forms import LoginForm, ProductForm

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data.strip()).first()
        if admin and admin.check_password(form.password.data):
            login_user(admin)
            return redirect(url_for("admin.dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    return render_template("admin/dashboard.html",
                           product_count=Product.query.count(),
                           enquiry_count=Enquiry.query.count(),
                           new_enquiries=Enquiry.query.filter_by(status="New").count())


@admin_bp.route("/products")
@login_required
def products():
    return render_template("admin/products.html", products=Product.query.order_by(Product.name).all())


def save_product_image(file):
    if not file:
        return None
    filename = secure_filename(file.filename)
    extension = filename.rsplit(".", 1)[-1].lower()
    if extension not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        raise ValueError("Unsupported image type.")
    destination = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    file.save(destination)
    return f"/static/uploads/{filename}"


@admin_bp.route("/products/add", methods=["GET", "POST"])
@admin_bp.route("/products/<int:id>/edit", methods=["GET", "POST"])
@login_required
def product_edit(id=None):
    product = db.session.get(Product, id) if id else None
    if id and not product:
        abort(404)
    form = ProductForm(obj=product)
    form.brand_id.choices = [(0, "No brand")] + [(b.id, b.name) for b in Brand.query.order_by(Brand.name)]
    form.category_id.choices = [(0, "No category")] + [(c.id, c.name) for c in Category.query.order_by(Category.name)]
    if form.validate_on_submit():
        if not product:
            product = Product()
            db.session.add(product)
        product.name = form.name.data.strip()
        product.slug = product.name.lower().replace(" ", "-").replace("/", "-")
        product.brand_id = form.brand_id.data or None
        product.category_id = form.category_id.data or None
        product.description = form.description.data
        product.specifications = form.specifications.data
        product.applications = form.applications.data
        product.variants = form.variants.data
        product.price = form.price.data
        product.available = form.available.data
        product.featured = form.featured.data
        try:
            uploaded = save_product_image(form.image.data)
            if uploaded:
                product.image = uploaded
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("admin/product_form.html", form=form, product=product)
        db.session.commit()
        flash("Product saved.", "success")
        return redirect(url_for("admin.products"))
    return render_template("admin/product_form.html", form=form, product=product)


@admin_bp.route("/products/<int:id>/delete", methods=["POST"])
@login_required
def product_delete(id):
    product = db.session.get(Product, id)
    if not product:
        abort(404)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/enquiries")
@login_required
def enquiries():
    status = request.args.get("status")
    search = request.args.get("q", "").strip()
    query = Enquiry.query
    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.filter(db.or_(Enquiry.customer_name.ilike(f"%{search}%"),
                                    Enquiry.phone.ilike(f"%{search}%"),
                                    Enquiry.category.ilike(f"%{search}%")))
    enquiries = query.order_by(Enquiry.created_at.desc()).all()
    return render_template("admin/enquiries.html", enquiries=enquiries)


@admin_bp.route("/enquiries/<int:id>", methods=["GET", "POST"])
@login_required
def enquiry_detail(id):
    enquiry = db.session.get(Enquiry, id)
    if not enquiry:
        abort(404)
    if request.method == "POST":
        enquiry.status = request.form.get("status", enquiry.status)
        note = request.form.get("note", "").strip()
        if note:
            db.session.add(EnquiryNote(enquiry=enquiry, note=note))
        db.session.commit()
        flash("Enquiry updated.", "success")
        return redirect(url_for("admin.enquiry_detail", id=id))
    return render_template("admin/enquiry_detail.html", enquiry=enquiry)


@admin_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    info = db.session.get(BusinessInformation, 1)
    if not info:
        info = BusinessInformation(id=1, business_name="Supriya Traders")
        db.session.add(info)
    if request.method == "POST":
        info.business_name = request.form.get("business_name", info.business_name)
        info.tagline = request.form.get("tagline", "")
        info.address = request.form.get("address", "")
        info.phone = request.form.get("phone", "")
        info.whatsapp = request.form.get("whatsapp", "")
        info.email = request.form.get("email", "")
        info.maps_url = request.form.get("maps_url", "")
        info.opening_hours = request.form.get("opening_hours", "")
        info.about = request.form.get("about", "")
        db.session.commit()
        flash("Business information updated.", "success")
        return redirect(url_for("admin.settings"))
    return render_template("admin/settings.html", info=info)
