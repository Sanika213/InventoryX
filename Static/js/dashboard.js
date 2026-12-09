
// ======================================
// INVENTORYX DASHBOARD
// ======================================

let overviewChartInstance = null;
let inventoryChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
    loadLowStock();
    loadExpiryAlerts();
});


// ======================================
// LOAD DASHBOARD SUMMARY
// ======================================

async function loadDashboard() {
    try {
        const response = await fetch("/api/dashboard/summary");

        if (!response.ok) {
            throw new Error("Dashboard API failed: " + response.status);
        }

        const result = await response.json();

        if (result.status !== "success") {
            throw new Error(result.message || "Unable to load dashboard");
        }

        const data = result.dashboard;

        setText("totalProducts", data.total_products);
        setText("totalSuppliers", data.total_suppliers);
        setText("availableStock", data.available_stock);
        setText("lowStock", data.low_stock_products);
        setText("totalPurchases", data.total_purchases);
        setText("totalSales", data.total_sales);

        setText(
            "purchaseAmount",
            "Amount: ₹" + Number(data.purchase_amount || 0).toLocaleString("en-IN")
        );

        setText(
            "salesAmount",
            "Amount: ₹" + Number(data.sales_amount || 0).toLocaleString("en-IN")
        );

        showLowStockNotification(result.low_stock_alert);

        if (typeof Chart !== "undefined") {
            createOverviewChart(data);
            createInventoryChart(data);
        }

    } catch (error) {
        console.error("Dashboard Error:", error);
    }
}


// ======================================
// LOW STOCK NOTIFICATION
// ======================================

function showLowStockNotification(alert) {

    let notification = document.getElementById("lowStockNotification");

    if (!notification) {
        notification = document.createElement("div");
        notification.id = "lowStockNotification";

        const dashboardHeading = document.querySelector("h1");

        if (dashboardHeading) {
            dashboardHeading.insertAdjacentElement(
                "afterend",
                notification
            );
        } else {
            document.body.prepend(notification);
        }
    }

    if (!alert) {
        notification.style.display = "none";
        return;
    }

    const isWarning = alert.status === "warning";

    notification.style.display = "block";
    notification.style.padding = "15px 20px";
    notification.style.margin = "15px 0";
    notification.style.borderRadius = "10px";
    notification.style.fontWeight = "600";

    if (isWarning) {
        notification.style.backgroundColor = "#fff3cd";
        notification.style.color = "#856404";
        notification.style.border = "1px solid #ffe69c";
        notification.textContent = "⚠️ " + alert.message;
    } else {
        notification.style.backgroundColor = "#d1e7dd";
        notification.style.color = "#0f5132";
        notification.style.border = "1px solid #a3cfbb";
        notification.textContent = "✓ " + alert.message;
    }
}


// ======================================
// SAFE TEXT UPDATE
// ======================================

function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value ?? 0;
    }
}


// ======================================
// SALES AND PURCHASE BAR CHART
// ======================================

