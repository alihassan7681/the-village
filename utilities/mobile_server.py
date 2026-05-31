# utilities/mobile_server.py

import json
import socket
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from database.db import DB
from PyQt5.QtCore import QObject, pyqtSignal

PORT = 8080
server_instance = None
server_thread = None


class OrderSignalBridge(QObject):
    """Thread-safe bridge: emits a Qt signal from the HTTP thread to the main GUI thread."""
    new_order = pyqtSignal(dict)   # payload: {id, customer, total, items_count}


# Module-level singleton — created once by main.py
_signal_bridge = None


def get_signal_bridge():
    """Return (or lazily create) the global signal bridge."""
    global _signal_bridge
    if _signal_bridge is None:
        _signal_bridge = OrderSignalBridge()
    return _signal_bridge


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


# Gorgeous, premium responsive mobile web application for menu browsing and self-ordering
MOBILE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>The Village — Mobile Ordering</title>
    <!-- Google Fonts for premium typography -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #09090b;
            --card-color: #18181b;
            --accent-color: #ffffff;
            --text-color: #f4f4f5;
            --subtext-color: #a1a1aa;
            --border-color: #27272a;
            --success-color: #22c55e;
            --warning-color: #eab308;
            --danger-color: #ef4444;
            --font-family: 'Outfit', sans-serif;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            -webkit-tap-highlight-color: transparent;
        }

        body {
            background-color: var(--bg-color);
            color: var(--text-color);
            font-family: var(--font-family);
            padding-bottom: 90px;
            overflow-x: hidden;
        }

        /* Header */
        header {
            background: linear-gradient(180deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0) 100%);
            padding: 24px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border-color);
        }

        .brand h1 {
            font-size: 22px;
            font-weight: 700;
            letter-spacing: -0.5px;
            color: var(--accent-color);
        }

        .brand p {
            font-size: 12px;
            color: var(--subtext-color);
            margin-top: 2px;
        }

        .live-badge {
            background-color: rgba(34, 197, 94, 0.1);
            color: var(--success-color);
            border: 1px solid rgba(34, 197, 94, 0.3);
            padding: 4px 8px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .live-dot {
            width: 6px;
            height: 6px;
            background-color: var(--success-color);
            border-radius: 50%;
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0% { transform: scale(0.95); opacity: 0.5; }
            50% { transform: scale(1.2); opacity: 1; }
            100% { transform: scale(0.95); opacity: 0.5; }
        }

        /* Search & Filter */
        .search-container {
            padding: 16px 20px 8px 20px;
        }

        .search-bar {
            width: 100%;
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            color: var(--text-color);
            font-family: var(--font-family);
            font-size: 15px;
            padding: 14px 16px;
            border-radius: 12px;
            outline: none;
            transition: border-color 0.3s;
        }

        .search-bar:focus {
            border-color: var(--accent-color);
        }

        .categories-container {
            display: flex;
            overflow-x: auto;
            padding: 12px 20px;
            gap: 8px;
            scroll-behavior: smooth;
        }

        .categories-container::-webkit-scrollbar {
            display: none;
        }

        .category-tab {
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            color: var(--subtext-color);
            padding: 10px 18px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
            white-space: nowrap;
            cursor: pointer;
            transition: all 0.2s;
        }

        .category-tab.active {
            background-color: var(--accent-color);
            color: var(--bg-color);
            border-color: var(--accent-color);
        }

        /* Menu Grid */
        .menu-section {
            padding: 0 20px;
            margin-top: 10px;
        }

        .menu-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 16px;
        }

        .item-card {
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: border-color 0.2s;
            position: relative;
        }

        .item-card.low-stock {
            border-color: rgba(239, 68, 68, 0.4);
        }

        .item-info {
            flex: 1;
            padding-right: 12px;
        }

        .item-category {
            font-size: 10px;
            font-weight: 700;
            color: var(--subtext-color);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .item-name {
            font-size: 16px;
            font-weight: 600;
            margin: 4px 0;
            color: var(--text-color);
        }

        .item-desc {
            font-size: 12px;
            color: var(--subtext-color);
            margin-bottom: 8px;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .item-price {
            font-size: 16px;
            font-weight: 700;
            color: var(--text-color);
        }

        .item-stock {
            font-size: 10px;
            font-weight: 600;
            margin-left: 8px;
        }

        .item-action {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 6px;
        }

        .item-emoji {
            font-size: 32px;
            margin-bottom: 6px;
            filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
        }

        .btn-add {
            background-color: var(--accent-color);
            color: var(--bg-color);
            border: none;
            width: 38px;
            height: 38px;
            border-radius: 12px;
            font-size: 20px;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(255,255,255,0.15);
            transition: transform 0.1s;
        }

        .btn-add:active {
            transform: scale(0.9);
        }

        .btn-add.disabled {
            background-color: var(--border-color);
            color: var(--subtext-color);
            box-shadow: none;
            cursor: not-allowed;
        }

        /* Floating Cart Bar */
        .cart-bar {
            position: fixed;
            bottom: 20px;
            left: 20px;
            right: 20px;
            background-color: var(--accent-color);
            color: var(--bg-color);
            padding: 16px 20px;
            border-radius: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            z-index: 100;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            transform: translateY(120%);
        }

        .cart-bar.visible {
            transform: translateY(0);
        }

        .cart-bar-info {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .cart-count {
            background-color: var(--bg-color);
            color: var(--text-color);
            width: 24px;
            height: 24px;
            border-radius: 50%;
            font-size: 12px;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .cart-bar-label {
            font-weight: 600;
            font-size: 15px;
        }

        .cart-bar-total {
            font-weight: 700;
            font-size: 16px;
        }

        /* Cart Drawer Modal */
        .modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: rgba(0,0,0,0.85);
            z-index: 1000;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s;
            backdrop-filter: blur(4px);
        }

        .modal-overlay.visible {
            opacity: 1;
            visibility: visible;
        }

        .drawer {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background-color: #0c0c0e;
            border-top: 1px solid var(--border-color);
            border-top-left-radius: 24px;
            border-top-right-radius: 24px;
            padding: 24px 20px;
            max-height: 85vh;
            transform: translateY(100%);
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            flex-direction: column;
        }

        .drawer.visible {
            transform: translateY(0);
        }

        .drawer-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }

        .drawer-header h2 {
            font-size: 18px;
            font-weight: 700;
        }

        .btn-close {
            background: none;
            border: none;
            color: var(--subtext-color);
            font-size: 24px;
            cursor: pointer;
        }

        .drawer-content {
            overflow-y: auto;
            flex: 1;
            margin-bottom: 20px;
        }

        .cart-items-list {
            display: flex;
            flex-direction: column;
            gap: 16px;
        }

        .cart-item-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }

        .cart-item-details {
            flex: 1;
        }

        .cart-item-name {
            font-size: 15px;
            font-weight: 600;
        }

        .cart-item-price {
            font-size: 13px;
            color: var(--subtext-color);
            margin-top: 2px;
        }

        .cart-item-controls {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .qty-btn {
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            color: var(--text-color);
            width: 32px;
            height: 32px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
        }

        .qty-btn:active {
            background-color: var(--border-color);
        }

        .cart-item-qty {
            font-size: 14px;
            font-weight: 700;
            min-width: 16px;
            text-align: center;
        }

        /* Forms */
        .order-form {
            display: flex;
            flex-direction: column;
            gap: 12px;
            margin-top: 16px;
            border-top: 1px solid var(--border-color);
            padding-top: 16px;
        }

        .form-group {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .form-group label {
            font-size: 11px;
            font-weight: 600;
            color: var(--subtext-color);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .form-input {
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            color: var(--text-color);
            font-family: var(--font-family);
            font-size: 14px;
            padding: 10px 12px;
            border-radius: 8px;
            outline: none;
        }

        .form-input:focus {
            border-color: var(--accent-color);
        }

        .drawer-footer {
            border-top: 1px solid var(--border-color);
            padding-top: 16px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .summary-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
            color: var(--subtext-color);
        }

        .summary-row.grand-total {
            color: var(--text-color);
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .btn-submit {
            background-color: var(--success-color);
            color: white;
            border: none;
            width: 100%;
            padding: 14px;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 700;
            cursor: pointer;
            box-shadow: 0 4px 16px rgba(34,197,94,0.25);
            transition: all 0.2s;
        }

        .btn-submit:active {
            transform: scale(0.98);
        }

        /* Success Overlay */
        .success-overlay {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: var(--bg-color);
            z-index: 2000;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            opacity: 0;
            visibility: hidden;
            transition: all 0.4s;
        }

        .success-overlay.visible {
            opacity: 1;
            visibility: visible;
        }

        /* Checkmark Animation */
        .checkmark-circle {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            background-color: rgba(34,197,94,0.1);
            border: 3px solid var(--success-color);
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 24px;
            animation: bounceIn 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
        }

        .checkmark-icon {
            font-size: 48px;
            color: var(--success-color);
        }

        @keyframes bounceIn {
            0% { transform: scale(0.3); opacity: 0; }
            50% { transform: scale(1.05); opacity: 0.8; }
            70% { transform: scale(0.9); opacity: 0.9; }
            100% { transform: scale(1); opacity: 1; }
        }

        .success-overlay h2 {
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .success-overlay p {
            font-size: 14px;
            color: var(--subtext-color);
            margin-bottom: 30px;
            text-align: center;
            padding: 0 40px;
        }

        .btn-done {
            background-color: var(--accent-color);
            color: var(--bg-color);
            border: none;
            padding: 12px 30px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: 700;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(255,255,255,0.1);
        }
    </style>
</head>
<body>

    <header>
        <div class="brand">
            <h1>The Village</h1>
            <p>Digital Self-Ordering Portal</p>
        </div>
        <div class="live-badge">
            <div class="live-dot"></div>
            Live Menu
        </div>
    </header>

    <div class="search-container">
        <input type="text" id="searchInput" class="search-bar" placeholder="Search delicious dishes..." oninput="filterMenu()">
    </div>

    <div class="categories-container" id="categoryTabs">
        <div class="category-tab active" onclick="selectCategory('All')">All Items</div>
    </div>

    <div class="menu-section">
        <div class="menu-grid" id="menuGrid">
            <!-- Items loaded dynamically -->
        </div>
    </div>

    <!-- Floating Cart Bar -->
    <div class="cart-bar" id="cartBar" onclick="openCart()">
        <div class="cart-bar-info">
            <div class="cart-count" id="cartCount">0</div>
            <div class="cart-bar-label">View Cart</div>
        </div>
        <div class="cart-bar-total" id="cartBarTotal">Rs 0</div>
    </div>

    <!-- Cart Drawer Modal -->
    <div class="modal-overlay" id="modalOverlay">
        <div class="drawer" id="cartDrawer">
            <div class="drawer-header">
                <h2>Your Order Details</h2>
                <button class="btn-close" onclick="closeCart()">&times;</button>
            </div>

            <div class="drawer-content">
                <div class="cart-items-list" id="cartItemsList">
                    <!-- Cart items row dynamic -->
                </div>

                <div class="order-form">
                    <div class="form-group">
                        <label for="custName">Your Name / Table Number</label>
                        <input type="text" id="custName" class="form-input" placeholder="e.g., Table 4 or Ali Khan" required>
                    </div>
                    <div class="form-group">
                        <label for="orderNote">Special Instructions</label>
                        <input type="text" id="orderNote" class="form-input" placeholder="e.g., Make it extra spicy / No onions">
                    </div>
                </div>
            </div>

            <div class="drawer-footer">
                <div class="summary-row">
                    <span>Discount</span>
                    <span id="drawerDiscount">Rs 0</span>
                </div>
                <div class="summary-row grand-total">
                    <span>Total Amount</span>
                    <span id="drawerTotal">Rs 0</span>
                </div>
                <button class="btn-submit" onclick="submitOrder()">Place Order Instantly</button>
            </div>
        </div>
    </div>

    <!-- Success Confirmation Overlay -->
    <div class="success-overlay" id="successOverlay">
        <div class="checkmark-circle">
            <span class="checkmark-icon">✓</span>
        </div>
        <h2>Order Placed!</h2>
        <p id="successMessage">Your order has been sent directly to the kitchen. Please relax while we prepare your meal.</p>
        <button class="btn-done" onclick="resetApp()">Order Something Else</button>
    </div>

    <script>
        let fullMenu = [];
        let activeCategory = 'All';
        let cart = [];

        // Fetch category food emojis dynamically
        const emojis = {
            "Main Course": "🍲",
            "Rice": "🍚",
            "BBQ": "🍢",
            "Bread": "🫓",
            "Drinks": "🥤",
            "Dessert": "🍧",
            "Soup": "🥣",
            "Appetizers": "🥗"
        };

        // Fetch Live Menu
        async function fetchMenu() {
            try {
                const res = await fetch('/api/menu');
                fullMenu = await res.json();
                
                // Populate categories tabs
                const categories = ['All', ...new Set(fullMenu.map(i => i.category))];
                const tabContainer = document.getElementById('categoryTabs');
                tabContainer.innerHTML = '';
                categories.forEach(cat => {
                    const tab = document.createElement('div');
                    tab.className = `category-tab ${cat === activeCategory ? 'active' : ''}`;
                    tab.innerText = cat;
                    tab.onclick = () => selectCategory(cat);
                    tabContainer.appendChild(tab);
                });

                renderMenu();
            } catch (err) {
                console.error("Error fetching menu data", err);
            }
        }

        function selectCategory(cat) {
            activeCategory = cat;
            document.querySelectorAll('.category-tab').forEach(tab => {
                tab.classList.toggle('active', tab.innerText === cat);
            });
            renderMenu();
        }

        function renderMenu() {
            const grid = document.getElementById('menuGrid');
            grid.innerHTML = '';

            const search = document.getElementById('searchInput').value.toLowerCase();
            const filtered = fullMenu.filter(item => {
                const matchesCat = activeCategory === 'All' || item.category === activeCategory;
                const matchesSearch = item.name.toLowerCase().includes(search) || item.category.toLowerCase().includes(search);
                return matchesCat && matchesSearch;
            });

            if (filtered.length === 0) {
                grid.innerHTML = `<div style="text-align: center; color: var(--subtext-color); padding: 40px; font-size: 14px;">No items match your search.</div>`;
                return;
            }

            filtered.forEach(item => {
                const isOutOfStock = item.stock <= 0;
                const isLowStock = item.stock < 10 && item.stock > 0;
                const emoji = emojis[item.category] || "🍽️";

                const card = document.createElement('div');
                card.className = `item-card ${isLowStock ? 'low-stock' : ''}`;
                card.innerHTML = `
                    <div class="item-info">
                        <span class="item-category">${item.category}</span>
                        <h3 class="item-name">${item.name}</h3>
                        <p class="item-desc">${item.description || 'Delicious freshly-cooked premium restaurant delicacy.'}</p>
                        <div>
                            <span class="item-price">Rs ${item.price.toLocaleString()}</span>
                            ${isOutOfStock ? 
                                '<span class="item-stock" style="color: var(--danger-color)">SOLD OUT</span>' : 
                                isLowStock ? `<span class="item-stock" style="color: var(--warning-color)">Only ${item.stock} left</span>` : ''
                            }
                        </div>
                    </div>
                    <div class="item-action">
                        <div class="item-emoji">${emoji}</div>
                        <button class="btn-add ${isOutOfStock ? 'disabled' : ''}" ${isOutOfStock ? 'disabled' : ''} onclick="addToCart(${item.id})">+</button>
                    </div>
                `;
                grid.appendChild(card);
            });
        }

        function filterMenu() {
            renderMenu();
        }

        // Cart functions
        function addToCart(id) {
            const item = fullMenu.find(i => i.id === id);
            if (!item || item.stock <= 0) return;

            const existing = cart.find(i => i.id === id);
            if (existing) {
                if (existing.qty >= item.stock) {
                    alert("Maximum available stock reached!");
                    return;
                }
                existing.qty++;
            } else {
                cart.push({ id: item.id, name: item.name, price: item.price, qty: 1 });
            }

            updateCartUI();
        }

        function changeQty(id, delta) {
            const item = cart.find(i => i.id === id);
            const menuRecord = fullMenu.find(i => i.id === id);
            if (!item) return;

            item.qty += delta;
            if (item.qty <= 0) {
                cart = cart.filter(i => i.id !== id);
            } else if (item.qty > menuRecord.stock) {
                alert("Maximum available stock reached!");
                item.qty = menuRecord.stock;
            }
            updateCartUI();
        }

        function updateCartUI() {
            const count = cart.reduce((sum, i) => sum + i.qty, 0);
            const total = cart.reduce((sum, i) => sum + (i.price * i.qty), 0);

            // Floating Cart Bar
            const bar = document.getElementById('cartBar');
            document.getElementById('cartCount').innerText = count;
            document.getElementById('cartBarTotal').innerText = `Rs ${total.toLocaleString()}`;
            bar.classList.toggle('visible', count > 0);

            // Drawer content
            document.getElementById('drawerTotal').innerText = `Rs ${total.toLocaleString()}`;
            
            const list = document.getElementById('cartItemsList');
            list.innerHTML = '';

            if (cart.length === 0) {
                list.innerHTML = '<div style="text-align: center; color: var(--subtext-color); padding: 20px;">Your cart is empty. Tap "+" to add food!</div>';
                return;
            }

            cart.forEach(item => {
                const row = document.createElement('div');
                row.className = 'cart-item-row';
                row.innerHTML = `
                    <div class="cart-item-details">
                        <div class="cart-item-name">${item.name}</div>
                        <div class="cart-item-price">Rs ${item.price.toLocaleString()}</div>
                    </div>
                    <div class="cart-item-controls">
                        <button class="qty-btn" onclick="changeQty(${item.id}, -1)">-</button>
                        <span class="cart-item-qty">${item.qty}</span>
                        <button class="qty-btn" onclick="changeQty(${item.id}, 1)">+</button>
                    </div>
                `;
                list.appendChild(row);
            });
        }

        function openCart() {
            document.getElementById('modalOverlay').classList.add('visible');
            document.getElementById('cartDrawer').classList.add('visible');
        }

        function closeCart() {
            document.getElementById('modalOverlay').classList.remove('visible');
            document.getElementById('cartDrawer').classList.remove('visible');
        }

        async function submitOrder() {
            if (cart.length === 0) return;

            const customerName = document.getElementById('custName').value.trim();
            const note = document.getElementById('orderNote').value.trim();

            if (!customerName) {
                alert("Please enter your name or table number to receive your food!");
                document.getElementById('custName').focus();
                return;
            }

            const payload = {
                customer_name: customerName,
                note: note,
                discount: 0,
                waiter: "Mobile Portal",
                items: cart.map(i => ({ id: i.id, name: i.name, price: i.price, qty: i.qty }))
            };

            try {
                const res = await fetch('/api/order', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                if (res.ok) {
                    const data = await res.json();
                    document.getElementById('successMessage').innerText = `Order #${data.id} has been received by the laptop dashboard and kitchen. We are preparing it fresh!`;
                    document.getElementById('successOverlay').classList.add('visible');
                    closeCart();
                } else {
                    alert("Failed to submit order. Please try again.");
                }
            } catch (err) {
                alert("Network error: Please make sure you are connected to the same Wi-Fi!");
            }
        }

        function resetApp() {
            cart = [];
            document.getElementById('custName').value = '';
            document.getElementById('orderNote').value = '';
            document.getElementById('successOverlay').classList.remove('visible');
            updateCartUI();
            fetchMenu(); // reload stock limits
        }

        // Initialize
        fetchMenu();
    </script>
</body>
</html>
"""


class MobileHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Quiet logging

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(MOBILE_HTML.encode("utf-8"))

        elif self.path == "/api/menu":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            menu = DB.get_menu()
            self.wfile.write(json.dumps(menu).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/order":
            try:
                content_length = int(self.headers["Content-Length"])
                post_data = self.rfile.read(content_length)
                order_data = json.loads(post_data.decode("utf-8"))

                # Extract order info
                items = order_data["items"]
                note = order_data.get("note", "")
                discount = float(order_data.get("discount", 0))
                waiter = order_data.get("waiter", "Mobile Portal")
                cust_name = order_data.get("customer_name", "Mobile Guest")

                # Insert into DB
                oid, total = DB.add_order(items, note, discount, waiter, cust_name)

                # Emit signal to main GUI thread
                bridge = get_signal_bridge()
                bridge.new_order.emit({
                    "id": oid,
                    "customer": cust_name,
                    "total": total,
                    "items_count": len(items),
                })

                # Return success response
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                response = {"status": "success", "id": oid, "total": total}
                self.wfile.write(json.dumps(response).encode("utf-8"))

            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()


def start_server():
    global server_instance, server_thread
    if server_instance:
        return  # Server already running

    def run_server():
        global server_instance
        try:
            server_instance = HTTPServer(("0.0.0.0", PORT), MobileHTTPHandler)
            server_instance.serve_forever()
        except Exception as e:
            print(f"Error starting mobile web server: {e}")

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    print(f"Mobile Ordering Server started in background on http://{get_local_ip()}:{PORT}")


def stop_server():
    global server_instance, server_thread
    if server_instance:
        server_instance.shutdown()
        server_instance.server_close()
        server_instance = None
        server_thread = None
        print("Mobile Ordering Server stopped.")
