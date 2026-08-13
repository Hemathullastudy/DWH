from __future__ import annotations

import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
load_dotenv()  # loads .env into os.environ

import resend
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

# -----------------------------
# Resend setup
# -----------------------------
resend.api_key = os.getenv("RESEND_API_KEY", "")
DEFAULT_FROM_EMAIL = os.getenv("RESEND_FROM_EMAIL", "Acme <onboarding@resend.dev>")

# -----------------------------
# Persistence (JSON state)
# -----------------------------
STATE_FILE = os.getenv("ECOM_STATE_FILE", "state.json")

def _safe_read_json(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}

def save_state() -> None:
    data = {
        "carts": CARTS,
        "orders": ORDERS,
        "idempotency": USED_IDEMPOTENCY,
    }
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
    os.replace(tmp, STATE_FILE)

def load_state() -> None:
    data = _safe_read_json(STATE_FILE)
    CARTS.update(data.get("carts", {}) or {})
    ORDERS.update(data.get("orders", {}) or {})
    USED_IDEMPOTENCY.update(data.get("idempotency", {}) or {})

# -----------------------------
# In-memory data stores
# -----------------------------
CATALOG: Dict[str, Dict[str, Any]] = {
    "phone-iphone-15": {
        "id": "phone-iphone-15",
        "category": "phone",
        "name": "Apple iPhone 15",
        "brand": "Apple",
        "price_usd": 799.00,
        "highlights": ["A16 Bionic", "USB-C", "Great camera"],
    },
    "phone-pixel-9": {
        "id": "phone-pixel-9",
        "category": "phone",
        "name": "Google Pixel 9",
        "brand": "Google",
        "price_usd": 699.00,
        "highlights": ["Android", "Excellent photos", "Smart features"],
    },
    "phone-galaxy-s25": {
        "id": "phone-galaxy-s25",
        "category": "phone",
        "name": "Samsung Galaxy S25",
        "brand": "Samsung",
        "price_usd": 899.00,
        "highlights": ["Big display", "Strong battery", "Fast performance"],
    },
    "pc-macbook-air-m3": {
        "id": "pc-macbook-air-m3",
        "category": "computer",
        "name": "MacBook Air (M3)",
        "brand": "Apple",
        "price_usd": 1099.00,
        "highlights": ["M3 chip", "Lightweight", "Long battery life"],
    },
    "pc-dell-xps-13": {
        "id": "pc-dell-xps-13",
        "category": "computer",
        "name": "Dell XPS 13",
        "brand": "Dell",
        "price_usd": 999.00,
        "highlights": ["Premium build", "Portable", "Great screen"],
    },
    "pc-lenovo-thinkpad-x1": {
        "id": "pc-lenovo-thinkpad-x1",
        "category": "computer",
        "name": "Lenovo ThinkPad X1 Carbon",
        "brand": "Lenovo",
        "price_usd": 1299.00,
        "highlights": ["Business-class", "Keyboard", "Durable"],
    },
    "spk-sonos-era-100": {
        "id": "spk-sonos-era-100",
        "category": "speaker",
        "name": "Sonos Era 100",
        "brand": "Sonos",
        "price_usd": 249.00,
        "highlights": ["Clear sound", "Wi-Fi streaming", "Compact"],
    },
    "spk-bose-soundlink-flex": {
        "id": "spk-bose-soundlink-flex",
        "category": "speaker",
        "name": "Bose SoundLink Flex",
        "brand": "Bose",
        "price_usd": 149.00,
        "highlights": ["Portable", "Strong bass", "Water resistant"],
    },
    "spk-jbl-charge-6": {
        "id": "spk-jbl-charge-6",
        "category": "speaker",
        "name": "JBL Charge 6",
        "brand": "JBL",
        "price_usd": 179.00,
        "highlights": ["Portable", "Big battery", "Party-friendly"],
    },
}

CARTS: Dict[str, Dict[str, int]] = {}          # user_email -> {product_id: qty}
ORDERS: Dict[str, Dict[str, Any]] = {}         # order_id -> order object
USED_IDEMPOTENCY: Dict[str, str] = {}          # user_email|key -> order_id

