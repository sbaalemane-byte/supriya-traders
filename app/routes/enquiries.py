from flask import Blueprint, redirect, request, flash, url_for
from app import db
from app.models import Enquiry
from app.forms import EnquiryForm

enquiries_bp = Blueprint("enquiries", __name__)


@enquiries_bp.route("/enquiry", methods=["POST"])
def submit():
    form = EnquiryForm()
    if not form.validate_on_submit():
        flash("Please complete the required fields correctly.", "danger")
        return redirect(request.referrer or url_for("main.index"))

    enquiry = Enquiry(
        customer_name=form.customer_name.data.strip(),
        phone=form.phone.data.strip(),
        email=form.email.data.strip() if form.email.data else None,
        category=request.args.get("category", "General Enquiry"),
        project_type=form.project_type.data,
        product_requirements=form.product_requirements.data,
        location=form.location.data,
        quantity=form.quantity.data,
        message=form.message.data,
    )
    db.session.add(enquiry)
    db.session.commit()
    flash("Thank you. Your enquiry has been received. We will contact you shortly.", "success")
    return redirect(request.referrer or url_for("main.index"))
