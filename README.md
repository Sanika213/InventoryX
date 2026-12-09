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

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- Git and GitHub

## 📸 Project Screenshots

### 1. Dashboard
![Dashboard](Screenshots/dashboard.png)

### 2. Products Management
![Products](Screenshots/products.png)

### 3. Suppliers Management
![Suppliers](Screenshots/supplier.png)

### 4. Purchases Management
![Purchases](Screenshots/purchases.png)

### 5. Sales Management
![Sales](Screenshots/sales.png)

### 6. Reports
![Reports](Screenshots/reports.png)

### 7. Stock Movements
![Stock Movements](Screenshots/stock_movements.png)

### 8. Security Scanner
![Security Scanner](Screenshots/security_scanner.png)

## 📁 Project Structure

```text
InventoryX/
├── Backend/
├── Templates/
├── Static/
├── Database/
├── Reports/
├── Tests/
├── Screenshots/
├── requirements.txt
├── README.md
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
- Configure database credentials in your `.env` file according to the backend configuration.

### 6. Run the application

```bash
python Backend/app.py
```

Open in your browser:

```text
http://127.0.0.1:5000
```

## 👩‍💻 Developer

**Sanika Nitin Kamble**

- GitHub: [Sanika213](https://github.com/Sanika213)
- Project Repository: [InventoryX](https://github.com/Sanika213/InventoryX)

---

⭐ If you find this project useful, consider giving it a star!