# Load persisted state on startup
load_state()

# -----------------------------
# Tool functions (Function Tools)
# -----------------------------
def list_products(category: str) -> Dict[str, Any]:
    category = (category or "").strip().lower()
    if category not in {"phone", "computer", "speaker"}:
        return {"error": "Invalid category. Use: phone, computer, speaker."}

    products = [
        {"id": p["id"], "name": p["name"], "brand": p["brand"], "price_usd": p["price_usd"]}
        for p in CATALOG.values()
        if p["category"] == category
    ]
    products.sort(key=lambda x: float(x["price_usd"]))
    return {"category": category, "count": len(products), "products": products}

def get_catalog_item(product_id: str) -> Dict[str, Any]:
    product_id = (product_id or "").strip()
    item = CATALOG.get(product_id)
    if not item:
        return {"error": f"Unknown product_id: {product_id}"}
    return {"product": item}

def add_to_cart(user_email: str, product_id: str, quantity: int = 1) -> Dict[str, Any]:
    user_email = (user_email or "").strip().lower()
    product_id = (product_id or "").strip()

    if not user_email or "@" not in user_email:
        return {"error": "Provide a valid user_email."}
    if product_id not in CATALOG:
        return {"error": f"Unknown product_id: {product_id}"}
    if not isinstance(quantity, int) or quantity <= 0:
        return {"error": "quantity must be a positive integer."}

    cart = CARTS.setdefault(user_email, {})
    cart[product_id] = cart.get(product_id, 0) + quantity

    save_state()
    return {"ok": True, "user_email": user_email, "cart": cart}

def view_cart(user_email: str) -> Dict[str, Any]:
    user_email = (user_email or "").strip().lower()
    if not user_email or "@" not in user_email:
        return {"error": "Provide a valid user_email."}

    cart = CARTS.get(user_email, {})
    lines: List[Dict[str, Any]] = []
    total = 0.0

    for pid, qty in cart.items():
        item = CATALOG[pid]
        line_total = float(item["price_usd"]) * int(qty)
        total += line_total
        lines.append(
            {
                "product_id": pid,
                "name": item["name"],
                "qty": int(qty),
                "unit_price_usd": float(item["price_usd"]),
                "line_total_usd": round(line_total, 2),
            }
        )

    return {"user_email": user_email, "items": lines, "total_usd": round(total, 2)}

def checkout(
    user_email: str,
    shipping_address: str,
    payment_method: str,
    idempotency_key: Optional[str] = None,
) -> Dict[str, Any]:
    user_email = (user_email or "").strip().lower()
    shipping_address = (shipping_address or "").strip()
    payment_method = (payment_method or "").strip()

    if not user_email or "@" not in user_email:
        return {"error": "Provide a valid user_email."}
    cart = CARTS.get(user_email, {})
    if not cart:
        return {"error": "Cart is empty."}
    if not shipping_address:
        return {"error": "shipping_address is required."}
    if not payment_method:
        return {"error": "payment_method is required."}

    if idempotency_key:
        replay_key = f"{user_email}|{idempotency_key}"
        prior_id = USED_IDEMPOTENCY.get(replay_key)
        if prior_id and prior_id in ORDERS:
            return {"ok": True, "order_id": prior_id, "idempotent_replay": True, "order": ORDERS[prior_id]}

    summary = view_cart(user_email)
    if "error" in summary:
        return summary

    order_id = f"ord_{uuid.uuid4().hex[:12]}"
    order = {
        "order_id": order_id,
        "user_email": user_email,
        "created_at_epoch": time.time(),
        "shipping_address": shipping_address,
        "payment_method": payment_method,
        "items": summary["items"],
        "total_usd": float(summary["total_usd"]),
        "idempotency_key": idempotency_key,
        "status": "CONFIRMED",
    }

    ORDERS[order_id] = order
    CARTS[user_email] = {}

    if idempotency_key:
        USED_IDEMPOTENCY[f"{user_email}|{idempotency_key}"] = order_id

    save_state()
    return {"ok": True, "order_id": order_id, "order": order}

