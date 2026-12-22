import pytest
from app import create_app, db
from app.models import Enquiry


class TestConfig:
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "test-secret"
    UPLOAD_FOLDER = "app/static/uploads"
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


@pytest.fixture
def app():
    app = create_app(TestConfig)
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_public_routes(client):
    for path in ["/", "/products", "/services", "/about", "/who-we-serve", "/contact",
                 "/robots.txt", "/sitemap.xml"]:
        response = client.get(path)
        assert response.status_code == 200


def test_product_search_and_detail(client):
    response = client.get("/products?q=Cement")
    assert response.status_code == 200
    assert b"Cement" in response.data
    response = client.get("/products/ultratech-cement")
    assert response.status_code == 200


def test_enquiry_persists(client, app):
    response = client.post("/enquiry?category=General%20Enquiry", data={
        "customer_name": "Test Customer",
        "phone": "9876543210",
        "email": "test@example.com",
        "project_type": "Individual House",
        "location": "Shivamogga",
        "message": "Please contact me",
    })
    assert response.status_code == 302
    with app.app_context():
        enquiry = Enquiry.query.filter_by(customer_name="Test Customer").first()
        assert enquiry is not None
        assert enquiry.status == "New"


def test_admin_requires_login(client):
    assert client.get("/admin/", follow_redirects=False).status_code == 302
    assert client.get("/admin/products", follow_redirects=False).status_code == 302
