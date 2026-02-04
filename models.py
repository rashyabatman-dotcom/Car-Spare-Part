"""
============================================================
DATABASE MODELS FOR CAR SPARE PARTS E-COMMERCE
============================================================

This file defines all the database tables (models) for our application.
Each class represents a table in the database.

Key concepts for beginners:
- Models define the structure of our data (like columns in a spreadsheet)
- Relationships connect different models (e.g., User has many Orders)
- SQLAlchemy converts Python objects to database records automatically

Database relationships used:
- One-to-Many: One user can have many orders
- Many-to-Many: One part can be in many wishlists, one wishlist has many parts
============================================================
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy
# This object will be configured with the Flask app later
db = SQLAlchemy()


# ============================================================
# ASSOCIATION TABLES (for Many-to-Many relationships)
# ============================================================

# Wishlist association table
# Connects users with parts they've wishlisted
wishlist = db.Table('wishlist',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('part_id', db.Integer, db.ForeignKey('spare_part.id'), primary_key=True),
    db.Column('added_date', db.DateTime, default=datetime.utcnow)
)

# Part compatibility table
# Connects spare parts with compatible car models
part_compatibility = db.Table('part_compatibility',
    db.Column('part_id', db.Integer, db.ForeignKey('spare_part.id'), primary_key=True),
    db.Column('car_model_id', db.Integer, db.ForeignKey('car_model.id'), primary_key=True)
)


# ============================================================
# USER MODEL
# ============================================================

class User(UserMixin, db.Model):
    """
    User model - represents customers, sellers, and admins.
    
    UserMixin provides default implementations for Flask-Login:
    - is_authenticated: Returns True if user is logged in
    - is_active: Returns True if account is active
    - is_anonymous: Returns False for regular users
    - get_id(): Returns unique identifier as string
    
    Attributes:
        id: Unique identifier (auto-generated)
        email: User's email (must be unique)
        password_hash: Encrypted password (never store plain passwords!)
        first_name, last_name: User's name
        phone: Contact number
        role: 'customer', 'seller', or 'admin'
        is_verified: Whether the user's account is verified
        created_at: When the account was created
    """
    
    __tablename__ = 'user'  # Name of the table in database
    
    # Primary key - unique identifier for each user
    id = db.Column(db.Integer, primary_key=True)
    
    # User credentials
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Personal information
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    
    # Address information
    address = db.Column(db.String(200))
    city = db.Column(db.String(100))
    country = db.Column(db.String(100))
    postal_code = db.Column(db.String(20))
    
    # Account settings
    role = db.Column(db.String(20), default='customer')  # customer, seller, admin
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Profile picture
    profile_image = db.Column(db.String(200), default='default_profile.png')
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ---- Relationships ----
    # These define connections to other tables
    
    # User preferences (one-to-one relationship)
    preferences = db.relationship('UserPreference', backref='user', uselist=False, 
                                  cascade='all, delete-orphan')
    
    # Orders placed by this user (one-to-many)
    orders = db.relationship('Order', backref='customer', lazy='dynamic',
                            foreign_keys='Order.user_id')
    
    # If user is a seller, their seller profile
    seller_profile = db.relationship('Seller', backref='user', uselist=False,
                                    cascade='all, delete-orphan')
    
    # Reviews written by this user
    reviews = db.relationship('Review', backref='reviewer', lazy='dynamic')
    
    # Wishlisted parts (many-to-many through wishlist table)
    wishlisted_parts = db.relationship('SparePart', secondary=wishlist,
                                       backref=db.backref('wishlisted_by', lazy='dynamic'))
    
    # ---- Methods ----
    
    def set_password(self, password):
        """
        Hash and store the password securely.
        
        We never store plain text passwords! Instead, we store a hash
        that can verify the password but can't be reversed.
        
        Args:
            password: The plain text password from the user
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verify a password against the stored hash.
        
        Args:
            password: The plain text password to check
            
        Returns:
            True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        """Return user's full name."""
        return f"{self.first_name} {self.last_name}"
    
    def is_admin(self):
        """Check if user has admin privileges."""
        return self.role == 'admin'
    
    def is_seller(self):
        """Check if user is a seller."""
        return self.role == 'seller'
    
    def __repr__(self):
        """String representation of User (for debugging)."""
        return f'<User {self.email}>'


