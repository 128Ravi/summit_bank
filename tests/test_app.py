
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def logged_in_client(client):
    client.post(
        "/",
        data={
            "username": "admin",
            "password": "summit123"
        }
    )
    return client


# --------------------------------
# LOGIN TESTS
# --------------------------------

def test_login_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200


def test_login_with_valid_credentials(client):
    response = client.post(
        "/",
        data={
            "username": "admin",
            "password": "summit123"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/dashboard")


def test_login_with_invalid_credentials(client):
    response = client.post(
        "/",
        data={
            "username": "admin",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "user" not in session


def test_logout(logged_in_client):
    response = logged_in_client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/")

    with logged_in_client.session_transaction() as session:
        assert "user" not in session


# --------------------------------
# AUTHENTICATION TESTS
# --------------------------------

@pytest.mark.parametrize(
    "url",
    [
        "/dashboard",
        "/accounts",
        "/transfers",
        "/transactions",
        "/transactions/download",
        "/cards",
        "/loans"
    ]
)
def test_pages_redirect_without_login(client, url):
    response = client.get(url)

    assert response.status_code == 302
    assert response.location.endswith("/")


# --------------------------------
# DASHBOARD TESTS
# --------------------------------

def test_dashboard_loads(logged_in_client):
    response = logged_in_client.get("/dashboard")

    assert response.status_code == 200


# --------------------------------
# ACCOUNTS TESTS
# --------------------------------

def test_accounts_page_loads(logged_in_client):
    response = logged_in_client.get("/accounts")

    assert response.status_code == 200
    assert b"Savings Account" in response.data
    assert b"Current Account" in response.data


# --------------------------------
# MONEY TRANSFER TESTS
# --------------------------------

def test_transfer_page_loads(logged_in_client):
    response = logged_in_client.get("/transfers")

    assert response.status_code == 200


def test_valid_money_transfer(logged_in_client):
    response = logged_in_client.post(
        "/transfers",
        data={
            "source_account": "0",
            "beneficiary": "Test Beneficiary",
            "account_number": "123456789",
            "confirm_account": "123456789",
            "ifsc": "ABCD0123456",
            "transfer_type": "NEFT",
            "amount": "1000",
            "remarks": "Unit test"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/transfer-success")

    with logged_in_client.session_transaction() as session:
        assert session["last_transfer"]["amount"] == 1000.0


def test_transfer_rejects_invalid_account_number(logged_in_client):
    response = logged_in_client.post(
        "/transfers",
        data={
            "source_account": "0",
            "beneficiary": "Test Beneficiary",
            "account_number": "123",
            "confirm_account": "123",
            "ifsc": "ABCD0123456",
            "transfer_type": "NEFT",
            "amount": "1000"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/transfers")


def test_transfer_rejects_mismatched_account_numbers(logged_in_client):
    response = logged_in_client.post(
        "/transfers",
        data={
            "source_account": "0",
            "beneficiary": "Test Beneficiary",
            "account_number": "123456789",
            "confirm_account": "987654321",
            "ifsc": "ABCD0123456",
            "transfer_type": "NEFT",
            "amount": "1000"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/transfers")


def test_transfer_rejects_zero_amount(logged_in_client):
    response = logged_in_client.post(
        "/transfers",
        data={
            "source_account": "0",
            "beneficiary": "Test Beneficiary",
            "account_number": "123456789",
            "confirm_account": "123456789",
            "ifsc": "ABCD0123456",
            "transfer_type": "NEFT",
            "amount": "0"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/transfers")


def test_transfer_success_page_requires_transfer_details(logged_in_client):
    response = logged_in_client.get("/transfer-success")

    assert response.status_code == 302
    assert response.location.endswith("/transfers")


# --------------------------------
# TRANSACTION TESTS
# --------------------------------

def test_transactions_page_loads(logged_in_client):
    response = logged_in_client.get("/transactions")

    assert response.status_code == 200


def test_transaction_search(logged_in_client):
    response = logged_in_client.get(
        "/transactions?search=Amazon"
    )

    assert response.status_code == 200
    assert b"Amazon Shopping" in response.data


def test_transaction_credit_filter(logged_in_client):
    response = logged_in_client.get(
        "/transactions?type=Credit"
    )

    assert response.status_code == 200
    assert b"Salary Credit" in response.data


def test_transaction_csv_download(logged_in_client):
    response = logged_in_client.get(
        "/transactions/download"
    )

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert b"Reference" in response.data
    assert b"Amazon Shopping" in response.data


# --------------------------------
# CARDS MANAGEMENT TESTS
# --------------------------------

def test_cards_page_loads(logged_in_client):
    response = logged_in_client.get("/cards")

    assert response.status_code == 200


def test_freeze_debit_card(logged_in_client):
    response = logged_in_client.post(
        "/toggle-card/debit"
    )

    assert response.status_code == 302
    assert response.location.endswith("/cards")

    with logged_in_client.session_transaction() as session:
        assert session["card_status"]["debit"] == "Frozen"


def test_unfreeze_debit_card(logged_in_client):
    logged_in_client.post("/toggle-card/debit")
    logged_in_client.post("/toggle-card/debit")

    with logged_in_client.session_transaction() as session:
        assert session["card_status"]["debit"] == "Active"


# --------------------------------
# LOAN MANAGEMENT TESTS
# --------------------------------

def test_loans_page_loads(logged_in_client):
    response = logged_in_client.get("/loans")

    assert response.status_code == 200
    assert b"Personal Loan" in response.data
    assert b"Vehicle Loan" in response.data


def test_valid_loan_application(logged_in_client):
    response = logged_in_client.post(
        "/loans/apply",
        data={
            "loan_type": "Personal Loan",
            "amount": "200000",
            "tenure": "5",
            "employment": "Salaried"
        }
    )

    assert response.status_code == 200

    with logged_in_client.session_transaction() as session:
        assert session["last_loan_application"]["status"] == "Submitted"
        assert session["last_loan_application"]["amount"] == 200000.0


def test_loan_application_rejects_invalid_amount(logged_in_client):
    response = logged_in_client.post(
        "/loans/apply",
        data={
            "loan_type": "Personal Loan",
            "amount": "5000",
            "tenure": "5",
            "employment": "Salaried"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("#loan-application")
