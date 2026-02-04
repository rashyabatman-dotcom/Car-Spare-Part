# CarParts Pro - Car Spare Parts E-Commerce Platform

A Flask-based e-commerce website for buying and selling car spare parts. Features search, wishlist, order tracking, seller dashboards, and admin management.

## Overview

CarParts Pro is a comprehensive e-commerce platform built with Flask. It supports buyers (search, wishlist, checkout, order tracking), sellers (dashboard, inventory, analytics), and admins (verification, order management, content management).

## Prereq

- Python 3.8 or higher
- pip (Python package installer)

## How to setup

1. **Navigate to the project directory**

```bash
cd car-spare-part
```

2. **Create and activate a virtual environment**

```bash
# Create virtual environment
python -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Initialize and seed the database**

```bash
python migrations.py init    # Create database tables
python seed.py              # Populate with sample data
```

## How to run

```bash
python app.py
```

Or with Flask CLI:

```bash
flask run --debug
```

The application will be available at **http://localhost:5000**.

**Default accounts after seeding:**

| Role     | Email                  | Password    |
|----------|------------------------|-------------|
| Admin    | admin@carpartspro.com  | admin123    |
| Customer | john.doe@email.com     | password123 |
| Seller   | mike.seller@email.com  | password123 |
