# Personal Expense Tracker

A Flask-based web application that helps users manage their personal expenses, set monthly budgets, and analyze spending trends.  
Includes user authentication, expense filtering, PDF export, and budget tracking with alerts.

---

## Features
- **User Authentication** – Secure registration and login system.
- **Add, Edit, Delete Expenses** – Manage transactions easily.
- **Monthly Budget Setup** – Define budgets and track remaining amounts.
- **View by Month/Category** – Filter expenses for better insights.
- **Export to PDF** – Save filtered or full expense reports.
- **Budget Warnings** – Alerts for low remaining budget.
- **Budget History** – View and download past budget records.

---

## Technologies Used
- **Python 3**
- **Flask**
- **HTML, CSS (Bootstrap)**
- **CSV file storage**
- **ReportLab** (for PDF export)

---

## How to Run

1. Clone this repository:
   ```bash
   git clone https://github.com/YourUsername/Personal-Expense-Tracker.git
   cd Personal-Expense-Tracker
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate   # On macOS/Linux
   venv\Scripts\activate    # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Flask app:
   ```bash
   python app.py
   ```

5. Open in your browser:
   ```
   http://127.0.0.1:5000/
   ```

---

## Project Structure
```
Personal-Expense-Tracker/
│
├── modules/
│   ├── auth.py       # Authentication logic
│   ├── expense.py    # Expense management logic
│   ├── budget.py     # Budget handling logic
│
├── templates/        # HTML templates (Flask Jinja2)
├── static/           # CSS, JS, and images
├── users.csv         # Stores registered users
├── expenses.csv      # Stores expense records
├── requirements.txt  # Python dependencies
├── app.py            # Main Flask application
└── README.md
```

---

## Screenshots

## Login
| ![Login](Screenshots_of_app/login.png) 
---------------------------------------------
## Register
| ![Login](Screenshots_of_app/Register.png) 
---------------------------------------------
## Dashboard
| ![Login](Screenshots_of_app/Dashboard.png) 
---------------------------------------------
## Set budget 
| ![Login](Screenshots_of_app/Settingbudget.png) 
---------------------------------------------
## Add Expense
| ![Login](Screenshots_of_app/AddExpenses.png) 
---------------------------------------------
## Added Expenses
| ![Login](Screenshots_of_app/YourExpense.png) 
---------------------------------------------
## Edit Expense
| ![Login](Screenshots_of_app/EditExpense.png) 
---------------------------------------------
## Budget Status
| ![Login](Screenshots_of_app/BudgetStatus.png) 
---------------------------------------------
## Budget Report
| ![Login](Screenshots_of_app/AllBudgets.png) 
---------------------------------------------
---

## Future Improvements
- Add graphs and charts for expense visualization.
- Migrate from CSV to a database (SQLite/PostgreSQL).
- Add multi-user role support (e.g., admin).
- Deploy online (Heroku, Render, or Railway).

---

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
s
