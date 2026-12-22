from flask import Blueprint, render_template, request
from app import db
from app.models import Product, Brand, Category

products_bp = Blueprint("products", __name__)


@products_bp.route("/products")
def catalogue():
    query = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    brand_id = request.args.get("brand", type=int)
    products_query = Product.query
    if query:
        products_query = products_query.filter(
            db.or_(Product.name.ilike(f"%{query}%"), Product.description.ilike(f"%{query}%"))
        )
    if category_id:
        products_query = products_query.filter_by(category_id=category_id)
    if brand_id:
        products_query = products_query.filter_by(brand_id=brand_id)
    products = products_query.filter_by(available=True).all()
    return render_template("products.html", products=products, brands=Brand.query.all(),
                           categories=Category.query.all())


@products_bp.route("/products/<slug>")
def detail(slug):
    product = Product.query.filter_by(slug=slug).first_or_404()
    from app.forms import EnquiryForm
    return render_template("product_detail.html", product=product, form=EnquiryForm())
