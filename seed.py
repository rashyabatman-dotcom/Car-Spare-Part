"""
============================================================
DATABASE SEEDER FOR CAR SPARE PARTS E-COMMERCE
============================================================

This file seeds the database with comprehensive sample data to make the
application fully functional for testing and demonstration.

For beginners:
- Seeding populates your database with initial/sample data
- This is useful for development, testing, and demos
- Real production data would come from actual users

Run this file to populate the database:
    python seed.py

Or use the migrations utility:
    python migrations.py seed
============================================================
"""

import os
import sys
import random
from datetime import datetime, timedelta

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import (
    db, User, UserPreference, Seller, CarBrand, CarModel,
    PartCategory, SparePart, Order, OrderItem, OrderStatusHistory,
    Review, Cart, CartItem, part_compatibility
)


def seed_database():
    """
    Main seeding function that populates all tables.
    """
    print("=" * 60)
    print("SEEDING DATABASE - CarParts Pro")
    print("=" * 60)
    
    # Seed in order (respecting foreign key dependencies)
    seed_admin_user()
    seed_categories()
    seed_car_brands()
    seed_car_models()
    seed_users()
    seed_sellers()
    seed_spare_parts()
    seed_sample_orders()
    seed_sample_reviews()
    
    print("\n" + "=" * 60)
    print("✓ DATABASE SEEDING COMPLETE!")
    print("=" * 60)
    print("\nYou can now log in with:")
    print("  Admin:    admin@carpartspro.com / admin123")
    print("  Customer: john.doe@email.com / password123")
    print("  Seller:   mike.seller@email.com / password123")


