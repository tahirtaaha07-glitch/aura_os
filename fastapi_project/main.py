import os, json, urllib.parse
from fastapi import FastAPI, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from datetime import datetime

app = FastAPI()

# SECURITY: Secret key for session management
app.add_middleware(SessionMiddleware, secret_key="gully_stealth_2026_ultra_pro_secure")
templates = Jinja2Templates(directory="templates")

# FILE PATHS
DATA_FILE = "data.json"
ORDERS_FILE = "orders.json"
AD_FILE = "ad.json"

# --- DATABASE ENGINE ---
def get_db(file=DATA_FILE):
    if not os.path.exists(file) or (file == DATA_FILE and os.path.getsize(file) < 50):
        if file == DATA_FILE:
            # Initial Seed Data
            products = []
            tech_imgs = ["https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?w=500", "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=500"]
            cats = ["Mobile", "Laptop"]
            for i in range(1, 5):
                products.append({
                    "id": int(datetime.now().timestamp()) + i,
                    "name": f"Gully {cats[i%2]} Pro v{i}",
                    "specs": f"High-performance hardware.",
                    "price": 12000 + (i * 450),
                    "image": tech_imgs[i%2],
                    "category": cats[i%2],
                    "is_flash_sale": False
                })
            default = {"users": {"admin": "1234"}, "products": products}
        elif file == AD_FILE:
            default = {"title": "GULLY TECH DROP", "subtitle": "2026 Premium Collection", "price": "45,000", "image": "https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=1200"}
        else:
            default = []
        with open(file, "w") as f: json.dump(default, f, indent=4)
        return default
    with open(file, "r") as f: return json.load(f)

def save_db(data, file=DATA_FILE):
    with open(file, "w") as f: json.dump(data, f, indent=4)

# --- STORE FRONT ---
@app.get("/", response_class=HTMLResponse)
async def home(request: Request, q: str = None, cat: str = None):
    db = get_db()
    ad = get_db(AD_FILE)
    products = db.get("products", [])
    # Filter out placeholder items used for category management
    visible_products = [p for p in products if p.get("name") != "CAT_HOLDER"]
    categories = sorted(list(set(p.get("category", "Tech") for p in products if p.get("category"))))
    
    display_items = visible_products
    if q:
        display_items = [p for p in display_items if q.lower() in p["name"].lower()]
    if cat:
        display_items = [p for p in display_items if p.get("category") == cat]
        
    return templates.TemplateResponse("home.html", {
        "request": request, "items": display_items, "categories": categories, "ad": ad, "user": request.session.get("user")
    })

# --- AUTH SYSTEM ---
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def handle_login(request: Request, username: str = Form(...), password: str = Form(...)):
    db = get_db()
    u_lower = username.lower()
    if u_lower == "admin" and str(password) == str(db["users"].get("admin")):
        request.session["user"] = {"name": "Admin", "type": "admin"}
        return RedirectResponse(url="/admin", status_code=303)
    return RedirectResponse(url="/login?error=invalid", status_code=303)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

# --- ADMIN PANEL ---
@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    user = request.session.get("user")
    if not user or user.get("type") != "admin": return RedirectResponse(url="/login")
    
    db, orders, ad = get_db(), get_db(ORDERS_FILE), get_db(AD_FILE)
    categories = sorted(list(set(p.get("category") for p in db["products"] if p.get("category"))))
    
    # Robust Revenue Calculation
    total_rev = 0
    for o in orders:
        val = str(o.get('price', '0')).replace(',', '').replace('Rs.', '').strip()
        if val.isdigit(): total_rev += int(val)
    
    return templates.TemplateResponse("admin.html", {
        "request": request, "items": db["products"], "orders": orders, "revenue": total_rev, "ad": ad, "categories": categories
    })

@app.post("/add_product")
async def add_product(name: str = Form(...), price: int = Form(...), category: str = Form(...), image: str = Form(...), specs: str = Form(...)):
    db = get_db()
    # Use unique Timestamp for ID
    new_id = int(datetime.now().timestamp())
    db["products"].append({
        "id": new_id, "name": name, "price": price, "category": category,
        "image": image, "specs": specs, "is_flash_sale": False
    })
    save_db(db)
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/add_category")
async def add_category(new_cat: str = Form(...)):
    db = get_db()
    db["products"].append({
        "id": 0, "name": "CAT_HOLDER", "price": 0, "category": new_cat, 
        "image": "", "specs": "HIDDEN", "is_flash_sale": False
    })
    save_db(db)
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/delete_category")
async def delete_category(cat_name: str = Form(...)):
    db = get_db()
    db["products"] = [p for p in db["products"] if p.get("category") != cat_name]
    save_db(db)
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/confirm_order")
async def confirm_order(request: Request, p_name: str = Form(...), p_price: str = Form(...)):
    orders = get_db(ORDERS_FILE)
    clean_price = str(p_price).replace(",", "").replace("Rs.", "").strip()
    orders.append({
        "id": f"GST-{datetime.now().strftime('%d%H%M')}", 
        "user": request.session.get("user", {}).get("name", "Guest"), 
        "item": p_name, "price": clean_price, "time": datetime.now().strftime("%b %d, %H:%M")
    })
    save_db(orders, ORDERS_FILE)
    
    # FIXED WHATSAPP REDIRECT
    whatsapp_num = "923327606015"
    message = f"Salam GullyStore! I want to buy {p_name} for Rs. {p_price}."
    encoded_msg = urllib.parse.quote(message)
    return RedirectResponse(url=f"https://wa.me/{whatsapp_num}?text={encoded_msg}", status_code=303)

@app.exception_handler(404)
async def custom_404_handler(request: Request, __):
    return templates.TemplateResponse("404.html", {"request": request}, status_code=404)