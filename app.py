"""
============================================================
MAIN APPLICATION FILE - CAR SPARE PARTS E-COMMERCE
============================================================

This is the main entry point for the Flask application.
It sets up the Flask app, database, and registers all routes.

How Flask works (for beginners):
1. Flask is a "micro" web framework - lightweight but powerful
2. Routes define URLs and what happens when users visit them
3. Templates render HTML pages with dynamic data
4. The application object (app) ties everything together

To run the application:
    python app.py

Or in development mode:
    flask run --debug
============================================================
"""

import os
from datetime import datetime
from functools import wraps

from flask import (
    Flask, 
    render_template, 
    redirect, 
    url_for, 
    flash, 
    request,
    jsonify,
    abort,
    session
)
from flask_login import (
    LoginManager, 
    login_user, 
    logout_user, 
    login_required,
    current_user
)
from flask_wtf.csrf import CSRFProtect

from config import config
from models import (
    db, 
    User, 
    UserPreference,
    Seller,
    CarBrand,
    CarModel,
    PartCategory,
    SparePart,
    Order,
    OrderItem,
    OrderStatusHistory,
    Review,
    Cart,
    CartItem,
    SavedSearch
)
from forms import (
    LoginForm,
    RegistrationForm,
    ProfileForm,
    PreferencesForm,
    ChangePasswordForm,
    SearchForm,
    SparePartForm,
    CheckoutForm,
    ReviewForm,
    SellerRegistrationForm,
    CarBrandForm,
    CarModelForm,
    PartCategoryForm,
    OrderTrackingForm,
    AdminSellerVerificationForm,
    AdminOrderStatusForm,
    ContactForm
)


# ============================================================
# APPLICATION FACTORY
# ============================================================

