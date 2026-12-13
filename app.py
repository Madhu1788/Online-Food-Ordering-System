from flask import Flask, render_template, request, session, redirect

app = Flask(__name__)
app.secret_key = "scanbite123"

menu = {
    "Starters": {"Paneer Tikka": 180, "Spring Roll": 120},
    "Main Course": {"Veg Burger": 120, "Pizza": 250},
    "Drinks": {"Cold Coffee": 90, "Lemonade": 60},
}

@app.route("/")
def home():
    table = request.args.get("table")
    return render_template("menu.html", menu=menu, table=table)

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

@app.route("/cart")
def cart():
    table = request.args.get("table")
    cart = session.get("cart", {})
    items = []
    total = 0
    for name in cart:
        for category in menu:
            if name in menu[category]:
                qty = cart[name]
                amount = menu[category][name] * qty
                items.append([name, qty, amount])
                total = total + amount
    return render_template("cart.html", items=items, total=total, table=table)

app.run(host="0.0.0.0", port=5000)
