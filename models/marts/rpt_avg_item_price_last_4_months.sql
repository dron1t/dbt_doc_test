{{
    config(
        materialized='view'
    )
}}

with recent_sales as (
    select
        product_id,
        product_sk,
        unit_price,
        quantity,
        net_amount,
        order_date
    from {{ ref('fct_sales') }}
    where order_date >= current_date - interval '4 months'
),

product_info as (
    select
        product_id,
        product_name,
        category
    from {{ ref('dim_product') }}
    where is_current = true
),

aggregated as (
    select
        rs.product_id,
        pi.product_name,
        pi.category,
        count(*) as total_items_sold,
        sum(rs.quantity) as total_quantity_sold,
        avg(rs.unit_price) as avg_unit_price,
        min(rs.unit_price) as min_unit_price,
        max(rs.unit_price) as max_unit_price,
        sum(rs.net_amount) as total_revenue,
        min(rs.order_date) as first_sale_date,
        max(rs.order_date) as last_sale_date
    from recent_sales rs
    left join product_info pi on rs.product_id = pi.product_id
    group by rs.product_id, pi.product_name, pi.category
)

select * from aggregated