# ============================================================
# USER PREFERENCES MODEL
# ============================================================

class UserPreference(db.Model):
    """
    Stores user preferences for searching and filtering.
    
    Based on the client requirements:
    - Car brand, model, year, engine type preferences
    - Budget range for spare parts
    - Preferred seller location (local/abroad)
    - Delivery preferences (fast shipping, COD, etc.)
    """
    
    __tablename__ = 'user_preference'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Car preferences
    preferred_car_brand = db.Column(db.String(50))
    preferred_car_model = db.Column(db.String(50))
    preferred_year_from = db.Column(db.Integer)
    preferred_year_to = db.Column(db.Integer)
    preferred_engine_type = db.Column(db.String(50))
    
    # Budget preferences
    budget_min = db.Column(db.Float, default=0)
    budget_max = db.Column(db.Float, default=10000)
    
    # Location preferences
    # 'local', 'abroad', 'any'
    seller_location_preference = db.Column(db.String(20), default='any')
    preferred_country = db.Column(db.String(100))
    
    # Delivery preferences
    # JSON-like string storing multiple preferences
    delivery_preference = db.Column(db.String(200), default='standard')
    cash_on_delivery = db.Column(db.Boolean, default=False)
    
    # Notification preferences
    email_notifications = db.Column(db.Boolean, default=True)
    price_drop_alerts = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<UserPreference for User {self.user_id}>'


# ============================================================
# SELLER MODEL
# ============================================================

class Seller(db.Model):
    """
    Seller profile - additional information for users who sell parts.
    
    Features from requirements:
    - Verification badge
    - Location information
    - Rating system
    - Business details
    """
    
    __tablename__ = 'seller'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Business information
    business_name = db.Column(db.String(100), nullable=False)
    business_description = db.Column(db.Text)
    business_license = db.Column(db.String(100))
    
    # Location
    business_address = db.Column(db.String(200))
    business_city = db.Column(db.String(100))
    business_country = db.Column(db.String(100))
    is_local = db.Column(db.Boolean, default=True)  # Local or international seller
    
    # Verification
    is_verified = db.Column(db.Boolean, default=False)
    verification_date = db.Column(db.DateTime)
    verification_badge = db.Column(db.String(50))  # 'bronze', 'silver', 'gold'
    
    # Rating (calculated from reviews)
    average_rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    total_sales = db.Column(db.Integer, default=0)
    
    # Contact
    business_phone = db.Column(db.String(20))
    business_email = db.Column(db.String(120))
    website = db.Column(db.String(200))
    
    # Shipping options offered
    offers_fast_shipping = db.Column(db.Boolean, default=False)
    offers_cod = db.Column(db.Boolean, default=False)  # Cash on Delivery
    shipping_countries = db.Column(db.Text)  # Comma-separated list
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    spare_parts = db.relationship('SparePart', backref='seller', lazy='dynamic')
    
    def update_rating(self):
        """Recalculate average rating from all reviews."""
        reviews = Review.query.filter_by(seller_id=self.id).all()
        if reviews:
            self.average_rating = sum(r.rating for r in reviews) / len(reviews)
            self.total_reviews = len(reviews)
        else:
            self.average_rating = 0.0
            self.total_reviews = 0
    
    def __repr__(self):
        return f'<Seller {self.business_name}>'


# ============================================================
# CAR BRAND MODEL
# ============================================================

class CarBrand(db.Model):
    """
    Car manufacturer/brand (e.g., BMW, Mercedes, Toyota).
    
    Used for organizing parts by car brand.
    """
    
    __tablename__ = 'car_brand'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    logo = db.Column(db.String(200))  # Path to logo image
    country_of_origin = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    models = db.relationship('CarModel', backref='brand', lazy='dynamic')
    
    def __repr__(self):
        return f'<CarBrand {self.name}>'


# ============================================================
# CAR MODEL
# ============================================================

