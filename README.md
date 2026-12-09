# InventoryX – Inventory Management System

A Full Stack Inventory Management System built using Python Flask and MySQL to manage products, suppliers, purchases, sales, stock movements, reports, and basic security scanning.

## 🚀 Features

- **Dashboard:** View inventory summary and stock information.
- **Product Management:** Add, update, delete, and search products.
- **Supplier Management:** Manage supplier details.
- **Purchase Management:** Record and manage product purchases.
- **Sales Management:** Manage sales and automatically update stock.
- **Stock Movements:** Track stock IN and OUT activities.
- **Reports:** Generate Sales, Purchase, Stock, and Profit & Loss reports.
- **CSV Export:** Download reports in CSV format.
- **Security Scanner:** Basic SQL Injection, XSS, and oversized input detection.

## 🛠️ Technologies Used

**Backend:** Python, Flask

**Frontend:** HTML, CSS, JavaScript

**Database:** MySQL

**Tools:** VS Code, Git, GitHub, PowerShell

## 📁 Project Structure

```text
InventoryX/
│
├── Backend/
│   ├── app.py
│   ├── database.py
│   ├── dashboard.py
│   ├── products.py
│   ├── suppliers.py
│   ├── purchases.py
│   ├── sales.py
│   ├── stock_movements.py
│   ├── reports.py
│   └── security_scanner.py
│
├── Templates/
├── Static/
├── Database/
├── Reports/
├── Tests/
├── Screenshots/
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sanika213/InventoryX.git
cd InventoryX
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL

- Install and start MySQL.
- Create the database `inventoryx_db`.
- Configure your database credentials in the `.env` file according to the backend database configuration.

### 6. Run the application

```bash
python Backend/app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## 📸 Screenshots

Screenshots of the application are available in the `Screenshots/` folder.

- Dashboard
- Products
- Suppliers
- Purchases
- Sales
- Reports

## 👩‍💻 Developer

**Sanika Nitin Kamble**

- GitHub: https://github.com/Sanika213
- Project: https://github.com/Sanika213/InventoryX

---

⭐ If you find this project useful, consider giving it a star!
