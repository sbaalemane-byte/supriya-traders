from flask import Blueprint, render_template
from app.forms import EnquiryForm

services_bp = Blueprint("services", __name__)


@services_bp.route("/services")
def index():
    return render_template("services.html")


@services_bp.route("/services/<service>")
def service_detail(service):
    allowed = {"delivery", "bulk-orders", "rmc", "paint", "waterproofing"}
    if service not in allowed:
        return "", 404
    return render_template("service_detail.html", service=service, form=EnquiryForm())