def create_app(config_name='default'):
    """
    Application factory function.
    
    This pattern allows us to create multiple app instances
    with different configurations (useful for testing).
    
    Args:
        config_name: Which configuration to use ('development', 'production', 'testing')
    
    Returns:
        Configured Flask application
    """
    
    # Create Flask application instance
    # __name__ tells Flask where to find templates and static files
    app = Flask(__name__)
    
    # Load configuration from config.py
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    # Extensions need to be initialized with the app
    db.init_app(app)
    
    # Initialize CSRF protection
    csrf = CSRFProtect()
    csrf.init_app(app)
    
    # Setup Flask-Login for user session management
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'  # Redirect here if @login_required fails
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """
        Flask-Login callback to load a user from the database.
        
        This is called on every request to get the current user.
        """
        return User.query.get(int(user_id))
    
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Create instance folder for database
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
    
    # Ensure database tables exist on every startup (idempotent - only creates missing tables)
    with app.app_context():
        db.create_all()
        # Seed database on startup (development only; idempotent - skips existing data)
        if app.config.get('SEED_ON_STARTUP', False):
            from seed import seed_database
            seed_database()
    
    # Register context processors (make variables available in all templates)
    @app.context_processor
    def inject_globals():
        """
        Context processor to inject global variables into templates.
        
        These variables are available in every template without
        explicitly passing them.
        """
        cart_count = 0
        if current_user.is_authenticated:
            cart = Cart.query.filter_by(user_id=current_user.id).first()
            if cart:
                cart_count = cart.item_count
        
        return {
            'app_name': app.config['APP_NAME'],
            'current_year': datetime.utcnow().year,
            'cart_count': cart_count,
            'categories': PartCategory.query.filter_by(parent_id=None, is_active=True).all(),
            'car_brands': CarBrand.query.filter_by(is_active=True).order_by(CarBrand.name).all()
        }
    
    @app.template_filter('idr')
    def format_idr(value):
        """
        Format a number as Indonesian Rupiah (e.g., Rp 1.250.000).
        """
        try:
            amount = float(value or 0)
        except (TypeError, ValueError):
            return "Rp 0"
        
        # Format with thousands separator then adapt to Indonesian style
        formatted = f"{amount:,.0f}".replace(",", ".")
        return f"Rp {formatted}"
    
    # ============================================================
    # CUSTOM DECORATORS
    # ============================================================
    
    def admin_required(f):
        """
        Decorator to require admin privileges.
        
        Use this on routes that only admins should access.
        Example: @admin_required
        """
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_admin():
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    
    def seller_required(f):
        """
        Decorator to require seller privileges.
        
        Use this on routes that only sellers should access.
        """
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_seller():
                flash('You need a seller account to access this page.', 'warning')
                return redirect(url_for('become_seller'))
            return f(*args, **kwargs)
        return decorated_function
    
    # ============================================================
    # HELPER FUNCTIONS
    # ============================================================
    
    def get_or_create_cart():
        """Get user's cart or create if doesn't exist."""
        if not current_user.is_authenticated:
            return None
        cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not cart:
            cart = Cart(user_id=current_user.id)
            db.session.add(cart)
            db.session.commit()
        return cart
    
    def allowed_file(filename):
        """Check if file extension is allowed."""
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']
    
    def save_uploaded_file(file, subfolder=''):
        """Save uploaded file and return filename."""
        if file and allowed_file(file.filename):
            from werkzeug.utils import secure_filename
            import uuid
            # Generate unique filename
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            
            # Create subfolder if needed
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder)
            os.makedirs(upload_path, exist_ok=True)
            
            # Save file
            file.save(os.path.join(upload_path, filename))
            return os.path.join(subfolder, filename)
        return None
    
    def get_country_choices():
        """Return list of countries for select fields, prioritizing Indonesia."""
        countries = [
            ('ID', 'Indonesia'),
            ('SG', 'Singapore'),
            ('MY', 'Malaysia'),
            ('TH', 'Thailand'),
            ('PH', 'Philippines'),
            ('VN', 'Vietnam'),
            ('US', 'United States'),
            ('GB', 'United Kingdom'),
            ('CA', 'Canada'),
            ('AU', 'Australia'),
            ('DE', 'Germany'),
            ('FR', 'France'),
            ('IT', 'Italy'),
            ('ES', 'Spain'),
            ('JP', 'Japan'),
            ('CN', 'China'),
            ('IN', 'India'),
            ('BR', 'Brazil'),
            ('MX', 'Mexico'),
            ('KR', 'South Korea'),
            ('NL', 'Netherlands'),
            # Add more as needed
        ]
        return [('', 'Select Country')] + countries
    
    # ============================================================
    # PUBLIC ROUTES
    # ============================================================
    
    @app.route('/')
    def index():
        """
        Homepage - displays featured parts, categories, and search.
        
        This is the main landing page users see first.
        """
        # Get featured parts
        featured_parts = SparePart.query.filter_by(
            is_featured=True, 
            is_available=True,
            is_active=True
        ).limit(8).all()
        
        # Get popular parts (by view count)
        popular_parts = SparePart.query.filter_by(
            is_available=True,
            is_active=True
        ).order_by(SparePart.view_count.desc()).limit(8).all()
        
        # Get recent parts
        recent_parts = SparePart.query.filter_by(
            is_available=True,
            is_active=True
        ).order_by(SparePart.created_at.desc()).limit(8).all()
        
        # Get main categories
        main_categories = PartCategory.query.filter_by(
            parent_id=None,
            is_active=True
        ).order_by(PartCategory.display_order).all()
        
        # Get top sellers
        top_sellers = Seller.query.filter_by(
            is_verified=True,
            is_active=True
        ).order_by(Seller.average_rating.desc()).limit(6).all()
        
        return render_template('index.html',
                             featured_parts=featured_parts,
                             popular_parts=popular_parts,
                             recent_parts=recent_parts,
                             main_categories=main_categories,
                             top_sellers=top_sellers)
    
    @app.route('/search')
    def search():
        """
        Search page with smart filtering.
        
        Handles the main search functionality with multiple filters:
        - Keywords
        - Car brand/model/year
        - Category
        - Price range
        - Condition
        - Seller options
        """
        form = SearchForm()
        
        # Populate select field choices
        form.car_brand.choices = [(0, 'All Brands')] + [
            (b.id, b.name) for b in CarBrand.query.filter_by(is_active=True).order_by(CarBrand.name).all()
        ]
        form.car_model.choices = [(0, 'All Models')]
        form.category.choices = [(0, 'All Categories')] + [
            (c.id, c.name) for c in PartCategory.query.filter_by(is_active=True).order_by(PartCategory.name).all()
        ]
        
        # Start building query
        query = SparePart.query.filter_by(is_active=True, is_available=True)
        
        # Apply filters from request args
        keywords = request.args.get('keywords', '')
        if keywords:
            search_term = f"%{keywords}%"
            query = query.filter(
                db.or_(
                    SparePart.name.ilike(search_term),
                    SparePart.description.ilike(search_term),
                    SparePart.part_number.ilike(search_term)
                )
            )
        
        # Part number filter
        part_number = request.args.get('part_number', '')
        if part_number:
            query = query.filter(SparePart.part_number.ilike(f"%{part_number}%"))
        
        # Category filter
        category_id = request.args.get('category', type=int)
        if category_id:
            query = query.filter(SparePart.category_id == category_id)
        
        # Price range filter
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        if min_price is not None:
            query = query.filter(SparePart.price >= min_price)
        if max_price is not None:
            query = query.filter(SparePart.price <= max_price)
        
        # Condition filter
        condition = request.args.get('condition', '')
        if condition:
            query = query.filter(SparePart.condition == condition)
        
        # Verified sellers only
        if request.args.get('verified_sellers_only'):
            query = query.join(Seller).filter(Seller.is_verified == True)
        
        # Car brand/model filter
        car_brand_id = request.args.get('car_brand', type=int)
        car_model_id = request.args.get('car_model', type=int)
        if car_model_id:
            query = query.filter(SparePart.compatible_models.any(CarModel.id == car_model_id))
        elif car_brand_id:
            query = query.filter(
                SparePart.compatible_models.any(CarModel.brand_id == car_brand_id)
            )
        
        # Sorting
        sort_by = request.args.get('sort_by', 'relevance')
        if sort_by == 'price_low':
            query = query.order_by(SparePart.price.asc())
        elif sort_by == 'price_high':
            query = query.order_by(SparePart.price.desc())
        elif sort_by == 'newest':
            query = query.order_by(SparePart.created_at.desc())
        elif sort_by == 'popular':
            query = query.order_by(SparePart.view_count.desc())
        else:
            query = query.order_by(SparePart.created_at.desc())
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        pagination = query.paginate(
            page=page, 
            per_page=app.config['PARTS_PER_PAGE'],
            error_out=False
        )
        parts = pagination.items

        # Build filters dict for template, excluding the page parameter
        # to avoid passing "page" twice to url_for in the template.
        filters = request.args.to_dict()
        filters.pop('page', None)
        
        return render_template('search.html',
                             form=form,
                             parts=parts,
                             pagination=pagination,
                             keywords=keywords,
                             filters=filters)
    
    @app.route('/part/<int:part_id>')
    def part_detail(part_id):
        """
        Part detail page.
        
        Shows all information about a specific spare part.
        """
        part = SparePart.query.get_or_404(part_id)
        
        # Increment view count
        part.increment_view()
        db.session.commit()
        
        # Get reviews
        reviews = Review.query.filter_by(
            part_id=part_id,
            is_approved=True
        ).order_by(Review.created_at.desc()).limit(10).all()
        
        # Get similar parts
        similar_parts = SparePart.query.filter(
            SparePart.id != part_id,
            SparePart.category_id == part.category_id,
            SparePart.is_available == True,
            SparePart.is_active == True
        ).limit(4).all()
        
        # Check if in user's wishlist
        in_wishlist = False
        if current_user.is_authenticated:
            in_wishlist = part in current_user.wishlisted_parts
        
        # Review form
        review_form = ReviewForm()
        
        return render_template('part_detail.html',
                             part=part,
                             reviews=reviews,
                             similar_parts=similar_parts,
                             in_wishlist=in_wishlist,
                             review_form=review_form)
    
    @app.route('/category/<slug>')
    def category(slug):
        """
        Category page - shows all parts in a category.
        """
        cat = PartCategory.query.filter_by(slug=slug, is_active=True).first_or_404()
        
        # Get all subcategory IDs
        category_ids = [cat.id]
        for subcat in cat.subcategories:
            category_ids.append(subcat.id)
        
        # Query parts
        query = SparePart.query.filter(
            SparePart.category_id.in_(category_ids),
            SparePart.is_available == True,
            SparePart.is_active == True
        )
        
        # Sorting
        sort_by = request.args.get('sort_by', 'newest')
        if sort_by == 'price_low':
            query = query.order_by(SparePart.price.asc())
        elif sort_by == 'price_high':
            query = query.order_by(SparePart.price.desc())
        else:
            query = query.order_by(SparePart.created_at.desc())
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        pagination = query.paginate(page=page, per_page=app.config['PARTS_PER_PAGE'])
        
        return render_template('category.html',
                             category=cat,
                             parts=pagination.items,
                             pagination=pagination)
    
    @app.route('/seller/<int:seller_id>')
    def seller_profile(seller_id):
        """
        Public seller profile page.
        """
        seller = Seller.query.get_or_404(seller_id)
        
        # Get seller's parts
        page = request.args.get('page', 1, type=int)
        parts = SparePart.query.filter_by(
            seller_id=seller_id,
            is_available=True,
            is_active=True
        ).paginate(page=page, per_page=app.config['PARTS_PER_PAGE'])
        
        # Get seller reviews
        reviews = Review.query.filter_by(
            seller_id=seller_id,
            is_approved=True
        ).order_by(Review.created_at.desc()).limit(10).all()
        
        return render_template('seller_profile.html',
                             seller=seller,
                             parts=parts,
                             reviews=reviews)
    
    # ============================================================
    # AUTHENTICATION ROUTES
    # ============================================================
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """
        User login page.
        
        GET: Display login form
        POST: Process login attempt
        """
        # Redirect if already logged in
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        form = LoginForm()
        
        if form.validate_on_submit():
            # Find user by email
            user = User.query.filter_by(email=form.email.data.lower()).first()
            
            # Check password
            if user and user.check_password(form.password.data):
                if not user.is_active:
                    flash('Your account has been deactivated. Please contact support.', 'danger')
                    return redirect(url_for('login'))
                
                # Log in the user
                login_user(user, remember=form.remember_me.data)
                flash(f'Welcome back, {user.first_name}!', 'success')
                
                # Redirect to requested page or home
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('index'))
            else:
                flash('Invalid email or password. Please try again.', 'danger')
        
        return render_template('auth/login.html', form=form)
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """
        User registration page.
        """
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        form = RegistrationForm()
        
        if form.validate_on_submit():
            # Check if email already exists
            if User.query.filter_by(email=form.email.data.lower()).first():
                flash('An account with this email already exists.', 'danger')
                return render_template('auth/register.html', form=form)
            
            # Create new user
            user = User(
                email=form.email.data.lower(),
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                phone=form.phone.data
            )
            user.set_password(form.password.data)
            
            # Create default preferences
            preferences = UserPreference(user=user)
            
            db.session.add(user)
            db.session.add(preferences)
            db.session.commit()
            
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        
        return render_template('auth/register.html', form=form)
    
    @app.route('/logout')
    @login_required
    def logout():
        """Log out the current user."""
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('index'))
    
    # ============================================================
    # USER ACCOUNT ROUTES
    # ============================================================
    
    @app.route('/account')
    @login_required
    def account():
        """User account dashboard."""
        # Get recent orders
        recent_orders = Order.query.filter_by(
            user_id=current_user.id
        ).order_by(Order.created_at.desc()).limit(5).all()
        
        return render_template('account/dashboard.html',
                             recent_orders=recent_orders)
    
    @app.route('/account/profile', methods=['GET', 'POST'])
    @login_required
    def edit_profile():
        """Edit user profile."""
        form = ProfileForm(obj=current_user)
        form.country.choices = get_country_choices()
        
        if form.validate_on_submit():
            current_user.first_name = form.first_name.data
            current_user.last_name = form.last_name.data
            current_user.phone = form.phone.data
            current_user.address = form.address.data
            current_user.city = form.city.data
            current_user.country = form.country.data
            current_user.postal_code = form.postal_code.data
            
            # Handle profile image upload
            if form.profile_image.data:
                filename = save_uploaded_file(form.profile_image.data, 'profiles')
                if filename:
                    current_user.profile_image = filename
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('account'))
        
        return render_template('account/profile.html', form=form)
    
    @app.route('/account/preferences', methods=['GET', 'POST'])
    @login_required
    def edit_preferences():
        """Edit user preferences for smart search."""
        # Get or create preferences
        preferences = current_user.preferences
        if not preferences:
            preferences = UserPreference(user_id=current_user.id)
            db.session.add(preferences)
            db.session.commit()
        
        form = PreferencesForm(obj=preferences)
        
        # Populate choices
        form.preferred_car_brand.choices = [(0, 'No Preference')] + [
            (b.id, b.name) for b in CarBrand.query.filter_by(is_active=True).order_by(CarBrand.name).all()
        ]
        form.preferred_car_model.choices = [(0, 'No Preference')]
        form.preferred_country.choices = get_country_choices()
        
        if form.validate_on_submit():
            preferences.preferred_car_brand = str(form.preferred_car_brand.data) if form.preferred_car_brand.data else None
            preferences.budget_min = form.budget_min.data
            preferences.budget_max = form.budget_max.data
            preferences.seller_location_preference = form.seller_location_preference.data
            preferences.preferred_country = form.preferred_country.data
            preferences.delivery_preference = form.delivery_preference.data
            preferences.cash_on_delivery = form.cash_on_delivery.data
            preferences.email_notifications = form.email_notifications.data
            preferences.price_drop_alerts = form.price_drop_alerts.data
            preferences.preferred_year_from = form.preferred_year_from.data
            preferences.preferred_year_to = form.preferred_year_to.data
            
            db.session.commit()
            flash('Preferences saved successfully!', 'success')
            return redirect(url_for('account'))
        
        return render_template('account/preferences.html', form=form)
    
    @app.route('/account/change-password', methods=['GET', 'POST'])
    @login_required
    def change_password():
        """Change user password."""
        form = ChangePasswordForm()
        
        if form.validate_on_submit():
            if not current_user.check_password(form.current_password.data):
                flash('Current password is incorrect.', 'danger')
            else:
                current_user.set_password(form.new_password.data)
                db.session.commit()
                flash('Password changed successfully!', 'success')
                return redirect(url_for('account'))
        
        return render_template('account/change_password.html', form=form)
    
    @app.route('/account/orders')
    @login_required
    def order_history():
        """View order history."""
        page = request.args.get('page', 1, type=int)
        orders = Order.query.filter_by(
            user_id=current_user.id
        ).order_by(Order.created_at.desc()).paginate(
            page=page, 
            per_page=app.config['ORDERS_PER_PAGE']
        )
        
        return render_template('account/orders.html', orders=orders)
    
    @app.route('/account/orders/<int:order_id>')
    @login_required
    def order_detail(order_id):
        """View single order details."""
        order = Order.query.filter_by(
            id=order_id,
            user_id=current_user.id
        ).first_or_404()
        
        # Get status history
        status_history = OrderStatusHistory.query.filter_by(
            order_id=order_id
        ).order_by(OrderStatusHistory.created_at.desc()).all()
        
        return render_template('account/order_detail.html',
                             order=order,
                             status_history=status_history)
    
    @app.route('/account/wishlist')
    @login_required
    def wishlist():
        """View user's wishlist."""
        return render_template('account/wishlist.html',
                             parts=current_user.wishlisted_parts)
    
    @app.route('/wishlist/add/<int:part_id>', methods=['POST'])
    @login_required
    def add_to_wishlist(part_id):
        """Add part to wishlist."""
        part = SparePart.query.get_or_404(part_id)
        
        if part not in current_user.wishlisted_parts:
            current_user.wishlisted_parts.append(part)
            db.session.commit()
            flash('Added to wishlist!', 'success')
        else:
            flash('Already in wishlist.', 'info')
        
        return redirect(request.referrer or url_for('part_detail', part_id=part_id))
    
    @app.route('/wishlist/remove/<int:part_id>', methods=['POST'])
    @login_required
    def remove_from_wishlist(part_id):
        """Remove part from wishlist."""
        part = SparePart.query.get_or_404(part_id)
        
        if part in current_user.wishlisted_parts:
            current_user.wishlisted_parts.remove(part)
            db.session.commit()
            flash('Removed from wishlist.', 'success')
        
        return redirect(request.referrer or url_for('wishlist'))
    
    # ============================================================
    # CART AND CHECKOUT ROUTES
    # ============================================================
    
    @app.route('/cart')
    @login_required
    def cart():
        """View shopping cart."""
        cart = get_or_create_cart()
        return render_template('cart/cart.html', cart=cart)
    
    @app.route('/cart/add/<int:part_id>', methods=['POST'])
    @login_required
    def add_to_cart(part_id):
        """Add item to cart."""
        part = SparePart.query.get_or_404(part_id)
        
        if not part.is_available or part.stock_quantity < 1:
            flash('This item is currently out of stock.', 'warning')
            return redirect(request.referrer or url_for('part_detail', part_id=part_id))
        
        quantity = request.form.get('quantity', 1, type=int)
        if quantity < 1:
            quantity = 1
        if quantity > part.stock_quantity:
            quantity = part.stock_quantity
            flash(f'Only {part.stock_quantity} available. Added maximum quantity.', 'info')
        
        cart = get_or_create_cart()
        cart.add_item(part, quantity)
        db.session.commit()
        
        flash(f'{part.name} added to cart!', 'success')
        return redirect(request.referrer or url_for('cart'))
    
    @app.route('/cart/update/<int:item_id>', methods=['POST'])
    @login_required
    def update_cart_item(item_id):
        """Update cart item quantity."""
        item = CartItem.query.get_or_404(item_id)
        
        # Verify ownership
        if item.cart.user_id != current_user.id:
            abort(403)
        
        quantity = request.form.get('quantity', 1, type=int)
        if quantity < 1:
            db.session.delete(item)
        else:
            if quantity > item.part.stock_quantity:
                quantity = item.part.stock_quantity
            item.quantity = quantity
        
        db.session.commit()
        return redirect(url_for('cart'))
    
    @app.route('/cart/remove/<int:item_id>', methods=['POST'])
    @login_required
    def remove_from_cart(item_id):
        """Remove item from cart."""
        item = CartItem.query.get_or_404(item_id)
        
        if item.cart.user_id != current_user.id:
            abort(403)
        
        db.session.delete(item)
        db.session.commit()
        
        flash('Item removed from cart.', 'success')
        return redirect(url_for('cart'))
    
    @app.route('/checkout', methods=['GET', 'POST'])
    @login_required
    def checkout():
        """Checkout process."""
        cart = get_or_create_cart()
        
        if not cart or cart.item_count == 0:
            flash('Your cart is empty.', 'warning')
            return redirect(url_for('cart'))
        
        form = CheckoutForm()
        form.shipping_country.choices = get_country_choices()
        
        # Pre-fill with user's address
        if request.method == 'GET':
            form.shipping_name.data = current_user.full_name
            form.shipping_address.data = current_user.address
            form.shipping_city.data = current_user.city
            form.shipping_country.data = current_user.country
            form.shipping_postal_code.data = current_user.postal_code
            form.shipping_phone.data = current_user.phone
        
        if form.validate_on_submit():
            # Calculate totals
            subtotal = cart.total
            # Shipping costs in IDR for Indonesian market
            if form.shipping_method.data == 'express':
                shipping_cost = 75000.0
            elif form.shipping_method.data == 'overnight':
                shipping_cost = 150000.0
            else:
                shipping_cost = 25000.0
            
            # 11% VAT (PPN) in Indonesia
            tax = subtotal * 0.11
            total = subtotal + shipping_cost + tax
            
            # Create order
            order = Order(
                order_number=Order.generate_order_number(),
                user_id=current_user.id,
                subtotal=subtotal,
                shipping_cost=shipping_cost,
                tax=tax,
                total=total,
                payment_method=form.payment_method.data,
                shipping_name=form.shipping_name.data,
                shipping_address=form.shipping_address.data,
                shipping_city=form.shipping_city.data,
                shipping_country=form.shipping_country.data,
                shipping_postal_code=form.shipping_postal_code.data,
                shipping_phone=form.shipping_phone.data,
                shipping_method=form.shipping_method.data,
                customer_notes=form.customer_notes.data
            )
            
            db.session.add(order)
            db.session.flush()  # Get order ID
            
            # Create order items
            for cart_item in cart.items:
                order_item = OrderItem(
                    order_id=order.id,
                    part_id=cart_item.part_id,
                    seller_id=cart_item.part.seller_id,
                    part_name=cart_item.part.name,
                    part_number=cart_item.part.part_number,
                    quantity=cart_item.quantity,
                    unit_price=cart_item.part.price,
                    total_price=cart_item.total_price
                )
                db.session.add(order_item)
                
                # Update stock
                cart_item.part.stock_quantity -= cart_item.quantity
                cart_item.part.sold_count += cart_item.quantity
            
            # Add initial status
            status_history = OrderStatusHistory(
                order_id=order.id,
                status='pending',
                notes='Order placed'
            )
            db.session.add(status_history)
            
            # Clear cart
            cart.clear()
            
            # Save address if requested
            if form.save_address.data:
                current_user.address = form.shipping_address.data
                current_user.city = form.shipping_city.data
                current_user.country = form.shipping_country.data
                current_user.postal_code = form.shipping_postal_code.data
                current_user.phone = form.shipping_phone.data
            
            db.session.commit()
            
            flash('Order placed successfully!', 'success')
            return redirect(url_for('order_detail', order_id=order.id))
        
        return render_template('cart/checkout.html',
                             form=form,
                             cart=cart)
    
    # ============================================================
    # ORDER TRACKING
    # ============================================================
    
    @app.route('/track-order', methods=['GET', 'POST'])
    def track_order():
        """Track order by order number (public)."""
        form = OrderTrackingForm()
        order = None
        
        if form.validate_on_submit():
            order = Order.query.filter_by(
                order_number=form.order_number.data
            ).first()
            
            if order:
                # Verify email matches
                if order.customer.email.lower() != form.email.data.lower():
                    flash('Order not found. Please check your details.', 'danger')
                    order = None
            else:
                flash('Order not found. Please check your details.', 'danger')
        
        return render_template('track_order.html', form=form, order=order)
    
    # ============================================================
    # REVIEW ROUTES
    # ============================================================
    
    @app.route('/review/<int:part_id>', methods=['POST'])
    @login_required
    def submit_review(part_id):
        """Submit a review for a part."""
        part = SparePart.query.get_or_404(part_id)
        form = ReviewForm()
        
        if form.validate_on_submit():
            # Check if user has purchased this part
            has_purchased = OrderItem.query.join(Order).filter(
                Order.user_id == current_user.id,
                OrderItem.part_id == part_id,
                Order.status == 'delivered'
            ).first() is not None
            
            review = Review(
                user_id=current_user.id,
                part_id=part_id,
                seller_id=part.seller_id,
                rating=form.rating.data,
                title=form.title.data,
                content=form.content.data,
                pros=form.pros.data,
                cons=form.cons.data,
                is_verified_purchase=has_purchased
            )
            
            db.session.add(review)
            
            # Update seller rating
            part.seller.update_rating()
            
            db.session.commit()
            flash('Review submitted successfully!', 'success')
        else:
            flash('Please fill in all required fields.', 'danger')
        
        return redirect(url_for('part_detail', part_id=part_id))
    
    # ============================================================
    # SELLER ROUTES
    # ============================================================
    
    @app.route('/become-seller', methods=['GET', 'POST'])
    @login_required
    def become_seller():
        """Register as a seller."""
        if current_user.is_seller():
            return redirect(url_for('seller_dashboard'))
        
        form = SellerRegistrationForm()
        form.business_country.choices = get_country_choices()
        
        if form.validate_on_submit():
            seller = Seller(
                user_id=current_user.id,
                business_name=form.business_name.data,
                business_description=form.business_description.data,
                business_license=form.business_license.data,
                business_address=form.business_address.data,
                business_city=form.business_city.data,
                business_country=form.business_country.data,
                business_phone=form.business_phone.data,
                business_email=form.business_email.data,
                website=form.website.data,
                offers_fast_shipping=form.offers_fast_shipping.data,
                offers_cod=form.offers_cod.data,
                shipping_countries=form.shipping_countries.data
            )
            
            # Update user role
            current_user.role = 'seller'
            
            db.session.add(seller)
            db.session.commit()
            
            flash('Seller account created! You can now list parts for sale.', 'success')
            return redirect(url_for('seller_dashboard'))
        
        return render_template('seller/become_seller.html', form=form)
    
    @app.route('/seller/dashboard')
    @login_required
    @seller_required
    def seller_dashboard():
        """Seller dashboard."""
        seller = current_user.seller_profile
        
        # Get stats
        total_parts = SparePart.query.filter_by(seller_id=seller.id).count()
        active_parts = SparePart.query.filter_by(
            seller_id=seller.id, 
            is_available=True
        ).count()
        
        # Recent orders for this seller's products
        recent_orders = db.session.query(Order).join(OrderItem).filter(
            OrderItem.seller_id == seller.id
        ).order_by(Order.created_at.desc()).limit(10).all()
        
        return render_template('seller/dashboard.html',
                             seller=seller,
                             total_parts=total_parts,
                             active_parts=active_parts,
                             recent_orders=recent_orders)
    
    @app.route('/seller/parts')
    @login_required
    @seller_required
    def seller_parts():
        """List seller's parts."""
        seller = current_user.seller_profile
        
        page = request.args.get('page', 1, type=int)
        parts = SparePart.query.filter_by(
            seller_id=seller.id
        ).order_by(SparePart.created_at.desc()).paginate(
            page=page,
            per_page=app.config['PARTS_PER_PAGE']
        )
        
        return render_template('seller/parts.html', parts=parts)
    
    @app.route('/seller/parts/add', methods=['GET', 'POST'])
    @login_required
    @seller_required
    def add_part():
        """Add a new spare part."""
        form = SparePartForm()
        form.category_id.choices = [(0, 'Select Category')] + [
            (c.id, c.name) for c in PartCategory.query.filter_by(is_active=True).all()
        ]
        
        if form.validate_on_submit():
            part = SparePart(
                seller_id=current_user.seller_profile.id,
                name=form.name.data,
                part_number=form.part_number.data,
                description=form.description.data,
                category_id=form.category_id.data if form.category_id.data else None,
                price=form.price.data,
                original_price=form.original_price.data,
                stock_quantity=form.stock_quantity.data,
                condition=form.condition.data,
                condition_description=form.condition_description.data,
                weight=form.weight.data,
                dimensions=form.dimensions.data,
                material=form.material.data,
                manufacturer=form.manufacturer.data,
                shipping_from=form.shipping_from.data,
                estimated_delivery_days=form.estimated_delivery_days.data,
                is_available=form.is_available.data,
                is_featured=form.is_featured.data
            )
            
            # Handle image upload
            if form.main_image.data:
                filename = save_uploaded_file(form.main_image.data, 'parts')
                if filename:
                    part.main_image = filename
            
            db.session.add(part)
            db.session.commit()
            
            flash('Part added successfully!', 'success')
            return redirect(url_for('seller_parts'))
        
        return render_template('seller/edit_part.html', form=form, is_new=True)
    
    @app.route('/seller/parts/edit/<int:part_id>', methods=['GET', 'POST'])
    @login_required
    @seller_required
    def edit_part(part_id):
        """Edit a spare part."""
        part = SparePart.query.get_or_404(part_id)
        
        # Verify ownership
        if part.seller_id != current_user.seller_profile.id:
            abort(403)
        
        form = SparePartForm(obj=part)
        form.category_id.choices = [(0, 'Select Category')] + [
            (c.id, c.name) for c in PartCategory.query.filter_by(is_active=True).all()
        ]
        
        if form.validate_on_submit():
            part.name = form.name.data
            part.part_number = form.part_number.data
            part.description = form.description.data
            part.category_id = form.category_id.data if form.category_id.data else None
            part.price = form.price.data
            part.original_price = form.original_price.data
            part.stock_quantity = form.stock_quantity.data
            part.condition = form.condition.data
            part.condition_description = form.condition_description.data
            part.weight = form.weight.data
            part.dimensions = form.dimensions.data
            part.material = form.material.data
            part.manufacturer = form.manufacturer.data
            part.shipping_from = form.shipping_from.data
            part.estimated_delivery_days = form.estimated_delivery_days.data
            part.is_available = form.is_available.data
            part.is_featured = form.is_featured.data
            
            # Handle image upload
            if form.main_image.data:
                filename = save_uploaded_file(form.main_image.data, 'parts')
                if filename:
                    part.main_image = filename
            
            db.session.commit()
            flash('Part updated successfully!', 'success')
            return redirect(url_for('seller_parts'))
        
        return render_template('seller/edit_part.html', form=form, part=part, is_new=False)
    
    @app.route('/seller/parts/delete/<int:part_id>', methods=['POST'])
    @login_required
    @seller_required
    def delete_part(part_id):
        """Delete a spare part."""
        part = SparePart.query.get_or_404(part_id)
        
        if part.seller_id != current_user.seller_profile.id:
            abort(403)
        
        # Soft delete (mark as inactive)
        part.is_active = False
        part.is_available = False
        db.session.commit()
        
        flash('Part deleted successfully!', 'success')
        return redirect(url_for('seller_parts'))
    
    @app.route('/seller/orders')
    @login_required
    @seller_required
    def seller_orders():
        """View orders for seller's products."""
        seller = current_user.seller_profile
        
        page = request.args.get('page', 1, type=int)
        
        # Get orders containing this seller's items
        orders = db.session.query(Order).join(OrderItem).filter(
            OrderItem.seller_id == seller.id
        ).order_by(Order.created_at.desc()).paginate(
            page=page,
            per_page=app.config['ORDERS_PER_PAGE']
        )
        
        return render_template('seller/orders.html', orders=orders)
    
    # ============================================================
    # ADMIN ROUTES
    # ============================================================
    
    @app.route('/admin')
    @login_required
    @admin_required
    def admin_dashboard():
        """Admin dashboard with overview statistics."""
        stats = {
            'total_users': User.query.count(),
            'total_sellers': Seller.query.count(),
            'total_parts': SparePart.query.count(),
            'total_orders': Order.query.count(),
            'pending_orders': Order.query.filter_by(status='pending').count(),
            'unverified_sellers': Seller.query.filter_by(is_verified=False).count()
        }
        
        # Recent orders
        recent_orders = Order.query.order_by(
            Order.created_at.desc()
        ).limit(10).all()
        
        return render_template('admin/dashboard.html',
                             stats=stats,
                             recent_orders=recent_orders)
    
    @app.route('/admin/sellers')
    @login_required
    @admin_required
    def admin_sellers():
        """Manage sellers."""
        page = request.args.get('page', 1, type=int)
        sellers = Seller.query.order_by(Seller.created_at.desc()).paginate(
            page=page, per_page=20
        )
        return render_template('admin/sellers.html', sellers=sellers)
    
    @app.route('/admin/sellers/<int:seller_id>', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def admin_verify_seller(seller_id):
        """Verify a seller."""
        seller = Seller.query.get_or_404(seller_id)
        form = AdminSellerVerificationForm(obj=seller)
        
        if form.validate_on_submit():
            seller.is_verified = form.is_verified.data
            seller.verification_badge = form.verification_badge.data
            if form.is_verified.data:
                seller.verification_date = datetime.utcnow()
            db.session.commit()
            flash('Seller updated successfully!', 'success')
            return redirect(url_for('admin_sellers'))
        
        return render_template('admin/verify_seller.html', 
                             seller=seller, form=form)
    
    @app.route('/admin/orders')
    @login_required
    @admin_required
    def admin_orders():
        """Manage orders."""
        page = request.args.get('page', 1, type=int)
        status = request.args.get('status', '')
        
        query = Order.query
        if status:
            query = query.filter_by(status=status)
        
        orders = query.order_by(Order.created_at.desc()).paginate(
            page=page, per_page=20
        )
        return render_template('admin/orders.html', orders=orders)
    
    @app.route('/admin/orders/<int:order_id>', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def admin_order_detail(order_id):
        """View and update order."""
        order = Order.query.get_or_404(order_id)
        form = AdminOrderStatusForm(obj=order)
        
        if form.validate_on_submit():
            order.add_status_update(form.status.data, form.admin_notes.data)
            order.tracking_number = form.tracking_number.data
            order.admin_notes = form.admin_notes.data
            db.session.commit()
            flash('Order updated successfully!', 'success')
            return redirect(url_for('admin_orders'))
        
        status_history = OrderStatusHistory.query.filter_by(
            order_id=order_id
        ).order_by(OrderStatusHistory.created_at.desc()).all()
        
        return render_template('admin/order_detail.html',
                             order=order,
                             form=form,
                             status_history=status_history)
    
    @app.route('/admin/categories')
    @login_required
    @admin_required
    def admin_categories():
        """Manage part categories."""
        categories = PartCategory.query.order_by(PartCategory.display_order).all()
        return render_template('admin/categories.html', categories=categories)
    
    @app.route('/admin/categories/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def admin_add_category():
        """Add a new category."""
        form = PartCategoryForm()
        form.parent_id.choices = [(0, 'No Parent')] + [
            (c.id, c.name) for c in PartCategory.query.all()
        ]
        
        if form.validate_on_submit():
            category = PartCategory(
                name=form.name.data,
                slug=form.slug.data,
                description=form.description.data,
                parent_id=form.parent_id.data if form.parent_id.data else None,
                is_active=form.is_active.data,
                display_order=form.display_order.data
            )
            
            if form.image.data:
                filename = save_uploaded_file(form.image.data, 'categories')
                if filename:
                    category.image = filename
            
            db.session.add(category)
            db.session.commit()
            flash('Category added successfully!', 'success')
            return redirect(url_for('admin_categories'))
        
        return render_template('admin/edit_category.html', form=form, is_new=True)
    
    @app.route('/admin/brands')
    @login_required
    @admin_required
    def admin_brands():
        """Manage car brands."""
        brands = CarBrand.query.order_by(CarBrand.name).all()
        return render_template('admin/brands.html', brands=brands)
    
    @app.route('/admin/brands/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def admin_add_brand():
        """Add a new car brand."""
        form = CarBrandForm()
        
        if form.validate_on_submit():
            brand = CarBrand(
                name=form.name.data,
                country_of_origin=form.country_of_origin.data,
                is_active=form.is_active.data
            )
            
            if form.logo.data:
                filename = save_uploaded_file(form.logo.data, 'brands')
                if filename:
                    brand.logo = filename
            
            db.session.add(brand)
            db.session.commit()
            flash('Brand added successfully!', 'success')
            return redirect(url_for('admin_brands'))
        
        return render_template('admin/edit_brand.html', form=form, is_new=True)
    
    @app.route('/admin/models')
    @login_required
    @admin_required
    def admin_models():
        """Manage car models."""
        models = CarModel.query.order_by(CarModel.brand_id, CarModel.name).all()
        return render_template('admin/models.html', models=models)
    
    @app.route('/admin/models/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def admin_add_model():
        """Add a new car model."""
        form = CarModelForm()
        form.brand_id.choices = [
            (b.id, b.name) for b in CarBrand.query.filter_by(is_active=True).all()
        ]
        
        if form.validate_on_submit():
            model = CarModel(
                brand_id=form.brand_id.data,
                name=form.name.data,
                code=form.code.data,
                year_start=form.year_start.data,
                year_end=form.year_end.data,
                engine_types=form.engine_types.data,
                is_active=form.is_active.data
            )
            
            db.session.add(model)
            db.session.commit()
            flash('Model added successfully!', 'success')
            return redirect(url_for('admin_models'))
        
        return render_template('admin/edit_model.html', form=form, is_new=True)
    
    # ============================================================
    # API ROUTES (for AJAX requests)
    # ============================================================
    
    @app.route('/api/models/<int:brand_id>')
    def api_get_models(brand_id):
        """Get car models for a brand (for dynamic dropdowns)."""
        models = CarModel.query.filter_by(
            brand_id=brand_id,
            is_active=True
        ).order_by(CarModel.name).all()
        
        return jsonify([
            {
                'id': m.id,
                'name': m.name,
                'code': m.code,
                'year_range': m.year_range
            }
            for m in models
        ])
    
    @app.route('/api/cart/count')
    def api_cart_count():
        """Get cart item count."""
        if current_user.is_authenticated:
            cart = Cart.query.filter_by(user_id=current_user.id).first()
            if cart:
                return jsonify({'count': cart.item_count})
        return jsonify({'count': 0})
    
    # ============================================================
    # STATIC PAGES
    # ============================================================
    
    @app.route('/about')
    def about():
        """About us page."""
        return render_template('pages/about.html')
    
    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        """Contact page."""
        form = ContactForm()
        
        if form.validate_on_submit():
            # In a real application, you would send an email here
            flash('Message sent! We will get back to you soon.', 'success')
            return redirect(url_for('contact'))
        
        return render_template('pages/contact.html', form=form)
    
    @app.route('/terms')
    def terms():
        """Terms of service page."""
        return render_template('pages/terms.html')
    
    @app.route('/privacy')
    def privacy():
        """Privacy policy page."""
        return render_template('pages/privacy.html')
    
    # ============================================================
    # ERROR HANDLERS
    # ============================================================
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 errors."""
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 errors."""
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        db.session.rollback()  # Rollback any failed transactions
        return render_template('errors/500.html'), 500
    
    return app


# ============================================================
# CREATE AND RUN APPLICATION
# ============================================================

# Create the application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))


# This block only runs when the script is executed directly
# Not when it's imported as a module
if __name__ == '__main__':
    # Tables and seed data are created in create_app() on startup
    # Run the development server
    # In production, use a proper WSGI server like Gunicorn
    app.run(debug=True, host='0.0.0.0', port=5001)
