from flask import Blueprint, render_template, request
from app.models import Product, Brand, Category, BusinessInformation

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured = Product.query.filter_by(featured=True, available=True).limit(8).all()
    brands = Brand.query.limit(12).all()
    return render_template("index.html", featured=featured, brands=brands)


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/who-we-serve")
def who_we_serve():
    return render_template("who_we_serve.html")


@main_bp.route("/contact")
def contact():
    from app.forms import EnquiryForm
    return render_template("contact.html", form=EnquiryForm())


@main_bp.route("/robots.txt")
def robots():
    return "User-agent: *\nAllow: /\nSitemap: /sitemap.xml\n", 200, {"Content-Type": "text/plain"}


@main_bp.route("/sitemap.xml")
def sitemap():
    from flask import current_app
    from app.models import Product
    return render_template("sitemap.xml", products=Product.query.filter_by(available=True).all()), 200, {"Content-Type": "application/xml"}
