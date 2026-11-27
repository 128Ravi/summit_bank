import csv
from io import StringIO
from flask import Response

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)
import uuid
import re

app = Flask(__name__)
app.secret_key = "summit-bank-demo-secret-key"

# --------------------------------
# DEMO LOGIN CREDENTIALS
# --------------------------------

DEMO_USERNAME = "admin"
DEMO_PASSWORD = "summit123"


# --------------------------------
# SAMPLE BANK ACCOUNTS
# --------------------------------

accounts_data = [
    {
        "name": "Savings Account",
        "number": "XXXX XXXX 4521",
        "type": "Savings",
        "balance": 625450.00,
        "ifsc": "SUMT0004521",
        "branch": "Chennai Main Branch",
        "opened": "15 March 2022",
        "status": "Active",
        "color": "blue"
    },
    {
        "name": "Current Account",
        "number": "XXXX XXXX 8912",
        "type": "Current",
        "balance": 250000.00,
        "ifsc": "SUMT0008912",
        "branch": "Chennai Main Branch",
        "opened": "10 August 2023",
        "status": "Active",
        "color": "purple"
    }
]


# --------------------------------
# LOGIN PAGE
# --------------------------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == DEMO_USERNAME and password == DEMO_PASSWORD:

            session["user"] = username

            return redirect(url_for("dashboard"))

        flash("Invalid username or password. Please try again.", "error")

    return render_template("login.html")


# --------------------------------
# CUSTOMER DASHBOARD
# --------------------------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# --------------------------------
# MY ACCOUNTS
# --------------------------------

@app.route("/accounts")
def accounts():

    if "user" not in session:
        return redirect(url_for("login"))

    total_balance = sum(
        account["balance"] for account in accounts_data
    )

    return render_template(
        "accounts.html",
        username=session["user"],
        accounts=accounts_data,
        total_balance=total_balance
    )


# --------------------------------
# MONEY TRANSFER
# --------------------------------

@app.route("/transfers", methods=["GET", "POST"])
def transfers():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        # Read form details
        source_index = request.form.get("source_account", "")
        beneficiary = request.form.get("beneficiary", "").strip()
        account_number = request.form.get("account_number", "").strip()
        confirm_account = request.form.get("confirm_account", "").strip()
        ifsc = request.form.get("ifsc", "").strip().upper()
        transfer_type = request.form.get("transfer_type", "")
        remarks = request.form.get("remarks", "").strip()

        # Validate source account
        try:
            source_index = int(source_index)
        except (ValueError, TypeError):
            flash("Please select a valid source account.", "error")
            return redirect(url_for("transfers"))

        if not 0 <= source_index < len(accounts_data):
            flash("Invalid source account.", "error")
            return redirect(url_for("transfers"))

        # Validate beneficiary
        if not beneficiary or len(beneficiary) > 100:
            flash("Please enter a valid beneficiary name.", "error")
            return redirect(url_for("transfers"))

        # Validate account number
        if not re.fullmatch(r"[0-9]{9,18}", account_number):
            flash("Account number must contain 9 to 18 digits.", "error")
            return redirect(url_for("transfers"))

        # Confirm account number
        if account_number != confirm_account:
            flash("Account numbers do not match.", "error")
            return redirect(url_for("transfers"))

        # Validate IFSC
        if not re.fullmatch(r"[A-Z]{4}0[A-Z0-9]{6}", ifsc):
            flash("Please enter a valid IFSC format.", "error")
            return redirect(url_for("transfers"))

        # Validate transfer type
        if transfer_type not in ["IMPS", "NEFT", "RTGS"]:
            flash("Please select a valid transfer method.", "error")
            return redirect(url_for("transfers"))

        # Validate amount
        try:
            amount = round(float(request.form.get("amount", "0")), 2)
        except (ValueError, TypeError):
            flash("Please enter a valid transfer amount.", "error")
            return redirect(url_for("transfers"))

        selected_account = accounts_data[source_index]

        if amount <= 0:
            flash("Transfer amount must be greater than zero.", "error")
            return redirect(url_for("transfers"))

        if amount > selected_account["balance"]:
            flash("Insufficient demo account balance.", "error")
            return redirect(url_for("transfers"))

        # Create demo transaction reference
        reference = "SMT" + uuid.uuid4().hex[:10].upper()

        transfer_details = {
            "beneficiary": beneficiary,
            "account_number": "XXXX" + account_number[-4:],
            "ifsc": ifsc,
            "amount": amount,
            "transfer_type": transfer_type,
            "remarks": remarks or "N/A",
            "reference": reference,
            "source": selected_account["name"]
        }

        # Save confirmation in session
        session["last_transfer"] = transfer_details

        # Redirect to confirmation
        return redirect(url_for("transfer_success"))

    return render_template(
        "transfers.html",
        username=session["user"],
        accounts=accounts_data
    )