class CarModel(db.Model):
    """
    Specific car model (e.g., BMW E46, Mercedes W124).
    
    Includes year range and engine types for compatibility matching.
    """
    
    __tablename__ = 'car_model'
    
    id = db.Column(db.Integer, primary_key=True)
    brand_id = db.Column(db.Integer, db.ForeignKey('car_brand.id'), nullable=False)
    
    name = db.Column(db.String(100), nullable=False)  # e.g., "3 Series E46"
    code = db.Column(db.String(50))  # e.g., "E46"
    
    # Year range
    year_start = db.Column(db.Integer, nullable=False)  # e.g., 2000
    year_end = db.Column(db.Integer)  # e.g., 2006 (None if still in production)
    
    # Engine types available for this model
    engine_types = db.Column(db.String(200))  # e.g., "2.0L I4, 2.5L I6, 3.0L I6"
    
    image = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    
    # Compatible parts (many-to-many)
    compatible_parts = db.relationship('SparePart', secondary=part_compatibility,
                                       backref=db.backref('compatible_models', lazy='dynamic'))
    
    @property
    def full_name(self):
        """Return full model name with brand."""
        return f"{self.brand.name} {self.name}"
    
    @property
    def year_range(self):
        """Return formatted year range."""
        if self.year_end:
            return f"{self.year_start}-{self.year_end}"
        return f"{self.year_start}-present"
    
    def __repr__(self):
        return f'<CarModel {self.full_name}>'


# ============================================================
# PART CATEGORY MODEL
# ============================================================