def send_order_email_resend(
    to_email: str,
    order_id: str,
    from_email: Optional[str] = None,
) -> Dict[str, Any]:
    if not resend.api_key:
        return {"error": "RESEND_API_KEY is not set. Check your .env / environment."}

    to_email = (to_email or "").strip().lower()
    order_id = (order_id or "").strip()
    if not to_email or "@" not in to_email:
        return {"error": "Invalid to_email."}
    if not order_id:
        return {"error": "Missing order_id."}

    order = ORDERS.get(order_id)
    if not order:
        return {"error": f"Unknown order_id: {order_id}"}
    if order.get("user_email") != to_email:
        return {"error": "Recipient email does not match the order owner."}

    sender = (from_email or DEFAULT_FROM_EMAIL).strip()
    items = order.get("items", [])
    total_usd = float(order.get("total_usd", 0.0))

    items_html = "".join(
        f"<li>{i.get('name','Item')} — qty {i.get('qty', 1)} — "
        f"${float(i.get('line_total_usd', 0.0)):.2f}</li>"
        for i in items
    )

    html = f"""
    <h2>Order Confirmation</h2>
    <p><b>Order:</b> {order_id}</p>
    <p><b>Total:</b> ${total_usd:.2f}</p>
    <h3>Items</h3>
    <ul>{items_html}</ul>
    <p>Thanks for your purchase.</p>
    """

    try:
        resp = resend.Emails.send(
            {
                "from": sender,
                "to": [to_email],
                "subject": f"Order Confirmation: {order_id}",
                "html": html,
            }
        )
        return {"ok": True, "resend_response": resp}
    except Exception as e:
        return {"error": str(e)}


# -----------------------------
# Specialist Agents
# -----------------------------
search_agent = LlmAgent(
    name="product_search_agent",
    model="gemini-2.5-flash",
    description="Lists products for phones, computers, and speakers from the local catalog.",
    instruction=(
        "Use list_products(category) to show 3 options and recommend 1.\n"
        "Always include product IDs.\n"
        "If category missing: ask user to choose phone/computer/speaker.\n"
    ),
    tools=[list_products],
)

catalog_agent = LlmAgent(
    name="catalog_agent",
    model="gemini-2.5-flash",
    description="Returns detailed catalog information and pricing for a product_id.",
    instruction="Call get_catalog_item(product_id) and summarize name, brand, price, highlights.",
    tools=[get_catalog_item, list_products],
)

order_agent = LlmAgent(
    name="order_checkout_agent",
    model="gemini-2.5-flash",
    description="Handles cart operations and checkout.",
    instruction=(
        "Use add_to_cart/view_cart/checkout.\n"
        "Always validate email. Show cart total before checkout.\n"
        "Ask for shipping_address/payment_method if missing.\n"
    ),
    tools=[add_to_cart, view_cart, checkout],
)

email_agent = LlmAgent(
    name="email_confirmation_agent",
    model="gemini-2.5-flash",
    description="Sends confirmation emails using Resend.",
    instruction="Call send_order_email_resend(to_email, order_id). Return success or error.",
    tools=[send_order_email_resend],
)

SearchTool = AgentTool(search_agent)
CatalogTool = AgentTool(catalog_agent)
OrderTool = AgentTool(order_agent)
EmailTool = AgentTool(email_agent)

# -----------------------------
# Root Orchestrator Agent
# -----------------------------
root_agent = LlmAgent(
    name="ecommerce_root_agent",
    model="gemini-2.5-flash",
    description="Routes across Search, Catalog, Order, and Email agents for a simple eCommerce flow.",
    instruction=(
        "Route:\n"
        "- browsing/recommendations -> SearchTool\n"
        "- product details -> CatalogTool\n"
        "- cart/checkout -> OrderTool\n"
        "- send confirmation email -> EmailTool\n"
        "Ask only for required inputs.\n"
    ),
    tools=[SearchTool, CatalogTool, OrderTool, EmailTool],
    sub_agents=[search_agent, catalog_agent, order_agent, email_agent],
)