# --------------------------------
# TRANSFER SUCCESS PAGE
# --------------------------------

@app.route("/transfer-success")
def transfer_success():

    if "user" not in session:
        return redirect(url_for("login"))

    transfer = session.get("last_transfer")

    if not transfer:
        return redirect(url_for("transfers"))

    return render_template(
        "transfer_success.html",
        username=session["user"],
        transfer=transfer
    )



# --------------------------------
# SAMPLE TRANSACTION DATA
# --------------------------------

transactions_data = [
    {
        "reference": "SMT20261127001",
        "description": "Amazon Shopping",
        "date": "27 Nov 2026",
        "type": "Debit",
        "category": "Shopping",
        "amount": 2450.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261125002",
        "description": "Salary Credit",
        "date": "25 Nov 2026",
        "type": "Credit",
        "category": "Salary",
        "amount": 85000.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261122003",
        "description": "Electricity Bill",
        "date": "22 Nov 2026",
        "type": "Debit",
        "category": "Bills",
        "amount": 1850.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261120004",
        "description": "UPI Transfer",
        "date": "20 Nov 2026",
        "type": "Debit",
        "category": "Transfer",
        "amount": 5000.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261118005",
        "description": "Freelance Payment",
        "date": "18 Nov 2026",
        "type": "Credit",
        "category": "Income",
        "amount": 12000.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261115006",
        "description": "Mobile Recharge",
        "date": "15 Nov 2026",
        "type": "Debit",
        "category": "Bills",
        "amount": 599.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261112007",
        "description": "Cashback Received",
        "date": "12 Nov 2026",
        "type": "Credit",
        "category": "Rewards",
        "amount": 250.00,
        "status": "Completed"
    },
    {
        "reference": "SMT20261110008",
        "description": "Shopping Payment",
        "date": "10 Nov 2026",
        "type": "Debit",
        "category": "Shopping",
        "amount": 3200.00,
        "status": "Pending"
    }
]


# --------------------------------
# TRANSACTION HISTORY
# --------------------------------

@app.route("/transactions")
def transactions():

    if "user" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()
    transaction_type = request.args.get("type", "All")
    status = request.args.get("status", "All")

    filtered_transactions = transactions_data.copy()

    # Search by description or reference
    if search:
        filtered_transactions = [
            transaction for transaction in filtered_transactions
            if search.lower() in transaction["description"].lower()
            or search.lower() in transaction["reference"].lower()
        ]

    # Filter credit and debit
    if transaction_type in ["Credit", "Debit"]:
        filtered_transactions = [
            transaction for transaction in filtered_transactions
            if transaction["type"] == transaction_type
        ]

    # Filter status
    if status in ["Completed", "Pending", "Failed"]:
        filtered_transactions = [
            transaction for transaction in filtered_transactions
            if transaction["status"] == status
        ]

    total_credit = sum(
        t["amount"] for t in filtered_transactions
        if t["type"] == "Credit"
    )

    total_debit = sum(
        t["amount"] for t in filtered_transactions
        if t["type"] == "Debit"
    )

    return render_template(
        "transactions.html",
        username=session["user"],
        transactions=filtered_transactions,
        total_credit=total_credit,
        total_debit=total_debit,
        search=search,
        selected_type=transaction_type,
        selected_status=status
    )


# --------------------------------
# DOWNLOAD TRANSACTION STATEMENT
# --------------------------------

@app.route("/transactions/download")
def download_transactions():

    if "user" not in session:
        return redirect(url_for("login"))

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Reference",
        "Description",
        "Date",
        "Type",
        "Category",
        "Amount",
        "Status"
    ])

    for transaction in transactions_data:

        writer.writerow([
            transaction["reference"],
            transaction["description"],
            transaction["date"],
            transaction["type"],
            transaction["category"],
            transaction["amount"],
            transaction["status"]
        ])

    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=summit_bank_statement.csv"
        }
    )


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))




