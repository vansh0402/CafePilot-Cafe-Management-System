# ☕ CafePilot – Cafe Management System

**CafePilot** is a Python-based Cafe Management System developed using Streamlit and MySQL to simplify and manage day-to-day cafe operations. The application provides a centralized platform for managing customers, menu items, orders, payments, customer advances, outstanding credit (Udhar), and operational expenses.

It also features an interactive analytics dashboard that helps monitor business performance, track sales, analyze expenses, and understand customer payment balances.

---

## 🚀 Key Features

### 1. 📊 Interactive Dashboard
- Track total sales, orders, payments received, and expenses.
- Monitor pending customer credit (Udhar) and advance balances.
- Calculate net business performance after expenses.
- Identify top-selling dishes across different time periods.
- Analyze monthly Veg vs Non-Veg sales and order distribution.

### 2. 👥 Customer Management
- Add and manage customer records.
- Search customers using their name and phone number.
- View individual customer order histories.
- Track customer advance payments and outstanding balances.

### 3. 🍽️ Menu Management
- Add and manage food items.
- Maintain dish pricing.
- Categorize menu items as Veg or Non-Veg.
- Manage menu information for order processing.

### 4. 🧾 Order Management
- Create and manage customer orders.
- Support Dine-In, Takeaway, and Delivery orders.
- Automatically calculate order amounts using menu prices.
- Apply discounts and additional charges.
- Maintain individual order records.

### 5. 💰 Payment & Udhar Management
- Record customer payments and advance deposits.
- Track outstanding customer balances.
- Automatically utilize available advance balances against orders.
- Maintain payment records and customer financial histories.

### 6. 💸 Expense Management
- Record daily operational expenses.
- Track expense descriptions, rates, and quantities.
- Calculate total expenses automatically.
- Maintain expense and payment details.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development and business logic |
| Streamlit | Interactive web application interface |
| MySQL | Relational database management |
| Pandas | Data manipulation and analysis |
| SQL | Database queries and operations |
| Git & GitHub | Version control and project management |

---

## 🗄️ Database Management

CafePilot uses MySQL to store and manage operational data.

The application works with database entities covering:

- Customers
- Dishes / Menu Items
- Orders
- Payments
- Advance Payments
- Payment Allocations
- Expenses

These entities support customer management, order processing, payment tracking, and financial calculations.

---

## ⚙️ Installation & Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10+
- MySQL Server
- Git

### Step 1: Clone the Repository

```bash
git clone <https://github.com/vansh0402/CafePilot-Cafe-Management-System>
```

```bash
cd CafePilot
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**
```bash
.venv\Scripts\activate
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file using the provided example:

```bash
copy .env.example .env
```

Configure your MySQL connection details in the `.env` file.

### Step 5: Database Configuration

- Create a MySQL database named `cafepilot`.
- Configure the required application tables.
- Ensure your database credentials are correctly configured.

**Note:** Database schema files and Google service account credentials are maintained separately and are not included in this repository.

### Step 6: Run the Application

```bash
streamlit run App.py
```

The application will open in your default web browser.

---

## 📁 Project Structure

```text
CafePilot/
│
├── App.py
├── Database.py
├── customer.py
├── dishes.py
├── orders/
├── payments.py
├── expense.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Note: The structure above represents the main application components. Adjust it if your repository contains additional modules or folders.*

---

## 🔒 Security & Configuration

- Database credentials are stored in environment variables.
- `.env` files are excluded from version control.
- Google service account credentials are maintained locally.
- Sensitive configuration files are not committed to GitHub.

---

## 🔮 Future Improvements

- Automated weekly data backups to Google Sheets.
- Advanced sales and revenue analytics.
- Customer loyalty and reward management.
- Improved reporting and business intelligence features.
- Enhanced dashboard visualizations.

---

## 👨‍💻 Developer

**Vansh Rajpal**

B.Tech – Computer Science & Engineering

GitHub: [vansh0402](https://github.com/vansh0402)

---

⭐ If you find this project interesting, consider giving the repository a star!
