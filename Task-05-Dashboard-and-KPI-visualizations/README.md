# KPI Dashboard Dataset (synthetic)

Fictional online retailer selling across 10 countries. All data is synthetic, in USD, covering **Jan 2024 – Nov 2026** (35 months).

## Files

| File | Rows | What it is |
|---|---|---|
| `orders.csv` | 33,295 | One row per order (fact table) |
| `customers.csv` | 9,615 | One row per customer: signup, channel, segment, location, churn date |
| `marketing_spend.csv` | 2,100 | Monthly spend and new customers by channel and country (for CAC) |
| `monthly_kpi_summary.csv` | 35 | Pre-computed monthly KPIs, use it as an answer key to check your own measures |
| `dashboard_master.csv` | 33,295 | `orders` joined with `customers` in one flat table (easiest for Streamlit/Plotly) |

## Columns

**orders.csv**: `order_id`, `order_date`, `customer_id`, `product_category`, `product_sub_category`, `product_name`, `quantity`, `unit_price`, `discount_pct`, `gross_revenue`, `discount_amount`, `net_revenue`, `cogs`, `gross_profit`, `order_status` (Completed / Returned / Cancelled)

**customers.csv**: `customer_id`, `signup_date`, `acquisition_channel`, `segment`, `country`, `iso3_code`, `region`, `state_province`, `city`, `latitude`, `longitude`, `churn_date` (blank if still active), `customer_status` (Active / Churned)

**marketing_spend.csv**: `month` (first day of month), `acquisition_channel`, `country`, `region`, `marketing_spend`, `new_customers`

## KPI definitions

| KPI | Definition |
|---|---|
| Revenue | `SUM(net_revenue)` where `order_status = "Completed"` |
| Average Order Value | Revenue ÷ number of Completed orders |
| Customer Acquisition Cost | `SUM(marketing_spend)` ÷ `SUM(new_customers)` |
| Churn Rate (monthly) | Customers whose `churn_date` falls in the month ÷ customers active at the start of that month |

Drill-down paths to try: Year → Quarter → Month, Region → Country → City, Category → Sub-category → Product.

## Relationships (Power BI / Tableau)

- `orders[customer_id]` → `customers[customer_id]` (many-to-one)
- Add a calendar table and link `orders[order_date]`, `customers[signup_date]` and `marketing_spend[month]` to it
- CAC slices by channel, country and region come from `marketing_spend` itself, since spend isn't tied to individual customers

## Stories hidden in the data (things for your dashboard to surface)

- Strong Q4 seasonality, peaking in November, where AOV dips because of heavier discounting
- Churn jumps from about 4% to about 7% in Sep–Nov 2025 (a "price increase" period)
- Churn eases from Mar 2026 onward (a "loyalty program" period)
- Paid Search and Paid Social CAC creep upward over time, and Paid Social customers churn the most
- Referral and Organic Search customers are the cheapest and stickiest
- Small Business and Corporate segments churn less and have larger orders
- Apparel has the highest return rate
