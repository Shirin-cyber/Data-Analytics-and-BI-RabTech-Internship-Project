"""
Builds raw_retail_sales.csv -- a deliberately messy retail transactions file.

Why this exists: real company data can't be shared, so this script simulates what
real exports look like (mixed date formats, "$1,299.00" stored as text, five spellings
of "North", hidden placeholders like "-" and "?", duplicate rows, typos, impossible
values...). Everything is seeded, so you get the same file every time.
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
rng = np.random.default_rng(SEED)

N_UNIQUE = 12_000      # distinct orders
N_CUSTOMERS = 1_500
N_EXACT_DUPES = 450    # copied row-for-row
N_NEAR_DUPES = 320     # same order, typed/formatted differently

# name, category, list price, cost ratio
PRODUCTS = [
    ("Ergonomic Office Chair", "Furniture", 249.99, 0.62),
    ("Standing Desk", "Furniture", 499.00, 0.66),
    ("Bookcase 5-Shelf", "Furniture", 129.50, 0.58),
    ("Conference Table", "Furniture", 799.00, 0.70),
    ("Filing Cabinet", "Furniture", 159.99, 0.60),
    ("Sofa 2-Seater", "Furniture", 649.00, 0.64),
    ("Wireless Mouse", "Technology", 24.99, 0.55),
    ("Mechanical Keyboard", "Technology", 89.99, 0.60),
    ("27-inch Monitor", "Technology", 289.00, 0.72),
    ("Laptop Pro 15", "Technology", 1299.00, 0.78),
    ("Noise-Cancelling Headset", "Technology", 179.00, 0.63),
    ("Webcam HD", "Technology", 59.99, 0.57),
    ("USB-C Dock", "Technology", 119.00, 0.61),
    ("Smartphone X", "Technology", 899.00, 0.80),
    ("A4 Paper Ream (500)", "Office Supplies", 6.49, 0.68),
    ("Gel Pens (12-pack)", "Office Supplies", 8.99, 0.50),
    ("Stapler Heavy Duty", "Office Supplies", 14.99, 0.55),
    ("Desk Organizer", "Office Supplies", 19.99, 0.52),
    ("Whiteboard Markers (8)", "Office Supplies", 9.49, 0.54),
    ("Binder Clips (100)", "Office Supplies", 4.99, 0.48),
    ("Sticky Notes (12-pack)", "Office Supplies", 7.99, 0.51),
    ("Laser Printer Toner", "Office Supplies", 74.99, 0.70),
]
CAT_SHARE = {"Furniture": 0.17, "Technology": 0.30, "Office Supplies": 0.53}
YEAR_FACTOR = {2021: 1.00, 2022: 1.03, 2023: 1.06, 2024: 1.09}   # slow price inflation

REGIONS = ["North", "South", "East", "West", "Central"]
REGION_VARIANTS = {
    "North": ["north", "NORTH", "N", "Nrth"],
    "South": ["south", "SOUTH", "S", "Sth"],
    "East": ["east", "EAST", "E", "Eest"],
    "West": ["west", "WEST", "W", "Wst"],
    "Central": ["central", "CENTRAL", "C", "Cntrl"],
}
CATEGORY_VARIANTS = {
    "Furniture": ["furniture", "FURNITURE", "Furnitures", "Furn."],
    "Technology": ["technology", "Tech", "TECH", "Technolgy"],
    "Office Supplies": ["office supplies", "Office Supply", "OFFICE SUPPLIES", "Off. Supplies"],
}
PAYMENT_VARIANTS = {
    "Credit Card": ["credit card", "CC", "Credit-Card", "CREDIT CARD"],
    "Debit Card": ["debit card", "DC", "Debit-Card", "DEBIT CARD"],
    "UPI": ["upi", "Upi", "UPI "],
    "PayPal": ["paypal", "Paypal", "PAYPAL"],
    "Cash on Delivery": ["COD", "cash on delivery", "Cash On Delivery", "CASH ON DELIVERY"],
}
SHIP_VARIANTS = {
    "Standard": ["standard", "STANDARD", "Std"],
    "Express": ["express", "EXPRESS", "Exp"],
    "Same Day": ["same day", "Same-Day", "SameDay", "SAME DAY"],
    "Economy": ["economy", "ECONOMY", "Eco"],
}
SHIP_LAG = {"Standard": (3, 7), "Express": (1, 3), "Same Day": (0, 1), "Economy": (5, 10)}

FIRST = ("Aarav Priya Rohan Ananya Vikram Meera Arjun Sneha Karan Divya Rahul Neha Aditya Isha Kabir "
         "Riya Sanjay Pooja Nikhil Kavya James Emily Daniel Sophia Michael Olivia David Emma Chris "
         "Grace Ryan Hannah Liam Chloe Noah Mia Ethan Zoe Lucas Ella").split()
LAST = ("Sharma Nair Menon Iyer Patel Reddy Gupta Das Joshi Kapoor Mehta Verma Singh Rao Pillai Bose "
        "Khan Shah Kumar Thomas Smith Johnson Brown Taylor Wilson Clark Lewis Walker Hall Young King "
        "Wright Scott Green Baker Adams Turner Hill Moore Cook").split()

PLACEHOLDERS = np.array(["", "N/A", "n/a", "NA", "null", "-", "?", "None", " "])
PH_P = np.array([.30, .17, .05, .08, .08, .14, .08, .04, .06])


# ------------------------------------------------------------------ 1. clean "truth"
def build_truth():
    days = pd.date_range("2021-01-01", "2024-12-31")
    w = np.ones(len(days))
    w[days.month.isin([11, 12])] *= 1.7
    w[days.month.isin([1, 2])] *= 0.8
    w[days.dayofweek >= 5] *= 0.85
    w *= 1 + 0.12 * (days.year - 2021)
    w /= w.sum()
    order_date = pd.to_datetime(np.sort(rng.choice(days.values, size=N_UNIQUE, p=w)))

    # customers: each belongs to one region and has one name
    combos = [f"{f} {l}" for f in FIRST for l in LAST]
    names = rng.choice(combos, size=N_CUSTOMERS, replace=False)
    cust_region = rng.choice(REGIONS, size=N_CUSTOMERS)
    cust_w = rng.gamma(2.0, 1.0, N_CUSTOMERS)
    cust_idx = rng.choice(N_CUSTOMERS, size=N_UNIQUE, p=cust_w / cust_w.sum())

    # products
    p_w = np.array([CAT_SHARE[p[1]] / sum(q[1] == p[1] for q in PRODUCTS) for p in PRODUCTS])
    prod_idx = rng.choice(len(PRODUCTS), size=N_UNIQUE, p=p_w / p_w.sum())
    pname = np.array([PRODUCTS[i][0] for i in prod_idx])
    cat = np.array([PRODUCTS[i][1] for i in prod_idx])
    base = np.array([PRODUCTS[i][2] for i in prod_idx])
    ratio = np.array([PRODUCTS[i][3] for i in prod_idx])
    yf = np.array([YEAR_FACTOR[y] for y in order_date.year])

    qty = np.empty(N_UNIQUE, dtype=int)
    m = cat == "Furniture"
    qty[m] = rng.choice([1, 2, 3, 4], size=m.sum(), p=[.5, .3, .15, .05])
    m = cat == "Technology"
    qty[m] = rng.choice([1, 2, 3, 4, 5], size=m.sum(), p=[.45, .25, .15, .10, .05])
    m = cat == "Office Supplies"
    qty[m] = np.clip(1 + rng.poisson(4, size=m.sum()), 1, 20)

    unit_price = np.round(base * yf * rng.uniform(.95, 1.05, N_UNIQUE), 2)
    unit_cost = np.round(base * yf * ratio * rng.uniform(.97, 1.03, N_UNIQUE), 2)
    discount = rng.choice([0, .05, .10, .15, .20, .30], size=N_UNIQUE, p=[.45, .15, .15, .12, .08, .05])

    ship_mode = rng.choice(list(SHIP_LAG), size=N_UNIQUE, p=[.55, .20, .05, .20])
    lag = np.array([rng.integers(SHIP_LAG[s][0], SHIP_LAG[s][1] + 1) for s in ship_mode])
    ship_date = order_date + pd.to_timedelta(lag, unit="D")

    rating = rng.choice([1, 2, 3, 4, 5], size=N_UNIQUE, p=[.04, .06, .15, .35, .40]).astype(float)
    rating[rng.random(N_UNIQUE) < 0.35] = np.nan      # lots of people just don't rate

    t = pd.DataFrame({
        "order_id": [f"ORD-{100001 + i}" for i in range(N_UNIQUE)],
        "order_date": order_date,
        "ship_date": ship_date,
        "customer_id": [f"CUST-{i + 1:04d}" for i in cust_idx],
        "customer_name": names[cust_idx],
        "region": cust_region[cust_idx],
        "product_name": pname,
        "category": cat,
        "quantity": qty.astype(float),
        "unit_price": unit_price,
        "discount": discount,
        "unit_cost": unit_cost,
        "payment_method": rng.choice(list(PAYMENT_VARIANTS), size=N_UNIQUE, p=[.30, .22, .25, .13, .10]),
        "ship_mode": ship_mode,
        "customer_rating": rating,
        "returned": rng.random(N_UNIQUE) < 0.06,
    })
    t["order_date_override"] = None
    return t


# ------------------------------------------------------------------ 2. inject value-level problems
def pick(n, p):
    return rng.random(n) < p


def inject_problems(t):
    n = len(t)
    t = t.copy()
    t["returned"] = t["returned"].astype(object)

    # impossible / out-of-range / swapped dates
    typo = np.where(pick(n, .0035))[0]
    for i in typo:
        y = int(rng.choice([2032, 2052, 1972, 1900]))
        try:
            t.loc[i, "order_date"] = t.loc[i, "order_date"].replace(year=y)
        except ValueError:
            t.loc[i, "order_date"] = t.loc[i, "order_date"].replace(year=2032, day=28)
    for i in np.where(pick(n, .0025))[0]:
        d, m_ = rng.choice([(30, 2), (31, 4), (31, 6), (31, 9), (29, 2)])
        y = int(rng.choice([2021, 2022, 2023]))          # 29 Feb in a non-leap year
        t.loc[i, "order_date_override"] = f"{d:02d}/{m_:02d}/{y}"
    for i in np.where(pick(n, .007))[0]:                  # shipped before it was ordered
        t.loc[i, "ship_date"] = t.loc[i, "order_date"] - pd.Timedelta(days=int(rng.integers(1, 6)))

    # bad numbers
    for i in np.where(pick(n, .006))[0]:
        t.loc[i, "quantity"] = float(rng.choice([0, -1, -2, -3, -5]))
    for i in np.where(pick(n, .0035))[0]:
        t.loc[i, "quantity"] = float(rng.choice([50, 100, 150, 250, 500, 999]))
    for i in np.where(pick(n, .005))[0]:
        t.loc[i, "unit_price"] = round(t.loc[i, "unit_price"] * float(rng.choice([10, 100, .01])), 2)
    for i in np.where(pick(n, .003))[0]:
        t.loc[i, "unit_price"] = float(rng.choice([0, -49.99, -1]))
    for i in np.where(pick(n, .003))[0]:
        t.loc[i, "unit_cost"] = float(rng.choice([0, -5, -12.5]))
    for i in np.where(pick(n, .004))[0]:
        t.loc[i, "discount"] = float(rng.choice([1.5, 9.99, -0.1, 0.95]))
    for i in np.where(pick(n, .006))[0]:
        t.loc[i, "customer_rating"] = float(rng.choice([0, 6, 7, 99, -1]))

    # genuinely missing values (the value is just gone)
    rates = {"order_date": .015, "ship_date": .04, "customer_id": .015, "customer_name": .03,
             "region": .035, "category": .025, "quantity": .025, "unit_price": .04, "discount": .03,
             "unit_cost": .045, "payment_method": .02, "ship_mode": .02, "returned": .02}
    for col, r in rates.items():
        mask = pick(n, r)
        t.loc[mask, col] = np.nan if col != "order_date" and col != "ship_date" else pd.NaT
        if col == "order_date":
            t.loc[mask, "order_date_override"] = None
    t["order_date"] = pd.to_datetime(t["order_date"])
    t["ship_date"] = pd.to_datetime(t["ship_date"])
    return t


# ------------------------------------------------------------------ 3. turn truth into messy text
def ph():
    return str(rng.choice(PLACEHOLDERS, p=PH_P))


def ws(s):
    r = rng.random()
    if r < .03: return " " + s
    if r < .06: return s + " "
    if r < .07: return "  " + s + " "
    return s


def variant(canon, options, p_canon=.62):
    return canon if rng.random() < p_canon else options[rng.integers(len(options))]


def f_date(d):
    if pd.isna(d): return ph()
    k = rng.choice(4, p=[.35, .30, .20, .15])
    return d.strftime(["%Y-%m-%d", "%d/%m/%Y", "%b %d, %Y", "%d-%b-%Y"][k])


def f_money(v):
    if pd.isna(v): return ph()
    r = rng.random()
    if r < .45: return f"${v:,.2f}"
    if r < .75: return f"{v:.2f}"
    if r < .90: return f"{v:g}"
    return f"$ {v:,.2f}"


def f_qty(v):
    if pd.isna(v): return ph()
    r = rng.random()
    if r < .94: return f"{int(v)}"
    if r < .97: return f"{int(v)} pcs"
    return f"{int(v)}.0"


def f_discount(v):
    if pd.isna(v): return ph()
    if v > 0.8 or v < 0:
        return [f"{v * 100:g}%", f"{v * 100:g}"][rng.integers(2)]
    r = rng.random()
    if r < .35: return f"{v * 100:g}%"
    if r < .60: return f"{v:g}"
    if r < .80: return f"{v * 100:g}"
    return f"{v:.2f}"


def f_name(n):
    if pd.isna(n): return ph()
    r = rng.random()
    if r < .72: return n
    if r < .80: return n.lower()
    if r < .88: return n.upper()
    if r < .94: return n.replace(" ", "  ")
    return " " + n + " "


def f_cust_id(c):
    if pd.isna(c): return ph()
    r = rng.random()
    if r < .85: return c
    if r < .90: return c.lower()
    if r < .97: return c.replace("-", "")
    return "  " + c + " "


def f_order_id(o):
    r = rng.random()
    if r < .92: return o
    if r < .96: return o.lower()
    return " " + o + " "


def f_cat(v, variants):
    return ph() if pd.isna(v) else ws(variant(v, variants[v]))


def f_bool(v):
    if pd.isna(v): return ph()
    return str(rng.choice(["Yes", "Y", "yes", "TRUE", "1"] if v else ["No", "N", "no", "FALSE", "0"]))


def f_rating(v):
    if pd.isna(v): return ph()
    return f"{int(v)}" if rng.random() < .8 else f"{int(v)}.0"


def format_row(r):
    od = r["order_date_override"] if isinstance(r["order_date_override"], str) else f_date(r["order_date"])
    return {
        "Order ID": f_order_id(r["order_id"]),
        "Order Date": ws(od),
        "Ship Date": ws(f_date(r["ship_date"])),
        "Customer ID": f_cust_id(r["customer_id"]),
        "Customer Name": f_name(r["customer_name"]),
        "Region": f_cat(r["region"], REGION_VARIANTS),
        "Product Name": f_name(r["product_name"]) if rng.random() < .35 else r["product_name"],
        "Category": f_cat(r["category"], CATEGORY_VARIANTS),
        "Quantity": ws(f_qty(r["quantity"])),
        "Unit Price ($)": ws(f_money(r["unit_price"])),
        "Discount": ws(f_discount(r["discount"])),
        "Unit Cost ($)": ws(f_money(r["unit_cost"])),
        "Payment Method": f_cat(r["payment_method"], PAYMENT_VARIANTS),
        "Ship Mode": f_cat(r["ship_mode"], SHIP_VARIANTS),
        "Customer Rating": f_rating(r["customer_rating"]),
        "Returned": f_bool(r["returned"]),
    }


def main():
    truth = inject_problems(build_truth())
    rows = [format_row(r) for _, r in truth.iterrows()]

    exact_src = rng.choice(len(rows), size=N_EXACT_DUPES, replace=False)
    near_src = rng.choice(len(rows), size=N_NEAR_DUPES, replace=False)
    dupes = [dict(rows[i]) for i in exact_src]                       # identical text
    dupes += [format_row(truth.iloc[i]) for i in near_src]           # same order, re-typed

    raw = pd.DataFrame(rows + dupes)
    raw = raw.sample(frac=1, random_state=SEED).reset_index(drop=True)
    output_path = Path(__file__).resolve().parents[1] / "data" / "raw_retail_sales.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(output_path, index=False)
    print(f"Wrote {output_path}: {raw.shape[0]:,} rows x {raw.shape[1]} columns")


if __name__ == "__main__":
    main()