def seed_admin_user():
    """Create the admin user."""
    print("\n[1/9] Seeding admin user...")
    
    admin = User.query.filter_by(email='admin@carpartspro.com').first()
    if not admin:
        admin = User(
            email='admin@carpartspro.com',
            first_name='Admin',
            last_name='User',
            phone='+1-555-0100',
            address='123 Admin Street',
            city='New York',
            country='US',
            postal_code='10001',
            role='admin',
            is_verified=True,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("  ✓ Admin user created")
    else:
        print("  - Admin user already exists")


def seed_categories():
    """Create part categories with subcategories."""
    print("\n[2/9] Seeding categories...")
    
    # Check if categories already exist
    if PartCategory.query.count() > 0:
        print("  - Categories already exist")
        return
    
    categories_data = [
        # Main categories with their subcategories
        {
            'name': 'Engine Parts',
            'slug': 'engine-parts',
            'description': 'Engine components, accessories, and replacement parts',
            'display_order': 1,
            'subcategories': [
                ('Air Filters', 'air-filters', 'Air filtration systems'),
                ('Oil Filters', 'oil-filters', 'Engine oil filters'),
                ('Spark Plugs', 'spark-plugs', 'Ignition spark plugs'),
                ('Timing Belts', 'timing-belts', 'Engine timing belts and chains'),
                ('Gaskets', 'gaskets', 'Engine gaskets and seals'),
                ('Engine Mounts', 'engine-mounts', 'Engine mounting brackets'),
            ]
        },
        {
            'name': 'Brakes',
            'slug': 'brakes',
            'description': 'Brake system components for safe stopping',
            'display_order': 2,
            'subcategories': [
                ('Brake Pads', 'brake-pads', 'Front and rear brake pads'),
                ('Brake Rotors', 'brake-rotors', 'Brake disc rotors'),
                ('Brake Calipers', 'brake-calipers', 'Brake caliper assemblies'),
                ('Brake Lines', 'brake-lines', 'Hydraulic brake lines'),
                ('Master Cylinders', 'master-cylinders', 'Brake master cylinders'),
            ]
        },
        {
            'name': 'Suspension',
            'slug': 'suspension',
            'description': 'Suspension and steering system parts',
            'display_order': 3,
            'subcategories': [
                ('Shock Absorbers', 'shock-absorbers', 'Shocks and struts'),
                ('Springs', 'springs', 'Coil and leaf springs'),
                ('Control Arms', 'control-arms', 'Suspension control arms'),
                ('Ball Joints', 'ball-joints', 'Steering ball joints'),
                ('Tie Rods', 'tie-rods', 'Steering tie rod ends'),
            ]
        },
        {
            'name': 'Electrical',
            'slug': 'electrical',
            'description': 'Electrical components and wiring',
            'display_order': 4,
            'subcategories': [
                ('Batteries', 'batteries', 'Car batteries'),
                ('Alternators', 'alternators', 'Charging system alternators'),
                ('Starters', 'starters', 'Engine starter motors'),
                ('Sensors', 'sensors', 'Electronic sensors'),
                ('Lighting', 'lighting', 'Headlights, taillights, and bulbs'),
                ('Fuses & Relays', 'fuses-relays', 'Electrical fuses and relays'),
            ]
        },
        {
            'name': 'Body Parts',
            'slug': 'body-parts',
            'description': 'Exterior body panels and trim pieces',
            'display_order': 5,
            'subcategories': [
                ('Bumpers', 'bumpers', 'Front and rear bumpers'),
                ('Fenders', 'fenders', 'Wheel fenders'),
                ('Hoods', 'hoods', 'Engine hoods'),
                ('Mirrors', 'mirrors', 'Side mirrors'),
                ('Grilles', 'grilles', 'Front grilles'),
                ('Door Panels', 'door-panels', 'Door skin panels'),
            ]
        },
        {
            'name': 'Interior',
            'slug': 'interior',
            'description': 'Interior components and accessories',
            'display_order': 6,
            'subcategories': [
                ('Seats', 'seats', 'Car seats and covers'),
                ('Dashboard', 'dashboard', 'Dashboard components'),
                ('Carpets', 'carpets', 'Floor mats and carpets'),
                ('Steering Wheels', 'steering-wheels', 'Steering wheel assemblies'),
                ('Console Parts', 'console-parts', 'Center console components'),
            ]
        },
        {
            'name': 'Transmission',
            'slug': 'transmission',
            'description': 'Transmission and drivetrain parts',
            'display_order': 7,
            'subcategories': [
                ('Clutch Kits', 'clutch-kits', 'Complete clutch assemblies'),
                ('Transmission Filters', 'transmission-filters', 'Automatic transmission filters'),
                ('CV Joints', 'cv-joints', 'Constant velocity joints'),
                ('Driveshafts', 'driveshafts', 'Drive shaft assemblies'),
                ('Differentials', 'differentials', 'Differential parts'),
            ]
        },
        {
            'name': 'Cooling System',
            'slug': 'cooling-system',
            'description': 'Radiators, fans, and cooling components',
            'display_order': 8,
            'subcategories': [
                ('Radiators', 'radiators', 'Engine radiators'),
                ('Water Pumps', 'water-pumps', 'Cooling system water pumps'),
                ('Thermostats', 'thermostats', 'Engine thermostats'),
                ('Cooling Fans', 'cooling-fans', 'Radiator fans'),
                ('Hoses', 'hoses', 'Coolant hoses'),
            ]
        },
        {
            'name': 'Exhaust System',
            'slug': 'exhaust-system',
            'description': 'Exhaust manifolds, catalytic converters, and mufflers',
            'display_order': 9,
            'subcategories': [
                ('Mufflers', 'mufflers', 'Exhaust mufflers'),
                ('Catalytic Converters', 'catalytic-converters', 'Emission control catalysts'),
                ('Exhaust Manifolds', 'exhaust-manifolds', 'Engine exhaust manifolds'),
                ('Exhaust Pipes', 'exhaust-pipes', 'Exhaust pipe sections'),
                ('O2 Sensors', 'o2-sensors', 'Oxygen sensors'),
            ]
        },
        {
            'name': 'Fuel System',
            'slug': 'fuel-system',
            'description': 'Fuel delivery and injection components',
            'display_order': 10,
            'subcategories': [
                ('Fuel Pumps', 'fuel-pumps', 'Electric and mechanical fuel pumps'),
                ('Fuel Injectors', 'fuel-injectors', 'Fuel injection nozzles'),
                ('Fuel Filters', 'fuel-filters', 'Inline fuel filters'),
                ('Carburetors', 'carburetors', 'Carburetor assemblies'),
                ('Fuel Tanks', 'fuel-tanks', 'Gas tanks'),
            ]
        },
    ]
    
    for cat_data in categories_data:
        # Create main category
        main_cat = PartCategory(
            name=cat_data['name'],
            slug=cat_data['slug'],
            description=cat_data['description'],
            display_order=cat_data['display_order'],
            is_active=True
        )
        db.session.add(main_cat)
        db.session.flush()  # Get the ID
        
        # Create subcategories
        for sub_name, sub_slug, sub_desc in cat_data['subcategories']:
            sub_cat = PartCategory(
                name=sub_name,
                slug=sub_slug,
                description=sub_desc,
                parent_id=main_cat.id,
                is_active=True
            )
            db.session.add(sub_cat)
    
    db.session.commit()
    print(f"  ✓ Created {len(categories_data)} main categories with subcategories")


def seed_car_brands():
    """Create car brands."""
    print("\n[3/9] Seeding car brands...")
    
    if CarBrand.query.count() > 0:
        print("  - Car brands already exist")
        return
    
    brands_data = [
        # German brands
        ('BMW', 'Germany'),
        ('Mercedes-Benz', 'Germany'),
        ('Audi', 'Germany'),
        ('Volkswagen', 'Germany'),
        ('Porsche', 'Germany'),
        ('Opel', 'Germany'),
        
        # Japanese brands
        ('Toyota', 'Japan'),
        ('Honda', 'Japan'),
        ('Nissan', 'Japan'),
        ('Mazda', 'Japan'),
        ('Subaru', 'Japan'),
        ('Mitsubishi', 'Japan'),
        ('Lexus', 'Japan'),
        ('Suzuki', 'Japan'),
        
        # American brands
        ('Ford', 'USA'),
        ('Chevrolet', 'USA'),
        ('Dodge', 'USA'),
        ('Jeep', 'USA'),
        ('GMC', 'USA'),
        ('Tesla', 'USA'),
        ('Cadillac', 'USA'),
        
        # Korean brands
        ('Hyundai', 'South Korea'),
        ('Kia', 'South Korea'),
        
        # Italian brands
        ('Fiat', 'Italy'),
        ('Alfa Romeo', 'Italy'),
        
        # French brands
        ('Peugeot', 'France'),
        ('Renault', 'France'),
        ('Citroen', 'France'),
        
        # British brands
        ('Land Rover', 'UK'),
        ('Jaguar', 'UK'),
        ('Mini', 'UK'),
        
        # Swedish brands
        ('Volvo', 'Sweden'),
    ]
    
    for name, country in brands_data:
        brand = CarBrand(
            name=name,
            country_of_origin=country,
            is_active=True
        )
        db.session.add(brand)
    
    db.session.commit()
    print(f"  ✓ Created {len(brands_data)} car brands")


def seed_car_models():
    """Create car models for each brand."""
    print("\n[4/9] Seeding car models...")
    
    if CarModel.query.count() > 0:
        print("  - Car models already exist")
        return
    
    # Get brand IDs
    brands = {brand.name: brand.id for brand in CarBrand.query.all()}
    
    models_data = [
        # BMW models
        ('BMW', '3 Series E46', 'E46', 1998, 2006, '1.8L I4, 2.0L I4, 2.5L I6, 3.0L I6'),
        ('BMW', '3 Series E90', 'E90', 2005, 2011, '2.0L I4, 2.5L I6, 3.0L I6, 3.0L I6 Twin-Turbo'),
        ('BMW', '3 Series F30', 'F30', 2011, 2019, '1.5L I3, 2.0L I4, 3.0L I6'),
        ('BMW', '5 Series E39', 'E39', 1995, 2003, '2.0L I6, 2.5L I6, 3.0L I6, 4.4L V8'),
        ('BMW', '5 Series E60', 'E60', 2003, 2010, '2.5L I6, 3.0L I6, 4.8L V8'),
        ('BMW', 'X3 E83', 'E83', 2003, 2010, '2.0L I4, 2.5L I6, 3.0L I6'),
        ('BMW', 'X5 E53', 'E53', 1999, 2006, '3.0L I6, 4.4L V8, 4.6L V8'),
        ('BMW', 'X5 E70', 'E70', 2006, 2013, '3.0L I6, 4.4L V8 Twin-Turbo'),
        
        # Mercedes models
        ('Mercedes-Benz', 'C-Class W203', 'W203', 2000, 2007, '1.8L I4 Kompressor, 2.6L V6, 3.2L V6'),
        ('Mercedes-Benz', 'C-Class W204', 'W204', 2007, 2014, '1.8L I4, 3.0L V6, 3.5L V6'),
        ('Mercedes-Benz', 'E-Class W211', 'W211', 2002, 2009, '2.1L I4, 3.0L V6, 3.5L V6, 5.0L V8'),
        ('Mercedes-Benz', 'E-Class W212', 'W212', 2009, 2016, '2.1L I4, 3.0L V6, 3.5L V6'),
        ('Mercedes-Benz', 'S-Class W220', 'W220', 1998, 2005, '3.2L V6, 4.3L V8, 5.0L V8, 5.5L V12'),
        ('Mercedes-Benz', 'ML W163', 'W163', 1997, 2005, '2.7L I5, 3.2L V6, 4.3L V8, 5.0L V8'),
        ('Mercedes-Benz', 'ML W164', 'W164', 2005, 2011, '3.0L V6, 3.5L V6, 5.0L V8, 6.3L V8'),
        
        # Audi models
        ('Audi', 'A4 B6', 'B6', 2000, 2005, '1.8T I4, 2.0L I4, 3.0L V6'),
        ('Audi', 'A4 B7', 'B7', 2004, 2008, '1.8T I4, 2.0T I4, 3.2L V6'),
        ('Audi', 'A4 B8', 'B8', 2008, 2016, '1.8T I4, 2.0T I4, 3.0T V6'),
        ('Audi', 'A6 C5', 'C5', 1997, 2004, '1.8T I4, 2.7T V6, 3.0L V6, 4.2L V8'),
        ('Audi', 'A6 C6', 'C6', 2004, 2011, '2.0T I4, 3.0T V6, 3.2L V6, 4.2L V8'),
        ('Audi', 'Q5', 'Q5', 2008, 2017, '2.0T I4, 3.0T V6'),
        ('Audi', 'Q7 4L', '4L', 2006, 2015, '3.0T V6, 3.6L V6, 4.2L V8'),
        
        # Volkswagen models
        ('Volkswagen', 'Golf MK4', 'MK4', 1997, 2003, '1.4L I4, 1.6L I4, 1.8T I4, 2.0L I4, 2.8L VR6'),
        ('Volkswagen', 'Golf MK5', 'MK5', 2003, 2008, '1.4L I4, 1.6L I4, 2.0L I4, 2.0T I4'),
        ('Volkswagen', 'Golf MK6', 'MK6', 2008, 2012, '1.2T I4, 1.4T I4, 1.6L I4, 2.0T I4'),
        ('Volkswagen', 'Golf MK7', 'MK7', 2012, 2019, '1.2T I4, 1.4T I4, 2.0T I4'),
        ('Volkswagen', 'Passat B5', 'B5', 1997, 2005, '1.6L I4, 1.8T I4, 2.0L I4, 2.8L V6'),
        ('Volkswagen', 'Passat B6', 'B6', 2005, 2010, '1.6L I4, 1.8T I4, 2.0T I4, 3.2L V6'),
        ('Volkswagen', 'Jetta MK5', 'MK5', 2005, 2010, '1.6L I4, 1.9L TDI, 2.0T I4, 2.5L I5'),
        ('Volkswagen', 'Tiguan 5N', '5N', 2007, 2016, '1.4T I4, 2.0T I4'),
        
        # Porsche models
        ('Porsche', '911 996', '996', 1997, 2004, '3.4L Flat-6, 3.6L Flat-6'),
        ('Porsche', '911 997', '997', 2004, 2012, '3.6L Flat-6, 3.8L Flat-6'),
        ('Porsche', 'Cayenne 955', '955', 2002, 2010, '3.2L V6, 4.5L V8, 4.8L V8'),
        ('Porsche', 'Boxster 987', '987', 2004, 2012, '2.7L Flat-6, 2.9L Flat-6, 3.4L Flat-6'),
        
        # Opel models
        ('Opel', 'Astra H', 'H', 2004, 2010, '1.4L I4, 1.6L I4, 1.8L I4, 2.0T I4'),
        ('Opel', 'Corsa D', 'D', 2006, 2014, '1.0L I3, 1.2L I4, 1.4L I4, 1.6T I4'),
        ('Opel', 'Insignia A', 'A', 2008, 2017, '1.6T I4, 2.0T I4, 2.8T V6'),
        
        # Toyota models
        ('Toyota', 'Camry XV30', 'XV30', 2001, 2006, '2.4L I4, 3.0L V6'),
        ('Toyota', 'Camry XV40', 'XV40', 2006, 2011, '2.4L I4, 2.5L I4, 3.5L V6'),
        ('Toyota', 'Camry XV50', 'XV50', 2011, 2017, '2.5L I4, 3.5L V6'),
        ('Toyota', 'Corolla E120', 'E120', 2002, 2007, '1.4L I4, 1.6L I4, 1.8L I4'),
        ('Toyota', 'Corolla E140', 'E140', 2006, 2013, '1.6L I4, 1.8L I4, 2.4L I4'),
        ('Toyota', 'RAV4 XA20', 'XA20', 2000, 2005, '2.0L I4, 2.4L I4'),
        ('Toyota', 'RAV4 XA30', 'XA30', 2005, 2012, '2.4L I4, 2.5L I4, 3.5L V6'),
        ('Toyota', 'Land Cruiser 100', 'J100', 1998, 2007, '4.2L I6, 4.7L V8'),
        ('Toyota', 'Prius Gen2', 'XW20', 2003, 2009, '1.5L I4 Hybrid'),
        ('Toyota', 'Highlander XU20', 'XU20', 2000, 2007, '2.4L I4, 3.0L V6, 3.3L V6'),
        
        # Honda models
        ('Honda', 'Civic EK', 'EK', 1996, 2000, '1.4L I4, 1.5L I4, 1.6L I4'),
        ('Honda', 'Civic EP/ES', 'EP/ES', 2001, 2005, '1.3L I4, 1.4L I4, 1.7L I4, 2.0L I4'),
        ('Honda', 'Civic FD/FA', 'FD/FA', 2006, 2011, '1.3L I4, 1.8L I4, 2.0L I4'),
        ('Honda', 'Civic FB/FG', 'FB/FG', 2011, 2015, '1.8L I4, 2.0L I4, 2.4L I4'),
        ('Honda', 'Accord CL/CM', 'CL/CM', 2002, 2008, '2.0L I4, 2.4L I4, 3.0L V6'),
        ('Honda', 'Accord CP/CU', 'CP/CU', 2008, 2012, '2.0L I4, 2.4L I4, 3.5L V6'),
        ('Honda', 'CR-V RD', 'RD', 2001, 2006, '2.0L I4, 2.4L I4'),
        ('Honda', 'CR-V RE', 'RE', 2006, 2011, '2.0L I4, 2.4L I4'),
        ('Honda', 'Fit GD', 'GD', 2001, 2008, '1.3L I4, 1.5L I4'),
        ('Honda', 'Pilot YF1', 'YF1', 2002, 2008, '3.5L V6'),
        
        # Nissan models
        ('Nissan', 'Altima L31', 'L31', 2002, 2006, '2.5L I4, 3.5L V6'),
        ('Nissan', 'Altima L32', 'L32', 2007, 2012, '2.5L I4, 3.5L V6'),
        ('Nissan', 'Maxima A34', 'A34', 2003, 2008, '3.5L V6'),
        ('Nissan', 'Pathfinder R51', 'R51', 2004, 2012, '4.0L V6, 5.6L V8'),
        ('Nissan', '350Z Z33', 'Z33', 2002, 2009, '3.5L V6'),
        ('Nissan', 'Sentra B15', 'B15', 2000, 2006, '1.8L I4, 2.0L I4, 2.5L I4'),
        ('Nissan', 'Murano Z50', 'Z50', 2003, 2008, '3.5L V6'),
        ('Nissan', 'Rogue S35', 'S35', 2007, 2013, '2.5L I4'),
        
        # Mazda models
        ('Mazda', 'Mazda3 BK', 'BK', 2003, 2009, '1.6L I4, 2.0L I4, 2.3L I4'),
        ('Mazda', 'Mazda3 BL', 'BL', 2009, 2013, '1.6L I4, 2.0L I4, 2.5L I4'),
        ('Mazda', 'Mazda6 GG', 'GG', 2002, 2008, '2.0L I4, 2.3L I4, 3.0L V6'),
        ('Mazda', 'CX-7', 'ER', 2006, 2012, '2.3T I4, 2.5L I4'),
        ('Mazda', 'MX-5 NC', 'NC', 2005, 2015, '1.8L I4, 2.0L I4'),
        ('Mazda', 'RX-8', 'SE3P', 2003, 2012, '1.3L Rotary'),
        
        # Subaru models
        ('Subaru', 'Impreza GD', 'GD', 2000, 2007, '1.6L Flat-4, 2.0L Flat-4, 2.5L Flat-4'),
        ('Subaru', 'Impreza GE/GH', 'GE/GH', 2007, 2014, '1.5L Flat-4, 2.0L Flat-4, 2.5L Flat-4'),
        ('Subaru', 'Legacy BL/BP', 'BL/BP', 2003, 2009, '2.0L Flat-4, 2.5L Flat-4, 3.0L Flat-6'),
        ('Subaru', 'Forester SG', 'SG', 2002, 2008, '2.0L Flat-4, 2.5L Flat-4'),
        ('Subaru', 'Outback BP', 'BP', 2003, 2009, '2.5L Flat-4, 3.0L Flat-6'),
        
        # Mitsubishi models
        ('Mitsubishi', 'Lancer CS', 'CS', 2000, 2007, '1.6L I4, 2.0L I4, 2.4L I4'),
        ('Mitsubishi', 'Lancer CY', 'CY', 2007, 2017, '1.5L I4, 1.8L I4, 2.0L I4, 2.0T I4'),
        ('Mitsubishi', 'Outlander CW', 'CW', 2006, 2012, '2.4L I4, 3.0L V6'),
        ('Mitsubishi', 'Pajero V80', 'V80', 2006, 2021, '3.0L V6, 3.2L I4 Diesel, 3.8L V6'),
        ('Mitsubishi', 'Eclipse 4G', '4G', 2006, 2012, '2.4L I4, 3.8L V6'),
        
        # Lexus models
        ('Lexus', 'IS XE20', 'XE20', 2005, 2013, '2.5L V6, 3.5L V6'),
        ('Lexus', 'ES XV40', 'XV40', 2006, 2012, '3.5L V6'),
        ('Lexus', 'RX XU30', 'XU30', 2003, 2009, '3.3L V6, 3.5L V6'),
        ('Lexus', 'GS S190', 'S190', 2005, 2012, '3.0L V6, 3.5L V6, 4.3L V8'),
        
        # Suzuki models
        ('Suzuki', 'Swift ZC', 'ZC', 2004, 2010, '1.3L I4, 1.5L I4, 1.6L I4'),
        ('Suzuki', 'Grand Vitara JT', 'JT', 2005, 2015, '1.6L I4, 2.0L I4, 2.4L I4, 2.7L V6'),
        ('Suzuki', 'SX4', 'GY', 2006, 2014, '1.6L I4, 2.0L I4'),
        
        # Ford models
        ('Ford', 'F-150 11th Gen', '11th Gen', 2004, 2008, '4.2L V6, 4.6L V8, 5.4L V8'),
        ('Ford', 'F-150 12th Gen', '12th Gen', 2009, 2014, '3.5L V6, 3.7L V6, 5.0L V8, 6.2L V8'),
        ('Ford', 'Mustang S197', 'S197', 2005, 2014, '3.7L V6, 4.0L V6, 4.6L V8, 5.0L V8'),
        ('Ford', 'Focus MK2', 'MK2', 2004, 2011, '1.4L I4, 1.6L I4, 1.8L I4, 2.0L I4'),
        ('Ford', 'Focus MK3', 'MK3', 2011, 2018, '1.0L I3, 1.6L I4, 2.0L I4'),
        ('Ford', 'Explorer 4th Gen', '4th Gen', 2006, 2010, '4.0L V6, 4.6L V8'),
        ('Ford', 'Escape 2nd Gen', '2nd Gen', 2008, 2012, '2.5L I4, 3.0L V6'),
        ('Ford', 'Fusion 1st Gen', '1st Gen', 2006, 2012, '2.3L I4, 2.5L I4, 3.0L V6'),
        
        # Chevrolet models
        ('Chevrolet', 'Silverado 2nd Gen', '2nd Gen', 2007, 2013, '4.3L V6, 4.8L V8, 5.3L V8, 6.0L V8'),
        ('Chevrolet', 'Malibu 7th Gen', '7th Gen', 2008, 2012, '2.4L I4, 3.5L V6'),
        ('Chevrolet', 'Camaro 5th Gen', '5th Gen', 2010, 2015, '3.6L V6, 6.2L V8'),
        ('Chevrolet', 'Cruze', 'J300', 2008, 2016, '1.4T I4, 1.6L I4, 1.8L I4'),
        ('Chevrolet', 'Equinox 2nd Gen', '2nd Gen', 2010, 2017, '2.4L I4, 3.0L V6, 3.6L V6'),
        ('Chevrolet', 'Impala 10th Gen', '10th Gen', 2006, 2013, '3.5L V6, 3.9L V6'),
        ('Chevrolet', 'Tahoe 3rd Gen', '3rd Gen', 2007, 2014, '4.8L V8, 5.3L V8, 6.2L V8'),
        
        # Dodge models
        ('Dodge', 'Charger LX', 'LX', 2006, 2010, '2.7L V6, 3.5L V6, 5.7L V8, 6.1L V8'),
        ('Dodge', 'Challenger LC', 'LC', 2008, 2014, '3.6L V6, 5.7L V8, 6.4L V8'),
        ('Dodge', 'Ram 4th Gen', '4th Gen', 2009, 2018, '3.6L V6, 5.7L V8, 6.4L V8'),
        ('Dodge', 'Grand Caravan 5th Gen', '5th Gen', 2008, 2020, '3.6L V6'),
        ('Dodge', 'Durango 3rd Gen', '3rd Gen', 2011, 2021, '3.6L V6, 5.7L V8'),
        
        # Jeep models
        ('Jeep', 'Wrangler JK', 'JK', 2007, 2018, '2.8L I4, 3.6L V6, 3.8L V6'),
        ('Jeep', 'Grand Cherokee WK', 'WK', 2005, 2010, '3.7L V6, 4.7L V8, 5.7L V8, 6.1L V8'),
        ('Jeep', 'Grand Cherokee WK2', 'WK2', 2010, 2021, '3.0L V6, 3.6L V6, 5.7L V8, 6.4L V8'),
        ('Jeep', 'Cherokee KL', 'KL', 2014, 2022, '2.0T I4, 2.4L I4, 3.2L V6'),
        ('Jeep', 'Compass MK', 'MK', 2007, 2017, '2.0L I4, 2.4L I4'),
        
        # GMC models
        ('GMC', 'Sierra 2nd Gen', '2nd Gen', 2007, 2013, '4.3L V6, 4.8L V8, 5.3L V8, 6.2L V8'),
        ('GMC', 'Yukon 3rd Gen', '3rd Gen', 2007, 2014, '4.8L V8, 5.3L V8, 6.2L V8'),
        ('GMC', 'Acadia 1st Gen', '1st Gen', 2007, 2016, '3.6L V6'),
        ('GMC', 'Terrain 1st Gen', '1st Gen', 2010, 2017, '2.4L I4, 3.0L V6'),
        
        # Cadillac models
        ('Cadillac', 'CTS 2nd Gen', '2nd Gen', 2008, 2014, '2.8L V6, 3.0L V6, 3.6L V6, 6.2L V8'),
        ('Cadillac', 'Escalade 3rd Gen', '3rd Gen', 2007, 2014, '6.2L V8'),
        ('Cadillac', 'SRX 2nd Gen', '2nd Gen', 2010, 2016, '2.8T V6, 3.0L V6, 3.6L V6'),
        
        # Tesla models
        ('Tesla', 'Model S', 'Model S', 2012, 2021, 'Electric Motor'),
        ('Tesla', 'Model X', 'Model X', 2015, 2021, 'Electric Motor'),
        ('Tesla', 'Model 3', 'Model 3', 2017, 2023, 'Electric Motor'),
        
        # Hyundai models
        ('Hyundai', 'Sonata NF', 'NF', 2004, 2010, '2.0L I4, 2.4L I4, 3.3L V6'),
        ('Hyundai', 'Sonata YF', 'YF', 2009, 2014, '2.0T I4, 2.4L I4'),
        ('Hyundai', 'Tucson JM', 'JM', 2004, 2009, '2.0L I4, 2.7L V6'),
        ('Hyundai', 'Tucson LM', 'LM', 2009, 2015, '2.0L I4, 2.4L I4'),
        ('Hyundai', 'Santa Fe CM', 'CM', 2006, 2012, '2.2L I4, 2.4L I4, 2.7L V6, 3.5L V6'),
        ('Hyundai', 'Elantra HD', 'HD', 2006, 2010, '1.6L I4, 2.0L I4'),
        ('Hyundai', 'Elantra MD', 'MD', 2010, 2015, '1.8L I4, 2.0L I4'),
        ('Hyundai', 'Genesis BH', 'BH', 2008, 2014, '3.3L V6, 3.8L V6, 4.6L V8'),
        
        # Kia models
        ('Kia', 'Sorento XM', 'XM', 2009, 2014, '2.4L I4, 3.5L V6'),
        ('Kia', 'Sportage SL', 'SL', 2010, 2015, '1.6L I4, 2.0L I4, 2.4L I4'),
        ('Kia', 'Optima TF', 'TF', 2010, 2015, '2.0T I4, 2.4L I4'),
        ('Kia', 'Forte TD', 'TD', 2008, 2013, '1.6L I4, 2.0L I4, 2.4L I4'),
        ('Kia', 'Soul AM', 'AM', 2008, 2013, '1.6L I4, 2.0L I4'),
        ('Kia', 'Rio UB', 'UB', 2011, 2017, '1.4L I4, 1.6L I4'),
        
        # Fiat models
        ('Fiat', '500', '312', 2007, 2015, '0.9L I2, 1.2L I4, 1.4L I4'),
        ('Fiat', 'Punto Evo', '199', 2009, 2012, '1.2L I4, 1.4L I4, 1.6L I4'),
        ('Fiat', 'Bravo', '198', 2007, 2014, '1.4L I4, 1.6L I4, 1.9L I4'),
        ('Fiat', 'Panda', '169', 2003, 2012, '1.1L I4, 1.2L I4, 1.4L I4'),
        
        # Alfa Romeo models
        ('Alfa Romeo', '159', '939', 2005, 2011, '1.8L I4, 1.9L I4, 2.2L I4, 3.2L V6'),
        ('Alfa Romeo', 'Giulietta', '940', 2010, 2020, '1.4T I4, 1.6L I4, 1.75T I4, 2.0L I4'),
        ('Alfa Romeo', 'MiTo', '955', 2008, 2018, '1.3L I4, 1.4L I4, 1.6L I4'),
        
        # Peugeot models
        ('Peugeot', '206', 'T1', 1998, 2012, '1.1L I4, 1.4L I4, 1.6L I4, 2.0L I4'),
        ('Peugeot', '207', 'A7', 2006, 2014, '1.4L I4, 1.6L I4, 1.6T I4'),
        ('Peugeot', '308', 'T7', 2007, 2013, '1.4L I4, 1.6L I4, 1.6T I4, 2.0L I4'),
        ('Peugeot', '3008', 'T8', 2009, 2016, '1.6L I4, 1.6T I4, 2.0L I4'),
        ('Peugeot', '508', 'W2', 2010, 2018, '1.6L I4, 1.6T I4, 2.0L I4, 2.2L I4'),
        
        # Renault models
        ('Renault', 'Clio III', 'BR/CR', 2005, 2012, '1.2L I4, 1.4L I4, 1.5L I4, 1.6L I4, 2.0L I4'),
        ('Renault', 'Megane II', 'M', 2002, 2009, '1.4L I4, 1.5L I4, 1.6L I4, 2.0L I4'),
        ('Renault', 'Megane III', 'Z', 2008, 2016, '1.4T I4, 1.5L I4, 1.6L I4, 2.0L I4'),
        ('Renault', 'Scenic II', 'JM', 2003, 2009, '1.4L I4, 1.5L I4, 1.6L I4, 2.0L I4'),
        ('Renault', 'Laguna III', 'T', 2007, 2015, '1.5L I4, 2.0L I4, 2.0T I4, 3.0L V6'),
        
        # Citroen models
        ('Citroen', 'C3', 'FC', 2002, 2009, '1.1L I4, 1.4L I4, 1.6L I4'),
        ('Citroen', 'C4', 'B5', 2004, 2010, '1.4L I4, 1.6L I4, 2.0L I4'),
        ('Citroen', 'C5', 'X7', 2008, 2017, '1.6L I4, 1.6T I4, 2.0L I4, 3.0L V6'),
        ('Citroen', 'DS3', 'A55', 2009, 2016, '1.2L I3, 1.4L I4, 1.6L I4, 1.6T I4'),
        
        # Land Rover models
        ('Land Rover', 'Range Rover L322', 'L322', 2002, 2012, '4.2L V8, 4.4L V8, 5.0L V8'),
        ('Land Rover', 'Range Rover Sport L320', 'L320', 2005, 2013, '3.0L V6, 4.2L V8, 4.4L V8, 5.0L V8'),
        ('Land Rover', 'Discovery 3', 'L319', 2004, 2009, '4.0L V6, 4.4L V8'),
        ('Land Rover', 'Freelander 2', 'L359', 2006, 2014, '2.2L I4, 3.2L I6'),
        
        # Jaguar models
        ('Jaguar', 'XF X250', 'X250', 2007, 2015, '2.2L I4, 3.0L V6, 4.2L V8, 5.0L V8'),
        ('Jaguar', 'XJ X351', 'X351', 2009, 2019, '3.0L V6, 5.0L V8'),
        ('Jaguar', 'F-Type', 'X152', 2013, 2020, '3.0L V6, 5.0L V8'),
        
        # Mini models
        ('Mini', 'Cooper R50/R53', 'R50/R53', 2001, 2006, '1.6L I4, 1.6L SC I4'),
        ('Mini', 'Cooper R56', 'R56', 2006, 2013, '1.6L I4, 1.6T I4'),
        ('Mini', 'Countryman R60', 'R60', 2010, 2016, '1.6L I4, 1.6T I4, 2.0L I4'),
        
        # Volvo models
        ('Volvo', 'S40 2nd Gen', '2nd Gen', 2004, 2012, '1.6L I4, 1.8L I4, 2.0L I4, 2.4L I5, 2.5T I5'),
        ('Volvo', 'S60 1st Gen', '1st Gen', 2000, 2009, '2.0T I4, 2.4L I5, 2.5T I5'),
        ('Volvo', 'S60 2nd Gen', '2nd Gen', 2010, 2018, '1.6T I4, 2.0T I4, 3.0T I6'),
        ('Volvo', 'XC60 1st Gen', '1st Gen', 2008, 2017, '2.0T I4, 2.4L I5, 3.0T I6'),
        ('Volvo', 'XC90 1st Gen', '1st Gen', 2002, 2014, '2.5T I5, 3.2L I6, 4.4L V8'),
        ('Volvo', 'V70 3rd Gen', '3rd Gen', 2007, 2016, '2.0T I4, 2.4L I5, 2.5T I5, 3.0T I6'),
    ]
    
    for brand_name, model_name, code, year_start, year_end, engines in models_data:
        if brand_name in brands:
            model = CarModel(
                brand_id=brands[brand_name],
                name=model_name,
                code=code,
                year_start=year_start,
                year_end=year_end,
                engine_types=engines,
                is_active=True
            )
            db.session.add(model)
    
    db.session.commit()
    print(f"  ✓ Created {len(models_data)} car models")


def seed_users():
    """Create sample customer and seller users."""
    print("\n[5/9] Seeding users...")
    
    # Check if we already have more than just admin
    if User.query.count() > 1:
        print("  - Users already exist")
        return
    
    users_data = [
        # Customers (Indonesia-focused)
        {
            'email': 'john.doe@email.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'phone': '+62-811-0001-001',
            'address': 'Jl. Jenderal Sudirman No. 10',
            'city': 'Jakarta',
            'country': 'ID',
            'postal_code': '10220',
            'role': 'customer'
        },
        {
            'email': 'jane.smith@email.com',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'phone': '+62-812-0002-002',
            'address': 'Jl. Raya Darmo No. 25',
            'city': 'Surabaya',
            'country': 'ID',
            'postal_code': '60251',
            'role': 'customer'
        },
        {
            'email': 'bob.wilson@email.com',
            'first_name': 'Bob',
            'last_name': 'Wilson',
            'phone': '+62-813-0003-003',
            'address': 'Jl. Asia Afrika No. 15',
            'city': 'Bandung',
            'country': 'ID',
            'postal_code': '40111',
            'role': 'customer'
        },
        {
            'email': 'sarah.johnson@email.com',
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'phone': '+62-814-0004-004',
            'address': 'Jl. Pangeran Diponegoro No. 20',
            'city': 'Yogyakarta',
            'country': 'ID',
            'postal_code': '55233',
            'role': 'customer'
        },
        {
            'email': 'alex.chen@email.com',
            'first_name': 'Alex',
            'last_name': 'Chen',
            'phone': '+62-815-0005-005',
            'address': 'Jl. Gatot Subroto No. 50',
            'city': 'Medan',
            'country': 'ID',
            'postal_code': '20112',
            'role': 'customer'
        },
        {
            'email': 'maria.garcia@email.com',
            'first_name': 'Maria',
            'last_name': 'Garcia',
            'phone': '+62-816-0006-006',
            'address': 'Jl. Sunset Road No. 88',
            'city': 'Denpasar',
            'country': 'ID',
            'postal_code': '80221',
            'role': 'customer'
        },
        # Sellers (Indonesia-based businesses)
        {
            'email': 'mike.seller@email.com',
            'first_name': 'Mike',
            'last_name': 'Anderson',
            'phone': '+62-811-1000-001',
            'address': 'Jl. Raya Bekasi KM. 21',
            'city': 'Jakarta',
            'country': 'ID',
            'postal_code': '13910',
            'role': 'seller'
        },
        {
            'email': 'auto.parts.pro@email.com',
            'first_name': 'David',
            'last_name': 'Martinez',
            'phone': '+62-811-1000-002',
            'address': 'Jl. Ahmad Yani No. 120',
            'city': 'Bekasi',
            'country': 'ID',
            'postal_code': '17141',
            'role': 'seller'
        },
        {
            'email': 'euro.parts@email.com',
            'first_name': 'Hans',
            'last_name': 'Mueller',
            'phone': '+62-811-1000-003',
            'address': 'Jl. Panjang No. 7',
            'city': 'Jakarta',
            'country': 'ID',
            'postal_code': '11530',
            'role': 'seller'
        },
        {
            'email': 'tokyo.parts@email.com',
            'first_name': 'Takeshi',
            'last_name': 'Yamamoto',
            'phone': '+62-811-1000-004',
            'address': 'Jl. Soekarno Hatta No. 55',
            'city': 'Bandung',
            'country': 'ID',
            'postal_code': '40223',
            'role': 'seller'
        },
        {
            'email': 'uk.motors@email.com',
            'first_name': 'James',
            'last_name': 'Thompson',
            'phone': '+62-811-1000-005',
            'address': 'Jl. HR Muhammad No. 30',
            'city': 'Surabaya',
            'country': 'ID',
            'postal_code': '60226',
            'role': 'seller'
        },
        {
            'email': 'korean.parts@email.com',
            'first_name': 'Kim',
            'last_name': 'Soo-Min',
            'phone': '+62-811-1000-006',
            'address': 'Jl. Imam Bonjol No. 18',
            'city': 'Semarang',
            'country': 'ID',
            'postal_code': '50132',
            'role': 'seller'
        },
        {
            'email': 'french.auto@email.com',
            'first_name': 'Pierre',
            'last_name': 'Dubois',
            'phone': '+62-811-1000-007',
            'address': 'Jl. Ahmad Yani No. 5',
            'city': 'Makassar',
            'country': 'ID',
            'postal_code': '90171',
            'role': 'seller'
        },
        {
            'email': 'italian.performance@email.com',
            'first_name': 'Marco',
            'last_name': 'Rossi',
            'phone': '+62-811-1000-008',
            'address': 'Jl. Gajah Mada No. 9',
            'city': 'Pontianak',
            'country': 'ID',
            'postal_code': '78121',
            'role': 'seller'
        },
        {
            'email': 'american.muscle@email.com',
            'first_name': 'Jake',
            'last_name': 'Roberts',
            'phone': '+62-811-1000-009',
            'address': 'Jl. Diponegoro No. 77',
            'city': 'Palembang',
            'country': 'ID',
            'postal_code': '30135',
            'role': 'seller'
        },
        {
            'email': 'swedish.quality@email.com',
            'first_name': 'Erik',
            'last_name': 'Lindqvist',
            'phone': '+62-811-1000-010',
            'address': 'Jl. MT Haryono No. 45',
            'city': 'Balikpapan',
            'country': 'ID',
            'postal_code': '76114',
            'role': 'seller'
        },
    ]
    
    for user_data in users_data:
        user = User(
            email=user_data['email'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            phone=user_data['phone'],
            address=user_data['address'],
            city=user_data['city'],
            country=user_data['country'],
            postal_code=user_data['postal_code'],
            role=user_data['role'],
            is_verified=True,
            is_active=True
        )
        user.set_password('password123')
        db.session.add(user)
        
        # Create preferences for customers
        if user_data['role'] == 'customer':
            db.session.flush()
            pref = UserPreference(
                user_id=user.id,
                # Budgets in IDR
                budget_min=500000,
                budget_max=5000000,
                seller_location_preference='any',
                email_notifications=True,
                price_drop_alerts=True
            )
            db.session.add(pref)
    
    db.session.commit()
    print(f"  ✓ Created {len(users_data)} users")


def seed_sellers():
    """Create seller profiles for seller users."""
    print("\n[6/9] Seeding sellers...")
    
    if Seller.query.count() > 0:
        print("  - Sellers already exist")
        return
    
    sellers_data = [
        {
            'user_email': 'mike.seller@email.com',
            'business_name': "Mike's Auto Parts",
            'business_description': 'Quality OEM and aftermarket parts for American and Japanese vehicles in Indonesia. Family-owned business with 15 years of experience. Specializing in Toyota, Honda, Ford, and Chevrolet parts.',
            'business_license': 'ID-JKT-2024-001234',
            'business_address': 'Jl. Raya Bekasi KM. 21',
            'business_city': 'Jakarta',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.8,
            'total_reviews': 156,
            'total_sales': 1250,
            'offers_fast_shipping': True,
            'offers_cod': True,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'auto.parts.pro@email.com',
            'business_name': 'AutoParts Pro',
            'business_description': 'Your one-stop shop for car parts across Indonesia. Huge inventory with fast shipping via JNE and J&T. Best prices guaranteed for popular brands.',
            'business_license': 'ID-BKS-2024-005678',
            'business_address': 'Jl. Ahmad Yani No. 120',
            'business_city': 'Bekasi',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'silver',
            'average_rating': 4.5,
            'total_reviews': 89,
            'total_sales': 567,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'euro.parts@email.com',
            'business_name': 'Euro Auto Spares',
            'business_description': 'Specialist in European cars in Indonesia. Original BMW, Mercedes, Audi, VW, Porsche, and Opel parts. Importer based in Jakarta.',
            'business_license': 'ID-JKT-2024-9876',
            'business_address': 'Jl. Panjang No. 7',
            'business_city': 'Jakarta',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.9,
            'total_reviews': 234,
            'total_sales': 1890,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID, SG, MY'
        },
        {
            'user_email': 'tokyo.parts@email.com',
            'business_name': 'Tokyo JDM Parts',
            'business_description': 'Authentic JDM-style parts for the Indonesian market. Specializing in Toyota, Honda, Nissan, Mazda, Subaru, Mitsubishi, Lexus, and Suzuki.',
            'business_license': 'ID-BDG-2024-45678',
            'business_address': 'Jl. Soekarno Hatta No. 55',
            'business_city': 'Bandung',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.7,
            'total_reviews': 312,
            'total_sales': 2100,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'uk.motors@email.com',
            'business_name': 'UK Motors Direct',
            'business_description': 'British car parts specialist for Land Rover, Jaguar, and Mini owners in Indonesia. Imported parts with local warranty support.',
            'business_license': 'ID-SBY-2024-78901',
            'business_address': 'Jl. HR Muhammad No. 30',
            'business_city': 'Surabaya',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.6,
            'total_reviews': 178,
            'total_sales': 945,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'korean.parts@email.com',
            'business_name': 'K-Auto Parts',
            'business_description': 'Hyundai and Kia specialist shop in Indonesia. Genuine and aftermarket parts with fast delivery across Java and Bali.',
            'business_license': 'ID-SMG-2024-12345',
            'business_address': 'Jl. Imam Bonjol No. 18',
            'business_city': 'Semarang',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'silver',
            'average_rating': 4.5,
            'total_reviews': 98,
            'total_sales': 456,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'french.auto@email.com',
            'business_name': 'French Auto Parts',
            'business_description': 'Peugeot, Renault, and Citroen parts for Indonesian owners. OEM-quality components with local stock in Makassar.',
            'business_license': 'ID-MKS-2024-56789',
            'business_address': 'Jl. Ahmad Yani No. 5',
            'business_city': 'Makassar',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'silver',
            'average_rating': 4.4,
            'total_reviews': 67,
            'total_sales': 334,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID, SG'
        },
        {
            'user_email': 'italian.performance@email.com',
            'business_name': 'Italian Performance Parts',
            'business_description': 'Premium Italian performance parts for Fiat and Alfa Romeo enthusiasts in Indonesia. Also stocking Brembo and Magneti Marelli upgrades.',
            'business_license': 'ID-PTK-2024-98765',
            'business_address': 'Jl. Gajah Mada No. 9',
            'business_city': 'Pontianak',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.8,
            'total_reviews': 145,
            'total_sales': 678,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'american.muscle@email.com',
            'business_name': 'American Muscle Parts',
            'business_description': 'Performance parts for American muscle cars owned by Indonesian enthusiasts. Ford Mustang, Chevrolet Camaro, and Dodge Challenger specialists.',
            'business_license': 'ID-PLB-2024-11111',
            'business_address': 'Jl. Diponegoro No. 77',
            'business_city': 'Palembang',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'gold',
            'average_rating': 4.9,
            'total_reviews': 267,
            'total_sales': 1567,
            'offers_fast_shipping': True,
            'offers_cod': True,
            'shipping_countries': 'ID'
        },
        {
            'user_email': 'swedish.quality@email.com',
            'business_name': 'Scandinavian Auto Parts',
            'business_description': 'Volvo specialist serving the Indonesian market. OEM and quality aftermarket parts with stock in Kalimantan.',
            'business_license': 'ID-BPN-2024-22222',
            'business_address': 'Jl. MT Haryono No. 45',
            'business_city': 'Balikpapan',
            'business_country': 'ID',
            'is_local': True,
            'is_verified': True,
            'verification_badge': 'silver',
            'average_rating': 4.6,
            'total_reviews': 112,
            'total_sales': 534,
            'offers_fast_shipping': True,
            'offers_cod': False,
            'shipping_countries': 'ID'
        },
    ]
    
    for seller_data in sellers_data:
        user = User.query.filter_by(email=seller_data['user_email']).first()
        if user:
            seller = Seller(
                user_id=user.id,
                business_name=seller_data['business_name'],
                business_description=seller_data['business_description'],
                business_license=seller_data['business_license'],
                business_address=seller_data['business_address'],
                business_city=seller_data['business_city'],
                business_country=seller_data['business_country'],
                is_local=seller_data['is_local'],
                is_verified=seller_data['is_verified'],
                verification_badge=seller_data['verification_badge'],
                verification_date=datetime.utcnow() if seller_data['is_verified'] else None,
                average_rating=seller_data['average_rating'],
                total_reviews=seller_data['total_reviews'],
                total_sales=seller_data['total_sales'],
                business_phone=user.phone,
                business_email=user.email,
                offers_fast_shipping=seller_data['offers_fast_shipping'],
                offers_cod=seller_data['offers_cod'],
                shipping_countries=seller_data['shipping_countries'],
                is_active=True
            )
            db.session.add(seller)
    
    db.session.commit()
    print(f"  ✓ Created {len(sellers_data)} sellers")


def seed_spare_parts():
    """Create comprehensive spare parts for all brands and categories."""
    print("\n[7/9] Seeding spare parts...")
    
    if SparePart.query.count() > 0:
        print("  - Spare parts already exist")
        return
    
    # Get references
    sellers = {s.business_name: s for s in Seller.query.all()}
    categories = {c.slug: c for c in PartCategory.query.all()}
    car_models = CarModel.query.all()
    brands = {b.name: b for b in CarBrand.query.all()}
    
    # Create mappings
    models_by_brand = {}
    for model in car_models:
        brand_name = model.brand.name
        if brand_name not in models_by_brand:
            models_by_brand[brand_name] = []
        models_by_brand[brand_name].append(model)
    
    # Define seller specialties
    seller_brands = {
        "Mike's Auto Parts": ['Ford', 'Chevrolet', 'Toyota', 'Honda', 'Dodge', 'Jeep', 'GMC'],
        'AutoParts Pro': ['Ford', 'Chevrolet', 'Toyota', 'Honda', 'Nissan', 'Hyundai', 'Kia', 'Dodge', 'Jeep'],
        'Euro Auto Spares': ['BMW', 'Mercedes-Benz', 'Audi', 'Volkswagen', 'Porsche', 'Opel'],
        'Tokyo JDM Parts': ['Toyota', 'Honda', 'Nissan', 'Mazda', 'Subaru', 'Mitsubishi', 'Lexus', 'Suzuki'],
        'UK Motors Direct': ['Land Rover', 'Jaguar', 'Mini'],
        'K-Auto Parts': ['Hyundai', 'Kia'],
        'French Auto Parts': ['Peugeot', 'Renault', 'Citroen'],
        'Italian Performance Parts': ['Fiat', 'Alfa Romeo'],
        'American Muscle Parts': ['Ford', 'Chevrolet', 'Dodge', 'Cadillac', 'GMC'],
        'Scandinavian Auto Parts': ['Volvo'],
    }
    
    # Parts templates for each category/subcategory
    parts_templates = {
        # Engine Parts
        'air-filters': [
            ('High Flow Air Filter', 'Premium high-flow air filter for improved engine breathing. Washable and reusable. Increases horsepower.', 45, 89, 'K&N'),
            ('OEM Replacement Air Filter', 'Direct OEM replacement air filter. Perfect fit guaranteed. Quality filtration.', 25, 45, 'Mann'),
            ('Performance Air Intake Kit', 'Complete cold air intake system. Includes filter, piping, and hardware.', 150, 299, 'AEM'),
        ],
        'oil-filters': [
            ('Premium Oil Filter', 'High-quality oil filter with extended life. Superior filtration technology.', 8, 25, 'Bosch'),
            ('OEM Oil Filter', 'Factory-grade oil filter. Perfect compatibility guaranteed.', 12, 35, 'OEM'),
            ('Racing Oil Filter', 'High-flow oil filter for performance applications. Excellent hot oil stability.', 18, 45, 'Royal Purple'),
        ],
        'spark-plugs': [
            ('Iridium Spark Plugs Set', 'Premium iridium spark plugs for superior ignition. Long life design.', 35, 75, 'NGK'),
            ('Platinum Spark Plugs Set', 'Double platinum spark plugs. Excellent fuel economy.', 28, 55, 'Bosch'),
            ('Performance Spark Plugs Set', 'Racing-grade spark plugs. Cold heat range for boosted applications.', 45, 95, 'Denso'),
        ],
        'timing-belts': [
            ('Timing Belt Kit', 'Complete timing belt kit with tensioner and idlers.', 120, 280, 'Gates'),
            ('Timing Chain Kit', 'Complete timing chain set with guides and tensioners.', 180, 450, 'Cloyes'),
            ('Water Pump Timing Kit', 'Timing kit including water pump. Complete service package.', 200, 380, 'Continental'),
        ],
        'gaskets': [
            ('Head Gasket Set', 'Complete head gasket set with all seals.', 85, 250, 'Fel-Pro'),
            ('Valve Cover Gasket', 'Premium valve cover gasket. Oil-resistant material.', 25, 65, 'Victor Reinz'),
            ('Full Gasket Set', 'Complete engine gasket set for rebuild.', 180, 450, 'Mahle'),
        ],
        'engine-mounts': [
            ('Engine Mount Set', 'OEM quality engine mount set. Reduces vibration.', 65, 180, 'Anchor'),
            ('Performance Motor Mount', 'Polyurethane motor mount for reduced wheel hop.', 85, 200, 'Energy Suspension'),
            ('Hydraulic Engine Mount', 'Hydraulic motor mount for smooth operation.', 95, 220, 'Lemforder'),
        ],
        # Brakes
        'brake-pads': [
            ('Ceramic Brake Pads Front', 'Low dust ceramic brake pads. Quiet operation.', 45, 120, 'Akebono'),
            ('Performance Brake Pads Front', 'High-performance brake pads for spirited driving.', 75, 180, 'EBC'),
            ('OEM Brake Pads Rear', 'Factory replacement brake pads. Exact fit.', 35, 85, 'OEM'),
            ('Racing Brake Pads', 'Track-ready brake pads. High temperature resistance.', 120, 280, 'Hawk'),
        ],
        'brake-rotors': [
            ('Front Brake Rotors Pair', 'OEM replacement brake rotors. Precision balanced.', 80, 180, 'Brembo'),
            ('Drilled & Slotted Rotors', 'Performance rotors with improved cooling.', 120, 280, 'StopTech'),
            ('Rear Brake Rotors Pair', 'Quality rear brake rotors. Direct fit.', 65, 150, 'Centric'),
            ('Carbon Ceramic Rotors', 'Lightweight ceramic rotors for track use.', 450, 1200, 'AP Racing'),
        ],
        'brake-calipers': [
            ('Brake Caliper Front', 'Remanufactured brake caliper. Includes bracket.', 85, 200, 'Cardone'),
            ('Performance Brake Caliper', 'Big brake caliper upgrade. Multi-piston design.', 350, 800, 'Wilwood'),
            ('Brake Caliper Rear', 'Rear brake caliper assembly. Ready to install.', 75, 180, 'A1 Cardone'),
        ],
        'brake-lines': [
            ('Stainless Brake Line Kit', 'Braided stainless steel brake lines. Improved pedal feel.', 85, 180, 'Goodridge'),
            ('OEM Brake Line', 'Factory replacement brake hose. DOT approved.', 25, 55, 'Dorman'),
            ('Complete Brake Line Set', 'All four brake lines with hardware.', 120, 280, 'Russell'),
        ],
        'master-cylinders': [
            ('Brake Master Cylinder', 'OEM replacement master cylinder. Includes reservoir.', 95, 220, 'Dorman'),
            ('Performance Master Cylinder', 'Larger bore for improved braking.', 150, 350, 'Wilwood'),
            ('ABS Master Cylinder', 'ABS-compatible master cylinder assembly.', 180, 400, 'Bosch'),
        ],
        # Suspension
        'shock-absorbers': [
            ('Front Strut Assembly', 'Complete front strut with spring. Ready to install.', 120, 280, 'Monroe'),
            ('Rear Shock Absorber', 'Gas-charged rear shock. Improved handling.', 65, 150, 'KYB'),
            ('Performance Coilover Kit', 'Adjustable coilover suspension. Height adjustable.', 650, 1500, 'Bilstein'),
            ('Heavy Duty Shock', 'Heavy-duty shock for towing applications.', 85, 200, 'Rancho'),
        ],
        'springs': [
            ('Lowering Spring Set', 'Progressive rate lowering springs. 1.5" drop.', 180, 380, 'Eibach'),
            ('OEM Coil Springs', 'Factory replacement coil springs.', 95, 220, 'Moog'),
            ('Sport Spring Kit', 'Performance springs for improved handling.', 220, 450, 'H&R'),
            ('Air Spring', 'Replacement air suspension spring.', 150, 350, 'Arnott'),
        ],
        'control-arms': [
            ('Front Lower Control Arm', 'Complete control arm with ball joint and bushings.', 85, 200, 'Moog'),
            ('Control Arm Kit', 'Front control arm pair with hardware.', 150, 350, 'TRW'),
            ('Adjustable Control Arm', 'Adjustable for alignment settings.', 180, 400, 'SPC'),
            ('Rear Control Arm', 'Rear suspension control arm.', 65, 150, 'Dorman'),
        ],
        'ball-joints': [
            ('Ball Joint Set', 'Upper and lower ball joint kit.', 55, 130, 'Moog'),
            ('Heavy Duty Ball Joint', 'Extended life ball joint for heavy use.', 45, 100, 'ACDelco'),
            ('Adjustable Ball Joint', 'Adjustable for lowered vehicles.', 75, 170, 'SPC'),
        ],
        'tie-rods': [
            ('Inner Tie Rod', 'Inner tie rod end. Precision steering.', 35, 80, 'Moog'),
            ('Outer Tie Rod End', 'Outer tie rod end with boot.', 28, 65, 'TRW'),
            ('Tie Rod Assembly', 'Complete tie rod assembly.', 55, 130, 'ACDelco'),
        ],
        # Electrical
        'batteries': [
            ('Starting Battery', 'High-cranking power battery. 3-year warranty.', 120, 250, 'Optima'),
            ('AGM Battery', 'Absorbed glass mat battery. Maintenance-free.', 180, 350, 'Odyssey'),
            ('Heavy Duty Battery', 'Commercial-grade battery for extreme conditions.', 150, 300, 'ACDelco'),
        ],
        'alternators': [
            ('Alternator', 'Remanufactured alternator. Tested to OEM specs.', 150, 320, 'Bosch'),
            ('High Output Alternator', '200+ amp alternator for high electrical demand.', 280, 550, 'Powermaster'),
            ('OEM Alternator', 'Factory-grade alternator replacement.', 200, 400, 'Denso'),
        ],
        'starters': [
            ('Starter Motor', 'Remanufactured starter motor. Direct fit.', 120, 280, 'Denso'),
            ('High Torque Starter', 'Gear reduction starter for faster cranking.', 180, 380, 'Powermaster'),
            ('OEM Starter', 'Factory replacement starter motor.', 150, 320, 'Bosch'),
        ],
        'sensors': [
            ('O2 Sensor', 'Oxygen sensor for emissions control.', 45, 120, 'Denso'),
            ('MAF Sensor', 'Mass airflow sensor. Direct replacement.', 85, 200, 'Bosch'),
            ('Crankshaft Position Sensor', 'Engine position sensor.', 55, 130, 'Standard'),
            ('Camshaft Position Sensor', 'Cam sensor for timing.', 48, 110, 'ACDelco'),
            ('ABS Wheel Speed Sensor', 'Anti-lock brake system sensor.', 35, 85, 'Dorman'),
        ],
        'lighting': [
            ('LED Headlight Kit', 'LED headlight conversion. 6000K bright white.', 85, 200, 'Philips'),
            ('HID Conversion Kit', 'Complete HID kit with ballasts.', 120, 280, 'Morimoto'),
            ('Tail Light Assembly', 'OEM replacement tail light.', 75, 180, 'TYC'),
            ('Fog Light Kit', 'Complete fog light kit with wiring.', 95, 220, 'PIAA'),
        ],
        'fuses-relays': [
            ('Fuse Box', 'Complete fuse box assembly.', 85, 200, 'Dorman'),
            ('Relay Set', 'Common relay replacement set.', 25, 60, 'Bosch'),
            ('Fuse Kit', 'Assorted fuse kit.', 15, 35, 'Littelfuse'),
        ],
        # Body Parts
        'bumpers': [
            ('Front Bumper Cover', 'OEM style bumper cover. Unpainted.', 180, 400, 'OEM Style'),
            ('Rear Bumper Cover', 'Rear bumper replacement. Primed.', 150, 350, 'Replace'),
            ('Bumper Reinforcement', 'Bumper impact bar.', 120, 280, 'Dorman'),
        ],
        'fenders': [
            ('Front Fender', 'Steel front fender. Bolt-on replacement.', 120, 280, 'Replace'),
            ('Fender Liner', 'Inner fender splash shield.', 35, 85, 'Dorman'),
            ('Wide Body Fender', 'Aftermarket wide body fender.', 280, 600, 'Duraflex'),
        ],
        'hoods': [
            ('Steel Hood', 'OEM replacement steel hood.', 250, 550, 'Replace'),
            ('Carbon Fiber Hood', 'Lightweight carbon fiber hood.', 650, 1500, 'Seibon'),
            ('Fiberglass Hood', 'Custom fiberglass hood with scoop.', 350, 750, 'Cervinis'),
        ],
        'mirrors': [
            ('Side Mirror Assembly', 'Power heated side mirror.', 85, 200, 'Dorman'),
            ('Towing Mirror', 'Extended towing mirror for trucks.', 120, 280, 'CIPA'),
            ('Mirror Glass', 'Replacement mirror glass with backing.', 25, 60, 'Burco'),
        ],
        'grilles': [
            ('Front Grille', 'OEM replacement grille assembly.', 95, 220, 'Replace'),
            ('Mesh Grille', 'Custom mesh grille insert.', 150, 350, 'T-Rex'),
            ('Performance Grille', 'Sport grille upgrade.', 180, 400, 'Spec-D'),
        ],
        'door-panels': [
            ('Door Panel', 'Interior door panel trim.', 120, 280, 'Dorman'),
            ('Door Handle', 'Interior/exterior door handle.', 35, 85, 'Dorman'),
            ('Door Skin', 'Outer door panel repair section.', 180, 400, 'Replace'),
        ],
        # Interior
        'seats': [
            ('Seat Cover Set', 'Custom fit seat covers. Leather look.', 120, 280, 'FH Group'),
            ('Racing Seat', 'Performance bucket seat. FIA approved.', 450, 950, 'Sparco'),
            ('Seat Heater Kit', 'Aftermarket seat heater installation kit.', 85, 200, 'Dorman'),
        ],
        'dashboard': [
            ('Dash Cover', 'Dashboard cover mat. UV protection.', 45, 100, 'Coverlay'),
            ('Gauge Cluster', 'Instrument cluster replacement.', 250, 550, 'Dorman'),
            ('Dashboard Assembly', 'Complete dashboard. Used/refurbished.', 350, 800, 'OEM'),
        ],
        'carpets': [
            ('Floor Mat Set', 'All-weather floor mats.', 65, 150, 'WeatherTech'),
            ('Carpet Kit', 'Complete replacement carpet kit.', 180, 400, 'ACC'),
            ('Trunk Mat', 'Custom trunk liner mat.', 55, 130, 'Husky'),
        ],
        'steering-wheels': [
            ('Steering Wheel Cover', 'Premium leather steering wheel cover.', 25, 60, 'SEG'),
            ('Sport Steering Wheel', 'Aftermarket sport steering wheel.', 180, 400, 'MOMO'),
            ('Quick Release Hub', 'Steering wheel quick release kit.', 85, 200, 'NRG'),
        ],
        'console-parts': [
            ('Center Console', 'Center console assembly.', 150, 350, 'Dorman'),
            ('Armrest', 'Center console armrest pad.', 45, 100, 'OEM'),
            ('Cup Holder Insert', 'Replacement cup holder.', 25, 60, 'Dorman'),
        ],
        # Transmission
        'clutch-kits': [
            ('Clutch Kit', 'Complete clutch kit with pressure plate and disc.', 280, 600, 'LuK'),
            ('Performance Clutch', 'Heavy-duty clutch for high power.', 450, 950, 'ACT'),
            ('Flywheel', 'Dual mass flywheel replacement.', 350, 750, 'Sachs'),
            ('Lightweight Flywheel', 'Aluminum flywheel for quicker revs.', 380, 800, 'Fidanza'),
        ],
        'transmission-filters': [
            ('Transmission Filter Kit', 'Filter and gasket kit for automatic.', 35, 85, 'Wix'),
            ('Transmission Service Kit', 'Complete fluid change kit with filter.', 65, 150, 'ATP'),
            ('CVT Filter', 'CVT transmission filter.', 45, 100, 'OEM'),
        ],
        'cv-joints': [
            ('CV Axle Assembly', 'Complete CV axle shaft. Ready to install.', 85, 200, 'GSP'),
            ('CV Boot Kit', 'CV boot replacement kit with grease.', 25, 60, 'Dorman'),
            ('CV Joint', 'Inner or outer CV joint.', 55, 130, 'SKF'),
        ],
        'driveshafts': [
            ('Driveshaft', 'Complete driveshaft assembly.', 280, 600, 'Dorman'),
            ('U-Joint', 'Universal joint replacement.', 25, 60, 'Spicer'),
            ('Center Support Bearing', 'Driveshaft center bearing.', 45, 100, 'Anchor'),
        ],
        'differentials': [
            ('Differential Cover', 'Heavy-duty differential cover.', 85, 200, 'B&M'),
            ('Ring and Pinion Set', 'Performance gear set.', 350, 750, 'Yukon'),
            ('Limited Slip Clutches', 'LSD clutch pack rebuild.', 120, 280, 'Eaton'),
        ],
        # Cooling System
        'radiators': [
            ('Aluminum Radiator', 'Performance aluminum radiator.', 250, 550, 'Mishimoto'),
            ('OEM Radiator', 'Factory replacement radiator.', 150, 350, 'Denso'),
            ('Racing Radiator', 'Dual pass racing radiator.', 350, 750, 'PWR'),
        ],
        'water-pumps': [
            ('Water Pump', 'OEM replacement water pump.', 55, 130, 'Gates'),
            ('High Flow Water Pump', 'Performance water pump.', 85, 200, 'Stewart'),
            ('Electric Water Pump', 'Electric water pump conversion.', 280, 600, 'Meziere'),
        ],
        'thermostats': [
            ('Thermostat', 'OEM replacement thermostat.', 18, 45, 'Stant'),
            ('Low Temp Thermostat', 'Lower temp for performance.', 25, 60, 'Mishimoto'),
            ('Thermostat Housing', 'Thermostat with housing assembly.', 45, 100, 'Dorman'),
        ],
        'cooling-fans': [
            ('Radiator Fan Assembly', 'Complete fan with shroud.', 150, 350, 'Dorman'),
            ('Electric Fan Kit', 'High-flow electric fan upgrade.', 180, 400, 'Flex-a-lite'),
            ('Fan Clutch', 'Mechanical fan clutch.', 65, 150, 'Hayden'),
        ],
        'hoses': [
            ('Radiator Hose Set', 'Upper and lower radiator hoses.', 45, 100, 'Gates'),
            ('Silicone Hose Kit', 'Performance silicone coolant hoses.', 120, 280, 'Mishimoto'),
            ('Heater Hose', 'Heater core hose set.', 25, 60, 'Dayco'),
        ],
        # Exhaust System
        'mufflers': [
            ('Performance Muffler', 'Flow-through performance muffler.', 120, 280, 'Flowmaster'),
            ('Cat-Back Exhaust', 'Complete cat-back exhaust system.', 450, 950, 'Magnaflow'),
            ('Axle-Back Exhaust', 'Axle-back exhaust upgrade.', 280, 600, 'Borla'),
            ('Stock Muffler', 'OEM replacement muffler.', 85, 200, 'Walker'),
        ],
        'catalytic-converters': [
            ('Catalytic Converter', 'CARB compliant catalytic converter.', 280, 600, 'MagnaFlow'),
            ('High Flow Cat', 'Performance catalytic converter.', 350, 750, 'Vibrant'),
            ('Direct Fit Cat', 'Direct fit replacement converter.', 250, 550, 'Eastern'),
        ],
        'exhaust-manifolds': [
            ('Exhaust Manifold', 'Cast iron replacement manifold.', 150, 350, 'Dorman'),
            ('Performance Headers', 'Tubular exhaust headers.', 350, 750, 'BBK'),
            ('Manifold Gasket Set', 'Exhaust manifold gasket kit.', 25, 60, 'Fel-Pro'),
        ],
        'exhaust-pipes': [
            ('Downpipe', 'Performance downpipe. Includes flex.', 180, 400, 'Vibrant'),
            ('Intermediate Pipe', 'Mid-pipe section.', 85, 200, 'Walker'),
            ('Exhaust Tip', 'Polished exhaust tip.', 35, 85, 'MagnaFlow'),
        ],
        'o2-sensors': [
            ('Upstream O2 Sensor', 'Pre-cat oxygen sensor.', 55, 130, 'Denso'),
            ('Downstream O2 Sensor', 'Post-cat oxygen sensor.', 45, 100, 'Bosch'),
            ('Wideband O2 Sensor', 'Wideband air/fuel sensor.', 85, 200, 'NTK'),
        ],
        # Fuel System
        'fuel-pumps': [
            ('In-Tank Fuel Pump', 'Electric fuel pump assembly.', 120, 280, 'Delphi'),
            ('High Flow Fuel Pump', 'Performance fuel pump for forced induction.', 150, 350, 'Walbro'),
            ('Fuel Pump Module', 'Complete fuel pump module with sender.', 180, 400, 'Bosch'),
        ],
        'fuel-injectors': [
            ('Fuel Injector Set', 'OEM replacement fuel injectors.', 180, 400, 'Bosch'),
            ('High Flow Injectors', 'Upgraded injectors for more power.', 280, 600, 'Injector Dynamics'),
            ('Fuel Injector Cleaning Kit', 'Injector cleaning service kit.', 45, 100, 'CRC'),
        ],
        'fuel-filters': [
            ('Fuel Filter', 'In-line fuel filter.', 18, 45, 'Wix'),
            ('Performance Fuel Filter', 'High-flow fuel filter.', 35, 85, 'K&N'),
            ('Fuel Filter Assembly', 'Complete filter housing with filter.', 85, 200, 'Motorcraft'),
        ],
        'carburetors': [
            ('Carburetor', 'Remanufactured carburetor.', 250, 550, 'Edelbrock'),
            ('Carburetor Rebuild Kit', 'Complete rebuild kit with gaskets.', 45, 100, 'Holley'),
            ('Performance Carburetor', 'High-performance 4-barrel carb.', 450, 950, 'Holley'),
        ],
        'fuel-tanks': [
            ('Fuel Tank', 'OEM replacement fuel tank.', 280, 600, 'Spectra'),
            ('Fuel Tank Strap', 'Fuel tank mounting straps.', 35, 85, 'Dorman'),
            ('Fuel Filler Neck', 'Fuel tank filler tube.', 65, 150, 'Dorman'),
        ],
    }
    
    # Demo images for main categories using local static files
    demo_images_by_category = {
        'engine-parts': [
            'categories/engine-part.jpeg',
        ],
        'brakes': [
            'categories/brake.jpg',
        ],
        'suspension': [
            'categories/suspension.jpg',
        ],
        'electrical': [
            'categories/electrical.webp',
        ],
        'body-parts': [
            'categories/boddy-part.jpg',
        ],
        'interior': [
            'categories/car interior.png',
        ],
        'transmission': [
            'categories/transmission.webp',
        ],
        'cooling-system': [
            'categories/cooling-system.avif',
        ],
        'exhaust-system': [
            'categories/exhaust-system.webp',
        ],
        'fuel-system': [
            'categories/fuel-system.jpg',
        ],
    }
    
    # Conditions and their likelihood
    conditions = [
        ('new', 70),
        ('refurbished', 15),
        ('used_excellent', 8),
        ('used_good', 5),
        ('used_fair', 2),
    ]
    
    parts_created = 0
    
    # For each seller, create parts based on their specialty brands
    for seller_name, seller_obj in sellers.items():
        if seller_name not in seller_brands:
            continue
            
        specialty_brands = seller_brands[seller_name]
        
        # For each brand this seller specializes in
        for brand_name in specialty_brands:
            if brand_name not in models_by_brand:
                continue
            
            brand_models = models_by_brand[brand_name]
            
            # For each category, create parts
            for cat_slug, templates in parts_templates.items():
                if cat_slug not in categories:
                    continue
                
                category = categories[cat_slug]
                
                # Create 1-2 parts per category per brand
                num_parts = random.randint(1, 2)
                selected_templates = random.sample(templates, min(num_parts, len(templates)))
                
                for name_template, desc_template, min_price, max_price, manufacturer in selected_templates:
                    # Generate part name with brand
                    part_name = f"{brand_name} {name_template}"
                    
                    # Determine condition
                    condition = random.choices(
                        [c[0] for c in conditions],
                        weights=[c[1] for c in conditions]
                    )[0]
                    
                    # Treat template prices as USD and convert to IDR
                    usd_price = random.uniform(min_price, max_price)
                    base_price = usd_price * 15000  # approximate IDR conversion
                    if condition == 'new':
                        price = base_price
                        original_price = round(price * random.uniform(1.1, 1.3), 2) if random.random() > 0.5 else None
                    elif condition == 'refurbished':
                        price = base_price * 0.7
                        original_price = round(base_price, 2)
                    else:
                        price = base_price * 0.4
                        original_price = round(base_price, 2)
                    
                    price = round(price, 2)
                    
                    # Generate part number
                    part_number = f"{brand_name[:3].upper()}-{cat_slug[:2].upper()}-{random.randint(10000, 99999)}"
                    
                    # Create description
                    description = f"{desc_template} Compatible with {brand_name} vehicles."
                    if condition != 'new':
                        description += f" Condition: {condition.replace('_', ' ').title()}."
                    
                    # Shipping info based on seller location
                    seller = sellers[seller_name]
                    shipping_from = f"{seller.business_city}, {seller.business_country}"
                    delivery_days = 3 if seller.is_local else random.randint(5, 12)
                    
                    # Pick a demo image based on the top-level category
                    top_category = category
                    while top_category.parent is not None:
                        top_category = top_category.parent
                    top_slug = top_category.slug
                    demo_images = demo_images_by_category.get(top_slug)
                    part_kwargs = {}
                    if demo_images:
                        part_kwargs['main_image'] = random.choice(demo_images)
                    
                    part = SparePart(
                        seller_id=seller.id,
                        category_id=category.id,
                        name=part_name,
                        part_number=part_number,
                        description=description,
                        price=price,
                        original_price=original_price,
                        stock_quantity=random.randint(5, 100),
                        condition=condition,
                        condition_description=f"{condition.replace('_', ' ').title()} condition part." if condition != 'new' else None,
                        manufacturer=manufacturer,
                        weight=round(random.uniform(0.5, 25.0), 1),
                        dimensions=f"{random.randint(10, 60)}x{random.randint(10, 40)}x{random.randint(5, 30)} cm",
                        shipping_from=shipping_from,
                        estimated_delivery_days=delivery_days,
                        is_featured=random.random() < 0.1,  # 10% chance featured
                        is_available=True,
                        is_active=True,
                        view_count=random.randint(10, 500),
                        sold_count=random.randint(0, 50),
                        **part_kwargs
                    )
                    db.session.add(part)
                    db.session.flush()
                    
                    # Add compatibility with brand models
                    num_compat = min(len(brand_models), random.randint(2, 5))
                    compatible_models = random.sample(brand_models, num_compat)
                    for model in compatible_models:
                        part.compatible_models.append(model)
                    
                    parts_created += 1
    
    db.session.commit()
    print(f"  ✓ Created {parts_created} spare parts with compatibility data")


def seed_sample_orders():
    """Create sample orders."""
    print("\n[8/9] Seeding sample orders...")
    
    if Order.query.count() > 0:
        print("  - Orders already exist")
        return
    
    # Get customer users
    customers = User.query.filter_by(role='customer').all()
    parts = SparePart.query.filter_by(is_available=True).all()
    
    if not customers or not parts:
        print("  - Not enough data to create orders")
        return
    
    statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered']
    payment_methods = ['credit_card', 'ewallet', 'qris', 'virtual_account', 'cod']
    shipping_methods = ['standard', 'express', 'overnight']
    
    orders_created = 0
    for i in range(30):  # Create 30 sample orders
        customer = random.choice(customers)
        num_items = random.randint(1, 4)
        order_parts = random.sample(parts, min(num_items, len(parts)))
        
        # Calculate totals
        subtotal = sum(p.price * random.randint(1, 2) for p in order_parts)
        shipping_method = random.choice(shipping_methods)
        shipping_cost = {'standard': 5.00, 'express': 15.00, 'overnight': 30.00}[shipping_method]
        tax = subtotal * 0.1
        total = subtotal + shipping_cost + tax
        
        # Random status
        status = random.choice(statuses)
        payment_status = 'paid' if status != 'pending' else random.choice(['pending', 'paid'])
        
        # Create order with random date in last 90 days
        days_ago = random.randint(1, 90)
        order_date = datetime.utcnow() - timedelta(days=days_ago)
        
        order = Order(
            order_number=Order.generate_order_number(),
            user_id=customer.id,
            status=status,
            subtotal=round(subtotal, 2),
            shipping_cost=shipping_cost,
            tax=round(tax, 2),
            total=round(total, 2),
            payment_method=random.choice(payment_methods),
            payment_status=payment_status,
            payment_date=order_date if payment_status == 'paid' else None,
            shipping_name=customer.full_name,
            shipping_address=customer.address,
            shipping_city=customer.city,
            shipping_country=customer.country,
            shipping_postal_code=customer.postal_code,
            shipping_phone=customer.phone,
            shipping_method=shipping_method,
            created_at=order_date,
            updated_at=order_date
        )
        
        if status in ['shipped', 'delivered']:
            order.tracking_number = f"TRK{random.randint(100000000, 999999999)}"
            order.estimated_delivery = order_date + timedelta(days=random.randint(3, 10))
            if status == 'delivered':
                order.actual_delivery = order.estimated_delivery
        
        db.session.add(order)
        db.session.flush()
        
        # Create order items
        for part in order_parts:
            quantity = random.randint(1, 2)
            order_item = OrderItem(
                order_id=order.id,
                part_id=part.id,
                seller_id=part.seller_id,
                part_name=part.name,
                part_number=part.part_number,
                quantity=quantity,
                unit_price=part.price,
                total_price=round(part.price * quantity, 2),
                status=status
            )
            db.session.add(order_item)
        
        # Add status history
        status_history = OrderStatusHistory(
            order_id=order.id,
            status='pending',
            notes='Order placed',
            created_at=order_date
        )
        db.session.add(status_history)
        
        # Add additional status updates based on current status
        status_progression = ['pending', 'confirmed', 'processing', 'shipped', 'delivered']
        current_idx = status_progression.index(status) if status in status_progression else 0
        
        for idx in range(1, current_idx + 1):
            history = OrderStatusHistory(
                order_id=order.id,
                status=status_progression[idx],
                notes=f'Order {status_progression[idx]}',
                created_at=order_date + timedelta(days=idx)
            )
            db.session.add(history)
        
        orders_created += 1
    
    db.session.commit()
    print(f"  ✓ Created {orders_created} sample orders")


def seed_sample_reviews():
    """Create sample reviews."""
    print("\n[9/9] Seeding sample reviews...")
    
    if Review.query.count() > 0:
        print("  - Reviews already exist")
        return
    
    customers = User.query.filter_by(role='customer').all()
    parts = SparePart.query.all()
    
    if not customers or not parts:
        print("  - Not enough data to create reviews")
        return
    
    review_titles_good = [
        "Excellent quality!",
        "Perfect fit",
        "Great value for money",
        "Exactly what I needed",
        "Fast shipping, great part",
        "OEM quality",
        "Highly recommend",
        "Works perfectly",
        "Top notch quality",
        "Exactly as described",
        "Best price I found",
        "Professional packaging"
    ]
    
    review_titles_ok = [
        "Good enough",
        "Does the job",
        "As described",
        "Decent quality",
        "Fair price",
        "Acceptable"
    ]
    
    review_content_templates = [
        "Installed this on my {car} and it works perfectly. The quality is excellent and shipping was fast.",
        "Great replacement part. Easy to install and fits exactly like the original. Would buy again.",
        "Very happy with this purchase. The part arrived well packaged and was exactly as described.",
        "Good quality part at a reasonable price. Installation was straightforward with basic tools.",
        "Excellent seller communication. Part arrived quickly and works great on my vehicle.",
        "This part solved my problem. Good quality and fair price. Recommended.",
        "Fit my car perfectly. No modifications needed. Great value.",
        "Professional quality part. Much better than the cheap alternatives I've tried before.",
        "Ordered for my {car} and it's working great. Will order from this seller again.",
        "Quick delivery and the part was exactly what I needed for my {car}.",
        "Genuine OEM quality. Very satisfied with this purchase.",
        "Easy installation and perfect fitment. Highly recommended!",
    ]
    
    cars = ['BMW', 'Mercedes', 'Audi', 'Toyota', 'Honda', 'Ford', 'Volkswagen', 'Nissan', 'Chevrolet', 'Hyundai', 'car']
    
    reviews_created = 0
    for part in parts:
        # Create 1-4 reviews per part (not all parts get reviews)
        if random.random() < 0.3:  # 30% chance of no reviews
            continue
            
        num_reviews = random.randint(1, 4)
        for _ in range(num_reviews):
            customer = random.choice(customers)
            rating = random.choices([5, 4, 3, 2], weights=[45, 35, 15, 5])[0]
            
            if rating >= 4:
                title = random.choice(review_titles_good)
            else:
                title = random.choice(review_titles_ok)
            
            content = random.choice(review_content_templates).format(
                car=random.choice(cars)
            )
            
            review = Review(
                user_id=customer.id,
                part_id=part.id,
                seller_id=part.seller_id,
                rating=rating,
                title=title,
                content=content,
                is_verified_purchase=random.choice([True, False]),
                is_approved=True,
                helpful_count=random.randint(0, 30),
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 120))
            )
            db.session.add(review)
            reviews_created += 1
    
    db.session.commit()
    print(f"  ✓ Created {reviews_created} sample reviews")


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == '__main__':
    """
    Run this script directly to seed the database.
    """
    app = create_app('development')
    
    with app.app_context():
        # First, make sure tables exist
        db.create_all()
        
        # Then seed the data
        seed_database()
