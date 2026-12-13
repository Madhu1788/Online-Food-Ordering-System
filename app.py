from flask import Flask, render_template, request, session, redirect
import sqlite3

app = Flask(__name__)
app.secret_key = "scanbite123"

# admin login details
ADMIN_USER = "admin"
ADMIN_PASS = "scanbite123"

# make the tables (runs when the app starts)
def setup_db():
    db = sqlite3.connect("orders.db")
    db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, table_no TEXT, items TEXT, total INTEGER, status TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS dishes (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, name TEXT, price INTEGER)")
    # if there are no dishes, add some starter dishes
    count = db.execute("SELECT COUNT(*) FROM dishes").fetchone()[0]
    if count == 0:
        starter = [
            ("Starters", "Paneer Tikka", 180),
            ("Starters", "Spring Roll", 120),
            ("Main Course", "Veg Burger", 120),
            ("Main Course", "Pizza", 250),
            ("Drinks", "Cold Coffee", 90),
            ("Drinks", "Lemonade", 60),
        ]
        for dish in starter:
            db.execute("INSERT INTO dishes (category, name, price) VALUES (?, ?, ?)", dish)
    db.commit()
    db.close()

# read the menu from the database
def get_menu():
    db = sqlite3.connect("orders.db")
    rows = db.execute("SELECT category, name, price FROM dishes").fetchall()
    db.close()
    menu = {}
    for category, name, price in rows:
        if category not in menu:
            menu[category] = {}
        menu[category][name] = price
    return menu

# turn the cart into a list of items and a total
def get_items(cart):
    menu = get_menu()
    items = []
    total = 0
    for name in cart:
        for category in menu:
            if name in menu[category]:
                qty = cart[name]
                amount = menu[category][name] * qty
                items.append([name, qty, amount])
                total = total + amount
    return items, total

# home page (the QR code opens this)
@app.route("/")
def home():
    table = request.args.get("table")
    return render_template("menu.html", menu=get_menu(), table=table)

# add a dish to the cart
@app.route("/add/<name>")
def add(name):
    table = request.args.get("table")
    cart = session.get("cart", {})
    if name in cart:
        cart[name] = cart[name] + 1
    else:
        cart[name] = 1
    session["cart"] = cart
    return redirect(f"/?table={table}")

# show the cart
@app.route("/cart")
def cart():
    table = request.args.get("table")
    cart = session.get("cart", {})
    items, total = get_items(cart)
    return render_template("cart.html", items=items, total=total, table=table)

# save the order in the database
@app.route("/order")
def order():
    table = request.args.get("table")
    cart = session.get("cart", {})
    items, total = get_items(cart)
    if len(items) == 0:
        return redirect(f"/?table={table}")
    text = ""
    for name, qty, amount in items:
        text = text + name + " x " + str(qty) + ", "
    db = sqlite3.connect("orders.db")
    cur = db.execute("INSERT INTO orders (table_no, items, total, status) VALUES (?, ?, ?, ?)", (table, text, total, "Preparing"))
    order_id = cur.lastrowid
    db.commit()
    db.close()
    session["cart"] = {}
    session["order_id"] = order_id
    return redirect(f"/waiting?table={table}")

# waiting page
@app.route("/waiting")
def waiting():
    table = request.args.get("table")
    order_id = session.get("order_id")
    if order_id is None:
        return redirect(f"/?table={table}")
    db = sqlite3.connect("orders.db")
    row = db.execute("SELECT status FROM orders WHERE id = ?", (order_id,)).fetchone()
    db.close()
    return render_template("waiting.html", table=table, order_id=order_id, status=row[0])

# admin login page
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "nandini" and password == "1234":
            session["admin"] = True
            return redirect("/admin")
        else:
            error = "Wrong username or password"
    return render_template("login.html", error=error)

# admin logout
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")

# admin page: show all orders
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")
    db = sqlite3.connect("orders.db")
    orders = db.execute("SELECT id, table_no, items, total, status FROM orders ORDER BY id DESC").fetchall()
    db.close()
    return render_template("admin.html", orders=orders)

# admin clicks "Mark ready"
@app.route("/ready/<int:order_id>")
def ready(order_id):
    if not session.get("admin"):
        return redirect("/login")
    db = sqlite3.connect("orders.db")
    db.execute("UPDATE orders SET status = 'Ready' WHERE id = ?", (order_id,))
    db.commit()
    db.close()
    return redirect("/admin")

# admin adds a new dish
@app.route("/add_dish", methods=["GET", "POST"])
def add_dish():
    if not session.get("admin"):
        return redirect("/login")
    message = ""
    if request.method == "POST":
        category = request.form["category"]
        name = request.form["name"]
        price = int(request.form["price"])
        db = sqlite3.connect("orders.db")
        db.execute("INSERT INTO dishes (category, name, price) VALUES (?, ?, ?)", (category, name, price))
        db.commit()
        db.close()
        message = name + " added to the menu!"
    return render_template("add_dish.html", message=message)

setup_db()
app.run(host="0.0.0.0", port=5000)