function createOverviewChart(data) {
    const canvas = document.getElementById("overviewChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (overviewChartInstance) {
        overviewChartInstance.destroy();
    }

    overviewChartInstance = new Chart(canvas, {
        type: "bar",

        data: {
            labels: ["Purchases", "Sales"],

            datasets: [{
                label: "Amount (₹)",
                data: [
                    Number(data.purchase_amount) || 0,
                    Number(data.sales_amount) || 0
                ],
                backgroundColor: ["#7055d8", "#25a56a"],
                borderRadius: 8,
                borderSkipped: false,
                barThickness: 65
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value =>
                            "₹" + Number(value).toLocaleString("en-IN")
                    }
                },

                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}


// ======================================
// INVENTORY DOUGHNUT CHART
// ======================================

function createInventoryChart(data) {
    const canvas = document.getElementById("inventoryChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (inventoryChartInstance) {
        inventoryChartInstance.destroy();
    }

    inventoryChartInstance = new Chart(canvas, {
        type: "doughnut",

        data: {
            labels: [
                "Available Stock",
                "Low Stock Products"
            ],

            datasets: [{
                data: [
                    Number(data.available_stock) || 0,
                    Number(data.low_stock_products) || 0
                ],
                backgroundColor: ["#7055d8", "#f0a13a"],
                hoverOffset: 10,
                borderWidth: 0
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "65%",

            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        pointStyle: "circle"
                    }
                }
            }
        }
    });
}


// ======================================
// LOAD LOW STOCK PRODUCTS
// ======================================

async function loadLowStock() {
    const container = document.getElementById("lowStockList");

    if (!container) return;

    try {
        const response = await fetch("/api/products/low-stock");

        if (!response.ok) {
            throw new Error("Low stock API failed: " + response.status);
        }

        const result = await response.json();

        if (result.status !== "success") {
            throw new Error(result.message || "Unable to load low stock");
        }

        const products =
            result.products ||
            result.low_stock_products ||
            [];

        if (products.length === 0) {
            container.innerHTML =
                "<p class='loading'>✓ All products have sufficient stock.</p>";
            return;
        }

        let html = `
            <table class="stock-table">
                <thead>
                    <tr>
                        <th>Product Name</th>
                        <th>Available Quantity</th>
                        <th>Minimum Stock</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
        `;

        products.forEach(product => {
            html += `
                <tr>
                    <td>${escapeHTML(product.product_name)}</td>
                    <td>${escapeHTML(product.quantity)}</td>
                    <td>${escapeHTML(product.minimum_stock)}</td>
                    <td>
                        <span class="stock-status">⚠ Low Stock</span>
                    </td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        container.innerHTML = html;

    } catch (error) {
        console.error("Low Stock Error:", error);

        container.innerHTML =
            "<p class='loading'>Unable to load stock alerts.</p>";
    }
}


// ======================================
// AUTOMATIC EXPIRY NOTIFICATION
// ======================================

function showExpiryNotification(expired, expiringSoon, safe, total) {

    const notification = document.getElementById("expiryNotification");

    if (!notification) return;

    notification.style.display = "block";
    notification.style.padding = "16px 20px";
    notification.style.margin = "20px 0";
    notification.style.borderRadius = "10px";
    notification.style.fontWeight = "600";
    notification.style.border = "1px solid transparent";

    if (total === 0) {

        notification.style.backgroundColor = "#e5efff";
        notification.style.color = "#285c9e";
        notification.style.borderColor = "#b8d4fa";

        notification.textContent =
            "ℹ️ No expiry dates available. Add expiry dates to purchase records to receive automatic expiry alerts.";

    } else if (expired > 0) {

        notification.style.backgroundColor = "#fde8e8";
        notification.style.color = "#b42332";
        notification.style.borderColor = "#f5b5bb";

        notification.textContent =
            "🚨 ALERT! " + expired +
            " purchase batch(es) have expired. Please check these products immediately.";

    } else if (expiringSoon > 0) {

        notification.style.backgroundColor = "#fff0df";
        notification.style.color = "#b76b13";
        notification.style.borderColor = "#f5d2a5";

        notification.textContent =
            "⚠️ WARNING! " + expiringSoon +
            " purchase batch(es) will expire within 30 days. Please take necessary action.";

    } else {

        notification.style.backgroundColor = "#e2f8ed";
        notification.style.color = "#18794e";
        notification.style.borderColor = "#a9dfc2";

        notification.textContent =
            "✓ All recorded purchase batches are safe. No expiry alerts at this time.";
    }
}


// ======================================
// LOAD EXPIRY ALERTS
// ======================================

async function loadExpiryAlerts() {

    const summaryContainer = document.getElementById("expirySummary");
    const listContainer = document.getElementById("expiryAlertList");

    if (!summaryContainer || !listContainer) return;

    try {
        const response = await fetch("/api/purchases/expiry-alerts");

        if (!response.ok) {
            throw new Error("Expiry API failed: " + response.status);
        }

        const result = await response.json();

        if (result.status !== "success") {
            throw new Error(result.message || "Unable to load expiry alerts");
        }

        const alerts = result.expiry_alerts || [];

        let expiredCount = 0;
        let expiringSoonCount = 0;
        let safeCount = 0;

        alerts.forEach(item => {
            if (item.expiry_status === "Expired") {
                expiredCount++;
            } else if (item.expiry_status === "Expiring Soon") {
                expiringSoonCount++;
            } else {
                safeCount++;
            }
        });

        // AUTOMATIC NOTIFICATION
        showExpiryNotification(
            expiredCount,
            expiringSoonCount,
            safeCount,
            alerts.length
        );

        // SUMMARY CARDS
        summaryContainer.innerHTML = `
            <div class="stats-grid">

                <div class="stat-card">
                    <div class="stat-icon expiry-expired">⚠</div>
                    <p>Expired Products</p>
                    <h2>${expiredCount}</h2>
                </div>

                <div class="stat-card">
                    <div class="stat-icon expiry-soon">◷</div>
                    <p>Expiring Soon</p>
                    <h2>${expiringSoonCount}</h2>
                    <small>Within 30 days</small>
                </div>

                <div class="stat-card">
                    <div class="stat-icon expiry-safe">✓</div>
                    <p>Safe Products</p>
                    <h2>${safeCount}</h2>
                </div>

            </div>
        `;

        // EMPTY STATE
        if (alerts.length === 0) {
            listContainer.innerHTML =
                "<p class='loading'>No expiry dates available.</p>";
            return;
        }

        // EXPIRY TABLE
        let html = `
            <table class="stock-table">
                <thead>
                    <tr>
                        <th>Product Name</th>
                        <th>Supplier</th>
                        <th>Quantity</th>
                        <th>Expiry Date</th>
                        <th>Days Remaining</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
        `;

        alerts.forEach(item => {

            let statusClass = "expiry-safe";

            if (item.expiry_status === "Expired") {
                statusClass = "expiry-expired";
            } else if (item.expiry_status === "Expiring Soon") {
                statusClass = "expiry-soon";
            }

            const expiryDate = item.expiry_date
                ? new Date(item.expiry_date).toLocaleDateString("en-IN")
                : "-";

            let remainingText = "-";

            if (item.days_remaining < 0) {
                remainingText = Math.abs(item.days_remaining) + " days ago";
            } else if (item.days_remaining === 0) {
                remainingText = "Today";
            } else {
                remainingText = item.days_remaining + " days";
            }

            html += `
                <tr>
                    <td>${escapeHTML(item.product_name)}</td>
                    <td>${escapeHTML(item.supplier_name)}</td>
                    <td>${escapeHTML(item.quantity)}</td>
                    <td>${escapeHTML(expiryDate)}</td>
                    <td>${escapeHTML(remainingText)}</td>
                    <td>
                        <span class="${statusClass}">
                            ${escapeHTML(item.expiry_status)}
                        </span>
                    </td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        listContainer.innerHTML = html;

    } catch (error) {
        console.error("Expiry Alerts Error:", error);

        const notification = document.getElementById("expiryNotification");

        if (notification) {
            notification.style.display = "block";
            notification.style.backgroundColor = "#fde8e8";
            notification.style.color = "#b42332";
            notification.style.padding = "15px";
            notification.style.borderRadius = "10px";
            notification.textContent =
                "Unable to load automatic expiry notifications.";
        }

        summaryContainer.innerHTML =
            "<p class='loading'>Unable to load expiry summary.</p>";

        listContainer.innerHTML =
            "<p class='loading'>Unable to load expiry details.</p>";
    }
}


// ======================================
// SAFE HTML TEXT
// ======================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}
