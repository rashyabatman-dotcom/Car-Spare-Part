"""
============================================================
FORMS FOR CAR SPARE PARTS E-COMMERCE
============================================================

This file contains all the forms used in the application.
Forms handle user input validation and security (CSRF protection).

Flask-WTF makes form handling easy and secure:
- Automatic CSRF (Cross-Site Request Forgery) protection
- Built-in validation (email format, required fields, etc.)
- Easy rendering in templates

For beginners:
- Forms define what data users can submit
- Validators check if the data is correct before processing
- CSRF tokens prevent malicious form submissions
============================================================
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, 
    PasswordField, 
    TextAreaField, 
    SelectField,
    IntegerField, 
    FloatField, 
    BooleanField, 
    SubmitField,
    HiddenField
)
from wtforms.validators import (
    DataRequired,      # Field must not be empty
    Email,             # Must be valid email format
    EqualTo,           # Must match another field (for password confirmation)
    Length,            # String length constraints
    NumberRange,       # Number within range
    Optional,          # Field is optional
    ValidationError,   # For custom validation errors
    Regexp             # Match a regular expression
)


# ============================================================
# AUTHENTICATION FORMS
# ============================================================

class LoginForm(FlaskForm):
    """
    Login form for user authentication.
    
    Fields:
        email: User's email address
        password: User's password
        remember_me: Option to stay logged in
    """
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email address')
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required')
    ])
    
    remember_me = BooleanField('Remember Me')
    
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """
    Registration form for new users.
    
    Includes validation for:
    - Valid email format
    - Password strength and confirmation
    - Required personal information
    """
    
    # Account credentials
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email address'),
        Length(max=120, message='Email must be less than 120 characters')
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=8, message='Password must be at least 8 characters'),
        Regexp(
            r'^(?=.*[A-Za-z])(?=.*\d)',
            message='Password must contain at least one letter and one number'
        )
    ])
    
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('password', message='Passwords must match')
    ])
    
    # Personal information
    first_name = StringField('First Name', validators=[
        DataRequired(message='First name is required'),
        Length(min=2, max=50, message='First name must be 2-50 characters')
    ])
    
    last_name = StringField('Last Name', validators=[
        DataRequired(message='Last name is required'),
        Length(min=2, max=50, message='Last name must be 2-50 characters')
    ])
    
    phone = StringField('Phone Number', validators=[
        Optional(),
        Length(max=20, message='Phone number must be less than 20 characters')
    ])
    
    # Agreement
    agree_terms = BooleanField('I agree to the Terms of Service and Privacy Policy', 
                               validators=[DataRequired(message='You must agree to the terms')])
    
    submit = SubmitField('Create Account')


class ForgotPasswordForm(FlaskForm):
    """Form for requesting password reset."""
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email address')
    ])
    
    submit = SubmitField('Reset Password')


class ResetPasswordForm(FlaskForm):
    """Form for setting a new password."""
    
    password = PasswordField('New Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=8, message='Password must be at least 8 characters')
    ])
    
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('password', message='Passwords must match')
    ])
    
    submit = SubmitField('Update Password')


# ============================================================
# USER PROFILE FORMS
# ============================================================

class ProfileForm(FlaskForm):
    """Form for updating user profile information."""
    
    first_name = StringField('First Name', validators=[
        DataRequired(message='First name is required'),
        Length(min=2, max=50)
    ])
    
    last_name = StringField('Last Name', validators=[
        DataRequired(message='Last name is required'),
        Length(min=2, max=50)
    ])
    
    phone = StringField('Phone Number', validators=[
        Optional(),
        Length(max=20)
    ])
    
    address = StringField('Address', validators=[
        Optional(),
        Length(max=200)
    ])
    
    city = StringField('City', validators=[
        Optional(),
        Length(max=100)
    ])
    
    country = SelectField('Country', validators=[Optional()], choices=[])
    
    postal_code = StringField('Postal Code', validators=[
        Optional(),
        Length(max=20)
    ])
    
    profile_image = FileField('Profile Picture', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    
    submit = SubmitField('Update Profile')


class ChangePasswordForm(FlaskForm):
    """Form for changing user password."""
    
    current_password = PasswordField('Current Password', validators=[
        DataRequired(message='Current password is required')
    ])
    
    new_password = PasswordField('New Password', validators=[
        DataRequired(message='New password is required'),
        Length(min=8, message='Password must be at least 8 characters')
    ])
    
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('new_password', message='Passwords must match')
    ])
    
    submit = SubmitField('Change Password')


# ============================================================
# USER PREFERENCES FORM
# ============================================================

class PreferencesForm(FlaskForm):
    """
    Form for user preferences (smart search settings).
    
    Based on client requirements:
    - Car preferences (brand, model, year range, engine type)
    - Budget range
    - Seller location preference
    - Delivery preferences
    """
    
    # Car preferences
    preferred_car_brand = SelectField('Preferred Car Brand', validators=[Optional()], 
                                      choices=[], coerce=int)
    
    preferred_car_model = SelectField('Preferred Car Model', validators=[Optional()], 
                                      choices=[], coerce=int)
    
    preferred_year_from = IntegerField('Year From', validators=[
        Optional(),
        NumberRange(min=1950, max=2026, message='Enter a valid year')
    ])
    
    preferred_year_to = IntegerField('Year To', validators=[
        Optional(),
        NumberRange(min=1950, max=2026, message='Enter a valid year')
    ])
    
    preferred_engine_type = StringField('Engine Type', validators=[
        Optional(),
        Length(max=50)
    ])
    
    # Budget preferences
    budget_min = FloatField('Minimum Budget ($)', validators=[
        Optional(),
        NumberRange(min=0, message='Budget must be positive')
    ])
    
    budget_max = FloatField('Maximum Budget ($)', validators=[
        Optional(),
        NumberRange(min=0, message='Budget must be positive')
    ])
    
    # Location preferences
    seller_location_preference = SelectField('Seller Location', choices=[
        ('any', 'Any Location'),
        ('local', 'Local Sellers Only'),
        ('abroad', 'International Sellers')
    ])
    
    preferred_country = SelectField('Preferred Country', validators=[Optional()], choices=[])
    
    # Delivery preferences
    delivery_preference = SelectField('Delivery Preference', choices=[
        ('standard', 'Standard Shipping'),
        ('express', 'Express Shipping'),
        ('overnight', 'Overnight Delivery')
    ])
    
    cash_on_delivery = BooleanField('Cash on Delivery')
    
    # Notifications
    email_notifications = BooleanField('Email Notifications')
    price_drop_alerts = BooleanField('Price Drop Alerts')
    
    submit = SubmitField('Save Preferences')


# ============================================================
# SEARCH FORMS
# ============================================================

class SearchForm(FlaskForm):
    """
    Main search form for finding spare parts.
    
    Supports smart search with multiple filters:
    - Keywords
    - Car brand/model/year
    - Part category
    - Price range
    - Condition
    - Seller options
    """
    
    # Basic search
    keywords = StringField('Search Parts', validators=[
        Optional(),
        Length(max=200)
    ])
    
    part_number = StringField('Part Number', validators=[
        Optional(),
        Length(max=100)
    ])
    
    # Car filters
    car_brand = SelectField('Car Brand', validators=[Optional()], 
                           choices=[], coerce=int)
    
    car_model = SelectField('Car Model', validators=[Optional()], 
                           choices=[], coerce=int)
    
    year = IntegerField('Year', validators=[
        Optional(),
        NumberRange(min=1950, max=2026)
    ])
    
    engine_type = StringField('Engine Type', validators=[Optional()])
    
    # Category filter
    category = SelectField('Category', validators=[Optional()], 
                          choices=[], coerce=int)
    
    # Price filter
    min_price = FloatField('Min Price', validators=[
        Optional(),
        NumberRange(min=0)
    ])
    
    max_price = FloatField('Max Price', validators=[
        Optional(),
        NumberRange(min=0)
    ])
    
    # Condition filter
    condition = SelectField('Condition', choices=[
        ('', 'All Conditions'),
        ('new', 'New'),
        ('used_excellent', 'Used - Excellent'),
        ('used_good', 'Used - Good'),
        ('used_fair', 'Used - Fair'),
        ('refurbished', 'Refurbished')
    ])
    
    # Seller filters
    verified_sellers_only = BooleanField('Verified Sellers Only')
    local_sellers_only = BooleanField('Local Sellers Only')
    
    # Sorting
    sort_by = SelectField('Sort By', choices=[
        ('relevance', 'Relevance'),
        ('price_low', 'Price: Low to High'),
        ('price_high', 'Price: High to Low'),
        ('newest', 'Newest First'),
        ('rating', 'Best Rated'),
        ('popular', 'Most Popular')
    ])
    
    submit = SubmitField('Search')


class SaveSearchForm(FlaskForm):
    """Form to save a search for later."""
    
    name = StringField('Search Name', validators=[
        DataRequired(message='Please name this search'),
        Length(max=100)
    ])
    
    notify_on_new = BooleanField('Notify me when new matching parts are added')
    
    submit = SubmitField('Save Search')


# ============================================================
# SPARE PART FORMS (FOR SELLERS)
# ============================================================

class SparePartForm(FlaskForm):
    """
    Form for sellers to add/edit spare parts.
    
    Comprehensive form covering all part details.
    """
    
    # Basic information
    name = StringField('Part Name', validators=[
        DataRequired(message='Part name is required'),
        Length(min=3, max=200, message='Name must be 3-200 characters')
    ])
    
    part_number = StringField('Part Number (OEM/Aftermarket)', validators=[
        Optional(),
        Length(max=100)
    ])
    
    description = TextAreaField('Description', validators=[
        Optional(),
        Length(max=5000, message='Description must be less than 5000 characters')
    ])
    
    # Category
    category_id = SelectField('Category', validators=[Optional()], 
                             choices=[], coerce=int)
    
    # Pricing
    price = FloatField('Price ($)', validators=[
        DataRequired(message='Price is required'),
        NumberRange(min=0.01, message='Price must be greater than 0')
    ])
    
    original_price = FloatField('Original Price (for discount display)', validators=[
        Optional(),
        NumberRange(min=0)
    ])
    
    # Stock
    stock_quantity = IntegerField('Stock Quantity', validators=[
        DataRequired(message='Stock quantity is required'),
        NumberRange(min=0, message='Stock cannot be negative')
    ])
    
    # Condition
    condition = SelectField('Condition', validators=[DataRequired()], choices=[
        ('new', 'New'),
        ('used_excellent', 'Used - Excellent'),
        ('used_good', 'Used - Good'),
        ('used_fair', 'Used - Fair'),
        ('refurbished', 'Refurbished')
    ])
    
    condition_description = TextAreaField('Condition Details', validators=[
        Optional(),
        Length(max=1000)
    ])
    
    # Images
    main_image = FileField('Main Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Images only!')
    ])
    
    # Specifications
    weight = FloatField('Weight (kg)', validators=[
        Optional(),
        NumberRange(min=0)
    ])
    
    dimensions = StringField('Dimensions (L x W x H cm)', validators=[
        Optional(),
        Length(max=100)
    ])
    
    material = StringField('Material', validators=[
        Optional(),
        Length(max=100)
    ])
    
    manufacturer = StringField('Manufacturer', validators=[
        Optional(),
        Length(max=100)
    ])
    
    # Shipping
    shipping_from = StringField('Shipping From (City/Country)', validators=[
        Optional(),
        Length(max=100)
    ])
    
    estimated_delivery_days = IntegerField('Estimated Delivery (days)', validators=[
        Optional(),
        NumberRange(min=1, max=90)
    ])
    
    # Status
    is_available = BooleanField('Available for Purchase', default=True)
    is_featured = BooleanField('Featured Part')
    
    # Car compatibility (will be handled with JavaScript for multiple selections)
    compatible_models = HiddenField('Compatible Models')
    
    submit = SubmitField('Save Part')


# ============================================================
# ORDER AND CHECKOUT FORMS
# ============================================================

class CheckoutForm(FlaskForm):
    """
    Checkout form for completing orders.
    
    Collects shipping and payment information.
    """
    
    # Shipping information
    shipping_name = StringField('Full Name', validators=[
        DataRequired(message='Name is required'),
        Length(max=100)
    ])
    
    shipping_address = TextAreaField('Address', validators=[
        DataRequired(message='Address is required'),
        Length(max=200)
    ])
    
    shipping_city = StringField('City', validators=[
        DataRequired(message='City is required'),
        Length(max=100)
    ])
    
    shipping_country = SelectField('Country', validators=[
        DataRequired(message='Country is required')
    ], choices=[])
    
    shipping_postal_code = StringField('Postal Code', validators=[
        DataRequired(message='Postal code is required'),
        Length(max=20)
    ])
    
    shipping_phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required'),
        Length(max=20)
    ])
    
    # Shipping method
    shipping_method = SelectField('Shipping Method', validators=[
        DataRequired(message='Please select a shipping method')
    ], choices=[
        ('standard', 'Standard Shipping (5-7 business days)'),
        ('express', 'Express Shipping (2-3 business days)'),
        ('overnight', 'Overnight Delivery (1 business day)')
    ])
    
    # Payment method
    payment_method = SelectField('Payment Method', validators=[
        DataRequired(message='Please select a payment method')
    ], choices=[
        ('credit_card', 'Credit / Debit Card'),
        ('ewallet', 'Digital Wallet (GoPay, OVO, DANA, ShopeePay)'),
        ('qris', 'QRIS'),
        ('virtual_account', 'Bank Virtual Account (BCA, Mandiri, BRI, CIMB Niaga, Danamon)'),
        ('cod', 'Cash on Delivery')
    ])
    
    # Notes
    customer_notes = TextAreaField('Order Notes (optional)', validators=[
        Optional(),
        Length(max=500)
    ])
    
    # Save shipping info
    save_address = BooleanField('Save this address for future orders')
    
    submit = SubmitField('Place Order')


class OrderTrackingForm(FlaskForm):
    """Form for tracking an order by order number."""
    
    order_number = StringField('Order Number', validators=[
        DataRequired(message='Order number is required'),
        Length(max=50)
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email')
    ])
    
    submit = SubmitField('Track Order')


# ============================================================
# REVIEW FORM
# ============================================================

class ReviewForm(FlaskForm):
    """
    Form for writing reviews on parts and sellers.
    """
    
    rating = SelectField('Rating', validators=[
        DataRequired(message='Please select a rating')
    ], choices=[
        ('5', '★★★★★ Excellent'),
        ('4', '★★★★☆ Good'),
        ('3', '★★★☆☆ Average'),
        ('2', '★★☆☆☆ Poor'),
        ('1', '★☆☆☆☆ Terrible')
    ], coerce=int)
    
    title = StringField('Review Title', validators=[
        DataRequired(message='Please add a title'),
        Length(min=5, max=200)
    ])
    
    content = TextAreaField('Your Review', validators=[
        DataRequired(message='Please write your review'),
        Length(min=20, max=2000, message='Review must be 20-2000 characters')
    ])
    
    pros = TextAreaField('Pros (optional)', validators=[
        Optional(),
        Length(max=500)
    ])
    
    cons = TextAreaField('Cons (optional)', validators=[
        Optional(),
        Length(max=500)
    ])
    
    submit = SubmitField('Submit Review')


# ============================================================
# SELLER FORMS
# ============================================================

class SellerRegistrationForm(FlaskForm):
    """
    Form for users to register as sellers.
    """
    
    business_name = StringField('Business Name', validators=[
        DataRequired(message='Business name is required'),
        Length(min=2, max=100)
    ])
    
    business_description = TextAreaField('Business Description', validators=[
        Optional(),
        Length(max=2000)
    ])
    
    business_license = StringField('Business License Number (optional)', validators=[
        Optional(),
        Length(max=100)
    ])
    
    business_address = StringField('Business Address', validators=[
        DataRequired(message='Address is required'),
        Length(max=200)
    ])
    
    business_city = StringField('City', validators=[
        DataRequired(message='City is required'),
        Length(max=100)
    ])
    
    business_country = SelectField('Country', validators=[
        DataRequired(message='Country is required')
    ], choices=[])
    
    business_phone = StringField('Business Phone', validators=[
        DataRequired(message='Phone is required'),
        Length(max=20)
    ])
    
    business_email = StringField('Business Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email')
    ])
    
    website = StringField('Website (optional)', validators=[
        Optional(),
        Length(max=200)
    ])
    
    # Shipping options
    offers_fast_shipping = BooleanField('Offer Express Shipping')
    offers_cod = BooleanField('Offer Cash on Delivery')
    
    shipping_countries = TextAreaField('Countries You Ship To (one per line)', validators=[
        Optional(),
        Length(max=1000)
    ])
    
    # Agreement
    agree_seller_terms = BooleanField('I agree to the Seller Terms and Conditions', 
                                      validators=[DataRequired(message='You must agree to the terms')])
    
    submit = SubmitField('Register as Seller')


# ============================================================
# ADMIN FORMS
# ============================================================

class AdminSellerVerificationForm(FlaskForm):
    """Form for admin to verify sellers."""
    
    is_verified = BooleanField('Verified')
    
    verification_badge = SelectField('Verification Badge', choices=[
        ('', 'No Badge'),
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold')
    ])
    
    notes = TextAreaField('Admin Notes', validators=[
        Optional(),
        Length(max=1000)
    ])
    
    submit = SubmitField('Update Verification')


class AdminOrderStatusForm(FlaskForm):
    """Form for admin to update order status."""
    
    status = SelectField('Order Status', validators=[
        DataRequired()
    ], choices=[
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded')
    ])
    
    tracking_number = StringField('Tracking Number', validators=[
        Optional(),
        Length(max=100)
    ])
    
    admin_notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=1000)
    ])
    
    submit = SubmitField('Update Status')


class CarBrandForm(FlaskForm):
    """Form for adding/editing car brands."""
    
    name = StringField('Brand Name', validators=[
        DataRequired(message='Brand name is required'),
        Length(min=1, max=50)
    ])
    
    country_of_origin = StringField('Country of Origin', validators=[
        Optional(),
        Length(max=50)
    ])
    
    logo = FileField('Brand Logo', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'svg'], 'Images only!')
    ])
    
    is_active = BooleanField('Active', default=True)
    
    submit = SubmitField('Save Brand')


class CarModelForm(FlaskForm):
    """Form for adding/editing car models."""
    
    brand_id = SelectField('Brand', validators=[
        DataRequired(message='Brand is required')
    ], coerce=int)
    
    name = StringField('Model Name', validators=[
        DataRequired(message='Model name is required'),
        Length(min=1, max=100)
    ])
    
    code = StringField('Model Code (e.g., E46)', validators=[
        Optional(),
        Length(max=50)
    ])
    
    year_start = IntegerField('Start Year', validators=[
        DataRequired(message='Start year is required'),
        NumberRange(min=1900, max=2030)
    ])
    
    year_end = IntegerField('End Year (leave empty if current)', validators=[
        Optional(),
        NumberRange(min=1900, max=2030)
    ])
    
    engine_types = StringField('Engine Types (comma-separated)', validators=[
        Optional(),
        Length(max=200)
    ])
    
    is_active = BooleanField('Active', default=True)
    
    submit = SubmitField('Save Model')


class PartCategoryForm(FlaskForm):
    """Form for adding/editing part categories."""
    
    name = StringField('Category Name', validators=[
        DataRequired(message='Category name is required'),
        Length(min=1, max=100)
    ])
    
    slug = StringField('URL Slug', validators=[
        DataRequired(message='Slug is required'),
        Length(min=1, max=100),
        Regexp(r'^[a-z0-9-]+$', message='Slug must contain only lowercase letters, numbers, and hyphens')
    ])
    
    description = TextAreaField('Description', validators=[
        Optional(),
        Length(max=1000)
    ])
    
    parent_id = SelectField('Parent Category', validators=[Optional()], 
                           coerce=int, choices=[])
    
    image = FileField('Category Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    
    is_active = BooleanField('Active', default=True)
    
    display_order = IntegerField('Display Order', validators=[
        Optional(),
        NumberRange(min=0)
    ], default=0)
    
    submit = SubmitField('Save Category')


# ============================================================
# COMPARISON FORM
# ============================================================

class CompareForm(FlaskForm):
    """Form for comparing multiple parts."""
    
    # Part IDs will be passed as hidden fields
    part_ids = HiddenField('Part IDs')
    
    submit = SubmitField('Compare Selected')


# ============================================================
# CONTACT FORM
# ============================================================

class ContactForm(FlaskForm):
    """Contact form for support requests."""
    
    name = StringField('Your Name', validators=[
        DataRequired(message='Name is required'),
        Length(min=2, max=100)
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email')
    ])
    
    subject = StringField('Subject', validators=[
        DataRequired(message='Subject is required'),
        Length(min=5, max=200)
    ])
    
    message = TextAreaField('Message', validators=[
        DataRequired(message='Message is required'),
        Length(min=20, max=5000, message='Message must be 20-5000 characters')
    ])
    
    submit = SubmitField('Send Message')
