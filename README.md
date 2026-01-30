# dbt_doc_gate

A dbt project for online shop analytics with documentation quality gating.

## Overview

This project implements a **snowflake schema** data warehouse for an online shop, featuring:
- **SCD Type 2** dimension tables for tracking historical changes
- **Fact table** at order line item grain for sales analysis
- **Documentation gating** to enforce quality standards

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         MARTS LAYER                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │ dim_product │    │ fct_sales   │    │dim_customer │         │
│  │   (SCD2)    │◄───│  (grain:    │───►│   (SCD2)    │         │
│  │             │    │ order_item) │    │             │         │
│  └──────▲──────┘    └──────▲──────┘    └──────▲──────┘         │
└─────────┼──────────────────┼──────────────────┼─────────────────┘
          │                  │                  │
┌─────────┼──────────────────┼──────────────────┼─────────────────┐
│         │           SNAPSHOTS                 │                 │
│  ┌──────┴──────┐                       ┌──────┴──────┐         │
│  │snap_products│                       │snap_customers│        │
│  └──────▲──────┘                       └──────▲──────┘         │
└─────────┼──────────────────────────────────────┼────────────────┘
          │                                      │
┌─────────┼──────────────────────────────────────┼────────────────┐
│         │           STAGING LAYER              │                │
│  ┌──────┴───────┐  ┌────────────┐  ┌──────────┴──┐             │
│  │stg_products  │  │ stg_orders │  │stg_customers│             │
│  └──────────────┘  │stg_order_  │  └─────────────┘             │
│                    │   items    │                               │
│                    └────────────┘                               │
└─────────────────────────────────────────────────────────────────┘
          ▲                  ▲                  ▲
          │                  │                  │
┌─────────┴──────────────────┴──────────────────┴─────────────────┐
│                     RAW SOURCE (PostgreSQL)                      │
│         products | customers | orders | order_items              │
└──────────────────────────────────────────────────────────────────┘
```

## Setup

### Prerequisites
- Python 3.10+
- PostgreSQL database
- Poetry for dependency management

### Installation

```bash
# Install dependencies
poetry install

# Install dbt packages
poetry run dbt deps

# Copy and configure profiles
cp profiles.yml.example ~/.dbt/profiles.yml
# Edit ~/.dbt/profiles.yml with your database credentials

# Verify connection
poetry run dbt debug
```

## Usage

```bash
# Run all models
poetry run dbt run

# Run and test
poetry run dbt build

# Generate documentation
poetry run dbt docs generate
poetry run dbt docs serve

# Run specific layers
poetry run dbt run -s staging.*
poetry run dbt run -s marts.*

# Run snapshots for SCD2
poetry run dbt snapshot
```

## Models

| Model | Type | Description | Fields |
|-------|------|-------------|--------|
| `dim_product` | Dimension (SCD2) | Product catalog with pricing history | 14 |
| `dim_customer` | Dimension (SCD2) | Customer profiles with change tracking | 13 |
| `fct_sales` | Fact | Sales transactions at line item grain | ~20 |

## Documentation Gate

This project enforces documentation standards:
- ✅ All models must have descriptions
- ✅ All mart-layer columns must be documented
- ✅ Primary keys must have `unique` + `not_null` tests

## License

Internal use only.