class PartCategory(db.Model):
    """
    Category for organizing spare parts (e.g., Engine, Brakes, Interior).
    
    Supports hierarchical categories with parent-child relationships.
    """
    
    __tablename__ = 'part_category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)  # URL-friendly name
    description = db.Column(db.Text)
    image = db.Column(db.String(200))
    
    # Parent category (for sub-categories)
    parent_id = db.Column(db.Integer, db.ForeignKey('part_category.id'))
    
    is_active = db.Column(db.Boolean, default=True)
    display_order = db.Column(db.Integer, default=0)  # For custom ordering
    
    # Self-referential relationship for subcategories
    subcategories = db.relationship('PartCategory',
                                   backref=db.backref('parent', remote_side=[id]),
                                   lazy='dynamic')
    
    # Parts in this category
    parts = db.relationship('SparePart', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<PartCategory {self.name}>'


# ============================================================
# SPARE PART MODEL
# ============================================================

class SparePart(db.Model):
    """
    The main product model - represents a spare part listing.
    
    Contains all information needed for the catalog:
    - Part details (name, number, description)
    - Pricing and stock
    - Condition (new, used, refurbished)
    - Compatibility information
    - Seller information
    """
    
    __tablename__ = 'spare_part'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Basic information
    name = db.Column(db.String(200), nullable=False)
    part_number = db.Column(db.String(100), index=True)  # OEM or aftermarket part number
    description = db.Column(db.Text)
    
    # Foreign keys
    seller_id = db.Column(db.Integer, db.ForeignKey('seller.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('part_category.id'))
    
    # Pricing
    price = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)  # For showing discounts
    # Currency code, e.g. 'IDR' for Indonesian Rupiah
    currency = db.Column(db.String(10), default='IDR')
    
    # Stock
    stock_quantity = db.Column(db.Integer, default=0)
    is_available = db.Column(db.Boolean, default=True)
    
    # Condition
    # 'new', 'used_excellent', 'used_good', 'used_fair', 'refurbished'
    condition = db.Column(db.String(50), default='new')
    condition_description = db.Column(db.Text)
    
    # Images (store paths, comma-separated for multiple)
    main_image = db.Column(db.String(200), default='default_part.png')
    additional_images = db.Column(db.Text)  # Comma-separated paths
    
    # Specifications
    weight = db.Column(db.Float)  # in kg
    dimensions = db.Column(db.String(100))  # e.g., "30x20x15 cm"
    material = db.Column(db.String(100))
    manufacturer = db.Column(db.String(100))  # OEM manufacturer
    
    # Shipping
    shipping_weight = db.Column(db.Float)
    shipping_from = db.Column(db.String(100))  # City/Country
    estimated_delivery_days = db.Column(db.Integer)
    
    # Stats
    view_count = db.Column(db.Integer, default=0)
    sold_count = db.Column(db.Integer, default=0)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    reviews = db.relationship('Review', backref='part', lazy='dynamic')
    order_items = db.relationship('OrderItem', backref='part', lazy='dynamic')
    
    @property
    def average_rating(self):
        """Calculate average rating from reviews."""
        reviews = self.reviews.all()
        if reviews:
            return sum(r.rating for r in reviews) / len(reviews)
        return 0.0
    
    @property
    def discount_percentage(self):
        """Calculate discount percentage if original price exists."""
        if self.original_price and self.original_price > self.price:
            return int((1 - self.price / self.original_price) * 100)
        return 0
    
    @property
    def is_on_sale(self):
        """Check if part is on sale."""
        return self.original_price is not None and self.original_price > self.price
    
    def increment_view(self):
        """Increment view count."""
        self.view_count += 1
    
    def get_additional_images_list(self):
        """Return list of additional image paths."""
        if self.additional_images:
            return [img.strip() for img in self.additional_images.split(',')]
        return []
    
    def __repr__(self):
        return f'<SparePart {self.name}>'


# ============================================================
# ORDER MODEL
# ============================================================

class Order(db.Model):
    """
    Represents a customer order.
    
    Tracks the entire order lifecycle from placement to delivery.
    """
    
    __tablename__ = 'order'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Order number (for customer reference)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    
    # Customer
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Status tracking
    # 'pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded'
    status = db.Column(db.String(50), default='pending')
    
    # Pricing
    subtotal = db.Column(db.Float, nullable=False)
    shipping_cost = db.Column(db.Float, default=0)
    tax = db.Column(db.Float, default=0)
    discount = db.Column(db.Float, default=0)
    total = db.Column(db.Float, nullable=False)
    # Currency code, e.g. 'IDR' for Indonesian Rupiah
    currency = db.Column(db.String(10), default='IDR')
    
    # Payment
    # 'credit_card', 'paypal', 'cod' (cash on delivery)
    payment_method = db.Column(db.String(50))
    payment_status = db.Column(db.String(50), default='pending')  # pending, paid, failed
    payment_date = db.Column(db.DateTime)
    transaction_id = db.Column(db.String(100))
    
    # Shipping address
    shipping_name = db.Column(db.String(100))
    shipping_address = db.Column(db.String(200))
    shipping_city = db.Column(db.String(100))
    shipping_country = db.Column(db.String(100))
    shipping_postal_code = db.Column(db.String(20))
    shipping_phone = db.Column(db.String(20))
    
    # Delivery
    shipping_method = db.Column(db.String(50))  # 'standard', 'express', 'overnight'
    tracking_number = db.Column(db.String(100))
    estimated_delivery = db.Column(db.DateTime)
    actual_delivery = db.Column(db.DateTime)
    
    # Notes
    customer_notes = db.Column(db.Text)
    admin_notes = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy='dynamic',
                           cascade='all, delete-orphan')
    status_history = db.relationship('OrderStatusHistory', backref='order', lazy='dynamic',
                                    cascade='all, delete-orphan')
    
    @staticmethod
    def generate_order_number():
        """Generate a unique order number."""
        import random
        import string
        prefix = datetime.utcnow().strftime('%Y%m%d')
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"ORD-{prefix}-{suffix}"
    
    def add_status_update(self, status, notes=None):
        """Add a status update to order history."""
        self.status = status
        history = OrderStatusHistory(
            order_id=self.id,
            status=status,
            notes=notes
        )
        db.session.add(history)
    
    def __repr__(self):
        return f'<Order {self.order_number}>'


# ============================================================
# ORDER ITEM MODEL
# ============================================================

class OrderItem(db.Model):
    """
    Individual item within an order.
    
    Stores snapshot of part details at time of purchase
    (in case part details change later).
    """
    
    __tablename__ = 'order_item'
    
    id = db.Column(db.Integer, primary_key=True)
    
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    part_id = db.Column(db.Integer, db.ForeignKey('spare_part.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('seller.id'), nullable=False)
    
    # Snapshot of part details at purchase time
    part_name = db.Column(db.String(200), nullable=False)
    part_number = db.Column(db.String(100))
    
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # Item-specific status (for multi-seller orders)
    status = db.Column(db.String(50), default='pending')
    
    def __repr__(self):
        return f'<OrderItem {self.part_name} x{self.quantity}>'


# ============================================================
# ORDER STATUS HISTORY MODEL
# ============================================================

class OrderStatusHistory(db.Model):
    """
    Tracks all status changes for an order.
    
    Used for order tracking feature - shows timeline of order progress.
    """
    
    __tablename__ = 'order_status_history'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    
    status = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<OrderStatusHistory {self.status}>'


# ============================================================
# REVIEW MODEL
# ============================================================

class Review(db.Model):
    """
    Customer review for parts and sellers.
    
    Supports both part reviews and seller reviews.
    """
    
    __tablename__ = 'review'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Who wrote the review
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # What is being reviewed (part or seller or both)
    part_id = db.Column(db.Integer, db.ForeignKey('spare_part.id'))
    seller_id = db.Column(db.Integer, db.ForeignKey('seller.id'))
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))  # Link to order
    
    # Review content
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    
    # Pros and cons
    pros = db.Column(db.Text)
    cons = db.Column(db.Text)
    
    # Verified purchase
    is_verified_purchase = db.Column(db.Boolean, default=False)
    
    # Moderation
    is_approved = db.Column(db.Boolean, default=True)
    is_reported = db.Column(db.Boolean, default=False)
    
    # Helpfulness
    helpful_count = db.Column(db.Integer, default=0)
    not_helpful_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Review {self.rating} stars>'


# ============================================================
# CART MODEL
# ============================================================

class Cart(db.Model):
    """
    Shopping cart for users.
    
    Stores items before checkout.
    """
    
    __tablename__ = 'cart'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    items = db.relationship('CartItem', backref='cart', lazy='dynamic',
                           cascade='all, delete-orphan')
    user = db.relationship('User', backref=db.backref('cart', uselist=False))
    
    @property
    def total(self):
        """Calculate cart total."""
        return sum(item.total_price for item in self.items)
    
    @property
    def item_count(self):
        """Get total number of items."""
        return sum(item.quantity for item in self.items)
    
    def add_item(self, part, quantity=1):
        """Add item to cart or update quantity if exists."""
        existing_item = self.items.filter_by(part_id=part.id).first()
        if existing_item:
            existing_item.quantity += quantity
        else:
            item = CartItem(cart_id=self.id, part_id=part.id, quantity=quantity)
            db.session.add(item)
    
    def remove_item(self, part_id):
        """Remove item from cart."""
        item = self.items.filter_by(part_id=part_id).first()
        if item:
            db.session.delete(item)
    
    def clear(self):
        """Remove all items from cart."""
        for item in self.items:
            db.session.delete(item)
    
    def __repr__(self):
        return f'<Cart for User {self.user_id}>'


class CartItem(db.Model):
    """
    Individual item in a shopping cart.
    """
    
    __tablename__ = 'cart_item'
    
    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey('cart.id'), nullable=False)
    part_id = db.Column(db.Integer, db.ForeignKey('spare_part.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    part = db.relationship('SparePart')
    
    @property
    def total_price(self):
        """Calculate item total."""
        return self.part.price * self.quantity
    
    def __repr__(self):
        return f'<CartItem {self.part_id} x{self.quantity}>'


# ============================================================
# SAVED SEARCH MODEL
# ============================================================

class SavedSearch(db.Model):
    """
    Stores user's saved searches for quick access.
    
    Allows users to save their search criteria and get notified
    when matching parts are added.
    """
    
    __tablename__ = 'saved_search'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    name = db.Column(db.String(100))  # User-defined name for the search
    
    # Search criteria
    keywords = db.Column(db.String(200))
    car_brand_id = db.Column(db.Integer, db.ForeignKey('car_brand.id'))
    car_model_id = db.Column(db.Integer, db.ForeignKey('car_model.id'))
    category_id = db.Column(db.Integer, db.ForeignKey('part_category.id'))
    
    min_price = db.Column(db.Float)
    max_price = db.Column(db.Float)
    condition = db.Column(db.String(50))
    
    # Notification preference
    notify_on_new = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_checked = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('saved_searches', lazy='dynamic'))
    
    def __repr__(self):
        return f'<SavedSearch {self.name}>'
