from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"

# In-memory databases
users = {}  # username: hashed_password
products = []  # list of products
carts = {}  # username: list of products in cart

# ---------------- SIGNUP ----------------
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required"}), 400
    if username in users:
        return jsonify({"success": False, "message": "Username already exists"}), 400

    users[username] = generate_password_hash(password)
    return jsonify({"success": True, "message": f"User '{username}' registered successfully!"})

# ---------------- LOGIN ----------------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required"}), 400
    if username in users and check_password_hash(users[username], password):
        session["user"] = username
        return jsonify({"success": True, "message": f"Login successful! Welcome {username}"})
    else:
        return jsonify({"success": False, "message": "Invalid username or password"}), 401

# ---------------- ADD PRODUCT ----------------
@app.route("/api/add_product", methods=["POST"])
def add_product():
    if "user" not in session:
        return jsonify({"success": False, "message": "Login required"}), 401

    data = request.get_json()
    name = data.get("name")
    price = data.get("price")

    if not name or not price:
        return jsonify({"success": False, "message": "Product name and price required"}), 400

    product = {"name": name, "price": price}
    products.append(product)
    return jsonify({"success": True, "message": f"Product '{name}' added!", "products": products})

# ---------------- GET ALL PRODUCTS ----------------
@app.route("/api/products", methods=["GET"])
def get_products():
    return jsonify({"products": products})

# ---------------- ADD TO CART ----------------
@app.route("/api/add_to_cart", methods=["POST"])
def add_to_cart():
    if "user" not in session:
        return jsonify({"success": False, "message": "Login required"}), 401

    username = session["user"]
    data = request.get_json()
    product_name = data.get("name")

    # Find product in catalog
    product = next((p for p in products if p["name"] == product_name), None)
    if not product:
        return jsonify({"success": False, "message": "Product not found"}), 404

    # Add to user's cart
    if username not in carts:
        carts[username] = []
    carts[username].append(product)

    return jsonify({"success": True, "message": f"Added '{product_name}' to cart", "cart": carts[username]})

# ---------------- VIEW CART ----------------
@app.route("/api/cart", methods=["GET"])
def view_cart():
    if "user" not in session:
        return jsonify({"success": False, "message": "Login required"}), 401

    username = session["user"]
    user_cart = carts.get(username, [])
    total = sum(item["price"] for item in user_cart)
    return jsonify({"cart": user_cart, "total": total})

# ---------------- PLACE ORDER ----------------
@app.route("/api/place_order", methods=["POST"])
def place_order():
    if "user" not in session:
        return jsonify({"success": False, "message": "Login required"}), 401

    username = session["user"]
    user_cart = carts.get(username, [])

    if not user_cart:
        return jsonify({"success": False, "message": "Cart is empty"}), 400

    total = sum(item["price"] for item in user_cart)
    carts[username] = []  # empty cart after order
    return jsonify({"success": True, "message": f"Order placed successfully! Total: {total}", "order": user_cart})




if __name__ == "__main__":
    app.run(debug=True)