# ---------------- CARDS MANAGEMENT ----------------

debit_card_data = {
    "number": "4567  XXXX  XXXX  4521",
    "holder": "RAVI SUBRAMANI",
    "expiry": "08/29"
}

credit_card_data = {
    "number": "5234  XXXX  XXXX  8912",
    "holder": "RAVI SUBRAMANI",
    "expiry": "11/29"
}


@app.route("/cards")
def cards():
    if "user" not in session:
        return redirect(url_for("login"))

    card_status = session.get("card_status", {
        "debit": "Active",
        "credit": "Active"
    })

    debit_card = {
        **debit_card_data,
        "status": card_status["debit"]
    }

    credit_card = {
        **credit_card_data,
        "status": card_status["credit"]
    }

    return render_template(
        "cards.html",
        debit_card=debit_card,
        credit_card=credit_card
    )


@app.route("/toggle-card/<card_type>", methods=["POST"])
def toggle_card(card_type):
    if "user" not in session:
        return redirect(url_for("login"))

    if card_type not in ["debit", "credit"]:
        return redirect(url_for("cards"))

    card_status = session.get("card_status", {
        "debit": "Active",
        "credit": "Active"
    })

    if card_status[card_type] == "Active":
        card_status[card_type] = "Frozen"
    else:
        card_status[card_type] = "Active"

    session["card_status"] = card_status

    return redirect(url_for("cards"))



# ---------------- LOANS MANAGEMENT ----------------

loans_data = [
    {
        "name": "Personal Loan",
        "icon": "👤",
        "loan_id": "SUM-PER-1001",
        "status": "Active",
        "amount": 500000,
        "outstanding": 325000,
        "emi": 12500,
        "interest": 10.5,
        "progress": 35,
        "next_emi": "10 December 2026",
        "tenure": "5 Years"
    },
    {
        "name": "Vehicle Loan",
        "icon": "🚗",
        "loan_id": "SUM-VEH-1002",
        "status": "Active",
        "amount": 800000,
        "outstanding": 480000,
        "emi": 16500,
        "interest": 9.2,
        "progress": 40,
        "next_emi": "15 December 2026",
        "tenure": "5 Years"
    }
]


@app.route("/loans")
def loans():
    if "user" not in session:
        return redirect(url_for("login"))

    loan_summary = {
        "total_amount": sum(loan["amount"] for loan in loans_data),
        "outstanding": sum(loan["outstanding"] for loan in loans_data),
        "monthly_emi": sum(loan["emi"] for loan in loans_data),
        "active_count": len(loans_data)
    }

    return render_template(
        "loans.html",
        username=session["user"],
        loans=loans_data,
        loan_summary=loan_summary
    )


@app.route("/loans/apply", methods=["POST"])
def apply_loan():
    if "user" not in session:
        return redirect(url_for("login"))

    loan_type = request.form.get("loan_type", "").strip()
    amount = request.form.get("amount", "").strip()
    tenure = request.form.get("tenure", "").strip()
    employment = request.form.get("employment", "").strip()

    allowed_types = ["Personal Loan", "Home Loan", "Vehicle Loan"]
    allowed_tenures = ["1", "3", "5", "10", "15", "20"]
    allowed_employment = [
        "Salaried", "Self Employed", "Business Owner"
    ]

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        flash("Please enter a valid loan amount.", "error")
        return redirect(url_for("loans") + "#loan-application")

    if (
        loan_type not in allowed_types
        or tenure not in allowed_tenures
        or employment not in allowed_employment
        or amount < 10000
        or amount > 10000000
    ):
        flash("Please check your loan application details.", "error")
        return redirect(url_for("loans") + "#loan-application")

    application = {
        "reference": "SUM-APP-" + str(uuid.uuid4())[:8].upper(),
        "loan_type": loan_type,
        "amount": amount,
        "tenure": tenure,
        "employment": employment,
        "status": "Submitted"
    }

    session["last_loan_application"] = application

    return render_template(
        "loan_application_success.html",
        application=application,
        username=session["user"]
    )




# --------------------------------
# START FLASK APPLICATION
# --------------------------------

if __name__ == "__main__":
    app.run(debug=True)
