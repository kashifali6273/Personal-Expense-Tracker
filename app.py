# FULL FIXED VERSION OF app.py

from flask import Flask, render_template, request, redirect, session, url_for, flash, send_file
import os, csv
from pathlib import Path
from datetime import datetime
from reportlab.pdfgen import canvas
from fpdf import FPDF
from io import BytesIO

# Flask app
app = Flask(__name__)
app.secret_key = "supersecretkey"

# Paths
DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.csv"
EXPENSES_FILE = DATA_DIR / "expenses.csv"
BUDGETS_FILE = DATA_DIR / "budgets.csv"

# Ensure data folders and files
DATA_DIR.mkdir(exist_ok=True)
for file_path, headers in [
    (USERS_FILE, ["email", "password"]),
    (EXPENSES_FILE, ["email", "date", "category", "amount", "description"]),
    (BUDGETS_FILE, ["email", "month", "year", "budget"])
]:
    if not file_path.exists():
        with open(file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

# Routes
@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].lower()
        password = request.form["password"]
        with open(USERS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                if row["email"] == email:
                    flash("⚠️ User already exists.")
                    return redirect(url_for("register"))
        with open(USERS_FILE, "a", newline="") as f:
            csv.writer(f).writerow([email, password])
        flash("✅ Registration successful.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].lower()
        password = request.form["password"]
        with open(USERS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                if row["email"] == email and row["password"] == password:
                    session["email"] = email
                    flash("✅ Logged in.")
                    return redirect(url_for("dashboard"))
        flash("❌ Invalid credentials.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("✅ Logged out.")
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "email" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", email=session["email"])

@app.route("/add_expense", methods=["GET", "POST"])
def add_expense():
    if "email" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        email = session["email"]
        date_str = request.form["date"]
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            category = request.form["category"]
            amount = float(request.form["amount"])
            description = request.form["description"]
        except:
            flash("❌ Invalid data format.")
            return redirect(url_for("add_expense"))

        # ✅ Check for budget for the selected month and year
        budget_found = False
        if BUDGETS_FILE.exists():
            with open(BUDGETS_FILE, newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if (
                        row["email"] == email
                        and int(row["month"]) == date_obj.month
                        and int(row["year"]) == date_obj.year
                    ):
                        budget_found = True
                        break

        if not budget_found:
            flash("⚠️ No budget set for this month. Please set a budget before adding expenses.")
            return redirect(url_for("set_budget"))

        # Save expense
        file_exists = EXPENSES_FILE.exists()
        with open(EXPENSES_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["email", "date", "category", "amount", "description"])
            writer.writerow([email, date_str, category, amount, description])

        flash("✅ Expense added successfully.")
        return redirect(url_for("dashboard"))

    return render_template("add_expense.html")


@app.route("/view_expenses")
def view_expenses():
    if "email" not in session:
        return redirect(url_for("login"))
    expenses = []
    with open(EXPENSES_FILE, newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if row["email"] == session["email"]:
                row["id"] = i
                expenses.append(row)
    return render_template("view_expenses.html", expenses=expenses)

@app.route("/delete_expense/<int:expense_id>")
def delete_expense(expense_id):
    if "email" not in session:
        return redirect(url_for("login"))

    with open(EXPENSES_FILE, newline="") as f:
        rows = list(csv.DictReader(f))

    # Only delete if this row belongs to the user
    if expense_id >= len(rows) or rows[expense_id]["email"] != session["email"]:
        flash("❌ You are not authorized to delete this expense.")
        return redirect(url_for("view_expenses"))

    # Remove the matching row
    new_rows = [row for i, row in enumerate(rows) if i != expense_id]

    with open(EXPENSES_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["email", "date", "category", "amount", "description"])
        writer.writeheader()
        writer.writerows(new_rows)

    flash("🗑️ Expense deleted.")
    return redirect(url_for("view_expenses"))


@app.route("/edit_expense/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    if "email" not in session:
        return redirect(url_for("login"))

    # Read all rows
    with open(EXPENSES_FILE, newline="") as f:
        rows = list(csv.DictReader(f))

    # Verify the selected row matches the logged-in user's email
    if expense_id >= len(rows) or rows[expense_id]["email"] != session["email"]:
        flash("❌ You are not authorized to edit this expense.")
        return redirect(url_for("view_expenses"))

    if request.method == "POST":
        # Only update if it belongs to the user
        rows[expense_id]["date"] = request.form["date"]
        rows[expense_id]["category"] = request.form["category"]
        rows[expense_id]["amount"] = request.form["amount"]
        rows[expense_id]["description"] = request.form["description"]

        with open(EXPENSES_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["email", "date", "category", "amount", "description"])
            writer.writeheader()
            writer.writerows(rows)

        flash("✅ Expense updated.")
        return redirect(url_for("view_expenses"))

    return render_template("edit_expense.html", expense=rows[expense_id], id=expense_id)

@app.route("/set_budget", methods=["GET", "POST"])
def set_budget():
    if "email" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        try:
            month = int(request.form["month"])
            year = int(request.form["year"])
            amount = float(request.form["budget"])
        except:
            flash("❌ Invalid input.")
            return redirect(url_for("set_budget"))
        email = session["email"]
        updated = False
        rows = []
        with open(BUDGETS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                if row["email"] == email and int(row["month"]) == month and int(row["year"]) == year:
                    row["budget"] = str(amount)
                    updated = True
                rows.append(row)
        if not updated:
            rows.append({"email": email, "month": str(month), "year": str(year), "budget": str(amount)})
        with open(BUDGETS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["email", "month", "year", "budget"])
            writer.writeheader()
            writer.writerows(rows)
        flash("✅ Budget saved.")
        return redirect(url_for("dashboard"))
    return render_template("set_budget.html")

@app.route("/budget_status", methods=["GET", "POST"])
def budget_status():
    if "email" not in session:
        return redirect(url_for("login"))

    status = None

    if request.method == "POST":
        # Read separate month and year
        try:
            month = int(request.form.get("month"))
            year = int(request.form.get("year"))
        except (ValueError, TypeError):
            flash("❌ Invalid input for month or year.")
            return redirect(url_for("budget_status"))

        # Look for matching budget
        budget_amount = None
        with open(BUDGETS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                if row["email"] == session["email"] and int(row["month"]) == month and int(row["year"]) == year:
                    budget_amount = float(row["budget"])
                    break

        if budget_amount is None:
            status = "⚠️ No budget set for this month."
        else:
            spent = 0
            with open(EXPENSES_FILE, newline="") as f:
                for row in csv.DictReader(f):
                    if row["email"] == session["email"]:
                        try:
                            d = datetime.strptime(row["date"], "%Y-%m-%d")
                            if d.month == month and d.year == year:
                                spent += float(row["amount"])
                        except:
                            continue

            remaining = budget_amount - spent
            status = f"📅 {month}/{year}\n💰 Budget: {budget_amount:.2f}\n💸 Spent: {spent:.2f}\n🟢 Remaining: {remaining:.2f}"
            if remaining < 0:
                status += "\n❗ Over Budget!"
            elif remaining < 0.2 * budget_amount:
                status += "\n⚠️ Budget running low!"

            session["budget_status_data"] = {
                "month": month,
                "year": year,
                "budget": budget_amount,
                "spent": spent,
                "remaining": remaining,
            }

    return render_template("budget_status.html", status=status)

@app.route("/export_budget_pdf", methods=["GET"])
def export_budget_pdf():
    if "email" not in session:
        return redirect(url_for("login"))

    email = session["email"]
    data = session.get("budget_status_data")
    if not data:
        flash("❌ No budget status available to export.")
        return redirect(url_for("budget_status"))

    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from flask import send_file

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    text = p.beginText(50, 750)
    text.setFont("Helvetica", 12)

    # Show full email in the PDF
    text.textLine(f"👤 Email: {email}")
    text.textLine(f"📅 Month: {data['month']} / {data['year']}")
    text.textLine(f"💰 Budget: {data['budget']:.2f}")
    text.textLine(f"💸 Spent: {data['spent']:.2f}")
    text.textLine(f"🟢 Remaining: {data['remaining']:.2f}")

    if data["remaining"] < 0:
        text.textLine("❗ Over Budget!")
    elif data["remaining"] < 0.2 * data["budget"]:
        text.textLine("⚠️ Budget running low!")

    p.drawText(text)
    p.showPage()
    p.save()
    buffer.seek(0)

    # Only use the part before '@' in the filename
    safe_email = email.split('@')[0]
    filename = f"{safe_email}_budget_{data['year']}_{data['month']}.pdf"

    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )


@app.route("/export_expenses_pdf")
def export_expenses_pdf():
    if "email" not in session:
        return redirect(url_for("login"))
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Expenses for {session['email']}", ln=True, align="C")
    total = 0
    with open(EXPENSES_FILE, newline="") as f:
        for row in csv.DictReader(f):
            if row["email"] == session["email"]:
                line = f"{row['date']} | {row['category']} | {row['amount']} | {row['description']}"
                pdf.cell(200, 10, txt=line, ln=True)
                total += float(row["amount"])
    pdf.ln(5)
    pdf.cell(200, 10, txt=f"Total Spent: {total:.2f}", ln=True)
    buffer = BytesIO(pdf.output(dest="S").encode("latin1"))
    return send_file(buffer, as_attachment=True, download_name="expenses_report.pdf", mimetype="application/pdf")
@app.route("/all_budgets")
def all_budgets():
    if "email" not in session:
        return redirect(url_for("login"))

    budgets = []
    total_spent = 0.0

    # Load all expenses for the user
    expenses = []
    with open(EXPENSES_FILE, newline="") as ef:
        for row in csv.DictReader(ef):
            if row["email"] == session["email"]:
                expenses.append(row)

    # Load all budgets
    with open(BUDGETS_FILE, newline="") as bf:
        for row in csv.DictReader(bf):
            if row["email"] == session["email"]:
                # Sum matching expenses
                month_expenses = [
                    float(e["amount"]) for e in expenses
                    if e["date"].startswith(f"{row['year']}-{int(row['month']):02d}")
                ]
                spent = sum(month_expenses)
                budget = float(row["budget"])
                remaining = budget - spent

                row["spent"] = spent
                row["remaining"] = remaining
                row["overspent"] = remaining < 0
                budgets.append(row)
                total_spent += spent

    budgets.sort(key=lambda x: (int(x["year"]), int(x["month"])))
    session["all_budget_data"] = budgets
    session["all_budget_total_spent"] = total_spent

    return render_template("all_budgets.html", budgets=budgets, total_spent=total_spent)


@app.route("/export_all_budgets_pdf")
def export_all_budgets_pdf():
    if "email" not in session:
        return redirect(url_for("login"))

    budgets = session.get("all_budget_data")
    total_spent = session.get("all_budget_total_spent", 0.0)

    if not budgets:
        flash("❌ No budget data to export.")
        return redirect(url_for("all_budgets"))

    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from flask import send_file

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    text = p.beginText(50, 750)
    text.setFont("Helvetica", 12)

    text.textLine(f"📧 Email: {session['email']}")
    text.textLine("📅 All Monthly Budgets:\n")

    for b in budgets:
        budget = float(b["budget"])
        spent = float(b["spent"])
        remaining = float(b["remaining"])
        status = "Over Budget ❗" if b["overspent"] else "Within Budget ✅"

        text.textLine(
            f"{b['month']}/{b['year']} - Budget: ${budget:.2f}, "
            f"Spent: ${spent:.2f}, Remaining: ${remaining:.2f}, Status: {status}"
        )

    text.textLine("\n🧾 Total Spent Across All Months: $" + f"{total_spent:.2f}")

    p.drawText(text)
    p.showPage()
    p.save()
    buffer.seek(0)

    safe_email = session["email"].replace("@", "_at_").replace(".", "_")
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{safe_email}_all_budgets.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)
