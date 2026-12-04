from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector

from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import segno  

app = Flask(__name__)
app.secret_key = "ganti-dengan-kunci-rahasia"

COURIERS = {"JNE Reguler": 15000, "J&T Express": 18000, "SiCepat Halu": 12000}
PAYMENTS = {"transfer": "Transfer Bank", "ewallet": "E-Wallet", "cod": "Bayar di Tempat (COD)"}

def query(sql, args=(), one=False, commit=False):
    conn = mysql.connector.connect(host="localhost", user="root", password="", database="toko_kaos")
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, args)
    if commit:
        conn.commit(); result = cur.lastrowid
    else:
        rows = cur.fetchall(); result = (rows[0] if rows else None) if one else rows
    cur.close(); conn.close()
    return result

def login_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if "user_id" not in session:
            flash("Masuk dulu untuk mulai berbelanja.")
            return redirect(url_for("login", next=request.path))
        return f(*a, **k)
    return wrapper

def cart_items():
    items, total = [], 0
    for key, qty in session.get("cart", {}).items():
        pid, size = key.split("|")
        p = query("SELECT * FROM products WHERE id=%s", (pid,), one=True)
        if p:
            p.update(key=key, size=size, qty=qty, subtotal=p["price"] * qty)
            total += p["subtotal"]; items.append(p)
    return items, total

@app.template_filter("rp")
def rp(n): return "Rp{:,}".format(int(n)).replace(",", ".")

@app.route("/")
def index():
    return render_template("index.html", products=query("SELECT * FROM products"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f = request.form
        if query("SELECT id FROM users WHERE email=%s", (f["email"],), one=True):
            flash("Email sudah terdaftar. Silakan masuk.")
        else:
            query("INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
                  (f["name"], f["email"], generate_password_hash(f["password"])), commit=True)
            flash("Akun dibuat. Silakan masuk.")
            return redirect(url_for("login"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = query("SELECT * FROM users WHERE email=%s", (request.form["email"],), one=True)
        if u and check_password_hash(u["password"], request.form["password"]):
            session["user_id"], session["user_name"] = u["id"], u["name"]
            return redirect(request.args.get("next") or url_for("index"))
        flash("Email atau kata sandi salah.")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/cart/add/<int:pid>", methods=["POST"])
@login_required
def cart_add(pid):
    cart = session.get("cart", {})
    key = f"{pid}|{request.form.get('size', 'M')}"
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Ditambahkan ke keranjang.")
    return redirect(url_for("index"))

@app.route("/cart")
@login_required
def cart():
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/remove/<key>")
@login_required
def cart_remove(key):
    cart = session.get("cart", {}); cart.pop(key, None); session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = cart_items()
    if not items:
        return redirect(url_for("cart"))
    if request.method == "POST":
        f = request.form
        ship = COURIERS[f["courier"]]
        oid = query("""INSERT INTO orders (user_id,recipient,phone,address,city,postal_code,courier,shipping_cost,total)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (session["user_id"], f["recipient"], f["phone"], f["address"], f["city"],
                     f["postal_code"], f["courier"], ship, total + ship), commit=True)
        for i in items:
            query("INSERT INTO order_items (order_id,product_id,size,qty,price) VALUES (%s,%s,%s,%s,%s)",
                  (oid, i["id"], i["size"], i["qty"], i["price"]), commit=True)
        session["cart"] = {}
        return redirect(url_for("payment", oid=oid))
    return render_template("checkout.html", items=items, total=total, couriers=COURIERS)

@app.route("/payment/<int:oid>", methods=["GET", "POST"])
@login_required
def payment(oid):
    order = query("SELECT * FROM orders WHERE id=%s AND user_id=%s", (oid, session["user_id"]), one=True)
    if not order or order["status"] != "menunggu_pembayaran":
        return redirect(url_for("index"))
    if request.method == "POST":
        method = request.form["method"]
        label = PAYMENTS[method]
        if method == "transfer":
            label = "Transfer " + BANKS[request.form.get("bank", "bca")][0]
        query("INSERT INTO payments (order_id,method,amount) VALUES (%s,%s,%s)",
              (oid, label, order["total"]), commit=True)
        query("UPDATE orders SET status='dibayar' WHERE id=%s", (oid,), commit=True)
        return redirect(url_for("success", oid=oid))
    qr = segno.make(f"BENANGKAOS|ORDER{oid}|{order['total']}").svg_data_uri(scale=6, border=2)
    return render_template("payment.html", order=order, methods=PAYMENTS, banks=BANKS, qr=qr)

PAYMENTS = {"qris": "QRIS (scan QR)", "transfer": "Transfer Bank", "ewallet": "E-Wallet", "cod": "Bayar di Tempat (COD)"}
BANKS = {
    "bca": ("BCA", "1234567890", "Benang Kaos"),
    "bri": ("BRI", "0987654321", "Benang Kaos"),
    "bni": ("BNI", "1122334455", "Benang Kaos"),
    "mandiri": ("Mandiri", "1400012345678", "Benang Kaos"),
}
@app.route("/success/<int:oid>")
@login_required
def success(oid):
    return render_template("success.html", oid=oid)

if __name__ == "__main__":
    app.run(debug=True)