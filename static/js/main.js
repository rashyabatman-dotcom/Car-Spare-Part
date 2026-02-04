/**
 * ============================================================
 * MAIN JAVASCRIPT FILE - CAR SPARE PARTS E-COMMERCE
 * ============================================================
 * 
 * This file contains all the client-side JavaScript functionality
 * for the application. It handles:
 * - Mobile navigation toggle
 * - Dropdown menus
 * - Form validation feedback
 * - Flash message dismissal
 * - Quantity input controls
 * - Dynamic dropdowns (e.g., car models based on brand)
 * 
 * For beginners:
 * - JavaScript adds interactivity to web pages
 * - DOM (Document Object Model) represents the page structure
 * - Event listeners respond to user actions (clicks, inputs, etc.)
 * - Fetch API makes requests to the server without page reload
 * ============================================================
 */

// Wait for the DOM to be fully loaded before running scripts
// This ensures all HTML elements are available
document.addEventListener('DOMContentLoaded', function() {
    
    // ============================================================
    // MOBILE NAVIGATION TOGGLE
    // ============================================================
    // Shows/hides the mobile menu when hamburger icon is clicked
    
    const navbarToggle = document.getElementById('navbarToggle');
    const navbarMenu = document.getElementById('navbarMenu');
    
    if (navbarToggle && navbarMenu) {
        navbarToggle.addEventListener('click', function() {
            // Toggle the 'active' class to show/hide menu
            navbarMenu.classList.toggle('active');
            
            // Change icon between hamburger and X
            const icon = this.querySelector('i');
            if (navbarMenu.classList.contains('active')) {
                icon.classList.remove('fa-bars');
                icon.classList.add('fa-times');
            } else {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
    }
    
    
    // ============================================================
    // DROPDOWN MENUS (Mobile)
    // ============================================================
    // Handle dropdown menus on mobile devices
    
    const dropdowns = document.querySelectorAll('.dropdown');
    
    dropdowns.forEach(function(dropdown) {
        const toggle = dropdown.querySelector('.dropdown-toggle');
        
        if (toggle) {
            toggle.addEventListener('click', function(e) {
                // Only prevent default and toggle on mobile
                if (window.innerWidth <= 768) {
                    e.preventDefault();
                    dropdown.classList.toggle('active');
                }
            });
        }
    });
    
    // Close dropdowns when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.dropdown')) {
            dropdowns.forEach(function(dropdown) {
                dropdown.classList.remove('active');
            });
        }
    });
    
    
    // ============================================================
    // FLASH MESSAGE DISMISSAL
    // ============================================================
    // Allows users to close flash messages
    
    const alertCloseButtons = document.querySelectorAll('.alert-close');
    
    alertCloseButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            // Get the parent alert element
            const alert = this.closest('.alert');
            
            // Add fade out animation
            alert.style.opacity = '0';
            alert.style.transform = 'translateX(20px)';
            
            // Remove the element after animation
            setTimeout(function() {
                alert.remove();
            }, 300);
        });
    });
    
    // Auto-dismiss flash messages after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const closeBtn = alert.querySelector('.alert-close');
            if (closeBtn) {
                closeBtn.click();
            }
        }, 5000);
    });
    
    
    // ============================================================
    // QUANTITY INPUT CONTROLS
    // ============================================================
    // Plus/minus buttons for quantity inputs
    
    const quantityInputs = document.querySelectorAll('.quantity-input');
    
    quantityInputs.forEach(function(container) {
        const input = container.querySelector('input');
        const minusBtn = container.querySelector('.qty-minus');
        const plusBtn = container.querySelector('.qty-plus');
        
        if (minusBtn) {
            minusBtn.addEventListener('click', function() {
                const currentValue = parseInt(input.value) || 1;
                const min = parseInt(input.min) || 1;
                
                if (currentValue > min) {
                    input.value = currentValue - 1;
                    // Trigger change event for any listeners
                    input.dispatchEvent(new Event('change'));
                }
            });
        }
        
        if (plusBtn) {
            plusBtn.addEventListener('click', function() {
                const currentValue = parseInt(input.value) || 1;
                const max = parseInt(input.max) || 999;
                
                if (currentValue < max) {
                    input.value = currentValue + 1;
                    input.dispatchEvent(new Event('change'));
                }
            });
        }
        
        // Ensure input stays within bounds
        if (input) {
            input.addEventListener('change', function() {
                const min = parseInt(this.min) || 1;
                const max = parseInt(this.max) || 999;
                let value = parseInt(this.value) || min;
                
                if (value < min) value = min;
                if (value > max) value = max;
                
                this.value = value;
            });
        }
    });
    
    
    // ============================================================
    // DYNAMIC CAR MODEL DROPDOWN
    // ============================================================
    // Updates car model dropdown based on selected brand
    
    const carBrandSelect = document.getElementById('car_brand');
    const carModelSelect = document.getElementById('car_model');
    
    if (carBrandSelect && carModelSelect) {
        carBrandSelect.addEventListener('change', function() {
            const brandId = this.value;
            
            // Clear current options
            carModelSelect.innerHTML = '<option value="0">Loading...</option>';
            
            if (brandId && brandId !== '0') {
                // Fetch models for the selected brand
                fetch('/api/models/' + brandId)
                    .then(function(response) {
                        return response.json();
                    })
                    .then(function(models) {
                        carModelSelect.innerHTML = '<option value="0">All Models</option>';
                        
                        models.forEach(function(model) {
                            const option = document.createElement('option');
                            option.value = model.id;
                            option.textContent = model.name + ' (' + model.year_range + ')';
                            carModelSelect.appendChild(option);
                        });
                    })
                    .catch(function(error) {
                        console.error('Error fetching models:', error);
                        carModelSelect.innerHTML = '<option value="0">All Models</option>';
                    });
            } else {
                carModelSelect.innerHTML = '<option value="0">All Models</option>';
            }
        });
    }
    
    
    // ============================================================
    // FORM VALIDATION FEEDBACK
    // ============================================================
    // Adds visual feedback for form validation
    
    const forms = document.querySelectorAll('form');
    
    forms.forEach(function(form) {
        const inputs = form.querySelectorAll('.form-control');
        
        inputs.forEach(function(input) {
            // Add validation state on blur (when leaving field)
            input.addEventListener('blur', function() {
                if (this.required && !this.value.trim()) {
                    this.classList.add('is-invalid');
                    this.classList.remove('is-valid');
                } else if (this.value.trim()) {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                }
            });
            
            // Remove invalid state when user starts typing
            input.addEventListener('input', function() {
                if (this.classList.contains('is-invalid') && this.value.trim()) {
                    this.classList.remove('is-invalid');
                }
            });
        });
    });
    
    
    // ============================================================
    // IMAGE GALLERY (Part Detail Page)
    // ============================================================
    // Allows clicking thumbnails to change main image
    
    const mainImage = document.querySelector('.part-main-image img');
    const thumbnails = document.querySelectorAll('.part-thumbnails img');
    
    if (mainImage && thumbnails.length > 0) {
        thumbnails.forEach(function(thumbnail) {
            thumbnail.addEventListener('click', function() {
                // Update main image source
                mainImage.src = this.src;
                
                // Update active state
                thumbnails.forEach(function(t) {
                    t.classList.remove('active');
                });
                this.classList.add('active');
            });
        });
    }
    
    
    // ============================================================
    // SEARCH FILTERS TOGGLE (Mobile)
    // ============================================================
    // Toggle filters sidebar on mobile
    
    const filtersToggle = document.querySelector('.filters-toggle');
    const searchFilters = document.querySelector('.search-filters');
    
    if (filtersToggle && searchFilters) {
        filtersToggle.addEventListener('click', function() {
            searchFilters.classList.toggle('active');
            this.classList.toggle('active');
        });
    }
    
    
    // ============================================================
    // PRICE RANGE INPUTS
    // ============================================================
    // Sync min/max price inputs
    
    const minPriceInput = document.querySelector('input[name="min_price"]');
    const maxPriceInput = document.querySelector('input[name="max_price"]');
    
    if (minPriceInput && maxPriceInput) {
        minPriceInput.addEventListener('change', function() {
            if (maxPriceInput.value && parseFloat(this.value) > parseFloat(maxPriceInput.value)) {
                this.value = maxPriceInput.value;
            }
        });
        
        maxPriceInput.addEventListener('change', function() {
            if (minPriceInput.value && parseFloat(this.value) < parseFloat(minPriceInput.value)) {
                this.value = minPriceInput.value;
            }
        });
    }
    
    
    // ============================================================
    // ADD TO CART ANIMATION
    // ============================================================
    // Visual feedback when adding items to cart
    
    const addToCartForms = document.querySelectorAll('.add-to-cart-form');
    
    addToCartForms.forEach(function(form) {
        form.addEventListener('submit', function() {
            const button = this.querySelector('button[type="submit"]');
            if (button) {
                const originalText = button.innerHTML;
                button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
                button.disabled = true;
                
                // Re-enable after a short delay (form will redirect anyway)
                setTimeout(function() {
                    button.innerHTML = originalText;
                    button.disabled = false;
                }, 2000);
            }
        });
    });
    
    
    // ============================================================
    // WISHLIST TOGGLE
    // ============================================================
    // Toggle wishlist status with animation
    
    const wishlistButtons = document.querySelectorAll('.wishlist-toggle');
    
    wishlistButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            const icon = this.querySelector('i');
            
            // Toggle heart icon
            if (icon.classList.contains('far')) {
                icon.classList.remove('far');
                icon.classList.add('fas');
                icon.style.color = '#ef4444';
            } else {
                icon.classList.remove('fas');
                icon.classList.add('far');
                icon.style.color = '';
            }
        });
    });
    
    
    // ============================================================
    // SMOOTH SCROLL FOR ANCHOR LINKS
    // ============================================================
    
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            // Skip if it's just "#"
            if (href === '#') return;
            
            const target = document.querySelector(href);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    
    // ============================================================
    // CONFIRM DIALOGS
    // ============================================================
    // Add confirmation for destructive actions
    
    const confirmForms = document.querySelectorAll('[data-confirm]');
    
    confirmForms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            const message = this.dataset.confirm || 'Are you sure?';
            
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
    
    
    // ============================================================
    // UPDATE CART BADGE
    // ============================================================
    // Update cart count in navbar
    
    function updateCartBadge() {
        const badge = document.getElementById('cartCount');
        if (!badge) return;
        
        fetch('/api/cart/count')
            .then(function(response) {
                return response.json();
            })
            .then(function(data) {
                badge.textContent = data.count;
                
                // Add animation
                badge.style.transform = 'scale(1.3)';
                setTimeout(function() {
                    badge.style.transform = 'scale(1)';
                }, 200);
            })
            .catch(function(error) {
                console.error('Error updating cart badge:', error);
            });
    }
    
    // Expose function globally for use after AJAX operations
    window.updateCartBadge = updateCartBadge;
    
    
    // ============================================================
    // STAR RATING INPUT
    // ============================================================
    // Interactive star rating for reviews
    
    const ratingSelects = document.querySelectorAll('.rating-select');
    
    ratingSelects.forEach(function(select) {
        // Hide the actual select
        select.style.display = 'none';
        
        // Create star rating UI
        const starContainer = document.createElement('div');
        starContainer.className = 'star-rating';
        
        for (let i = 5; i >= 1; i--) {
            const star = document.createElement('span');
            star.className = 'star';
            star.innerHTML = '<i class="far fa-star"></i>';
            star.dataset.value = i;
            
            star.addEventListener('click', function() {
                select.value = this.dataset.value;
                updateStars(starContainer, this.dataset.value);
            });
            
            star.addEventListener('mouseover', function() {
                updateStars(starContainer, this.dataset.value, true);
            });
            
            starContainer.appendChild(star);
        }
        
        starContainer.addEventListener('mouseout', function() {
            updateStars(starContainer, select.value);
        });
        
        select.parentNode.insertBefore(starContainer, select.nextSibling);
        
        // Set initial state
        updateStars(starContainer, select.value);
    });
    
    function updateStars(container, value, hover) {
        const stars = container.querySelectorAll('.star');
        stars.forEach(function(star) {
            const starValue = parseInt(star.dataset.value);
            const icon = star.querySelector('i');
            
            if (starValue <= value) {
                icon.classList.remove('far');
                icon.classList.add('fas');
                icon.style.color = hover ? '#fbbf24' : '#f59e0b';
            } else {
                icon.classList.remove('fas');
                icon.classList.add('far');
                icon.style.color = '#d1d5db';
            }
        });
    }
    
    
    // ============================================================
    // LAZY LOADING IMAGES
    // ============================================================
    // Load images as they come into viewport
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver(function(entries, observer) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                    observer.unobserve(img);
                }
            });
        }, {
            rootMargin: '50px'
        });
        
        document.querySelectorAll('img[data-src]').forEach(function(img) {
            imageObserver.observe(img);
        });
    }
    
    
    // ============================================================
    // PRINT ORDER
    // ============================================================
    // Print order details
    
    const printOrderBtn = document.querySelector('.print-order');
    
    if (printOrderBtn) {
        printOrderBtn.addEventListener('click', function(e) {
            e.preventDefault();
            window.print();
        });
    }
    
    
    console.log('🚗 Car Spare Parts E-commerce loaded successfully!');
});


/**
 * Utility function to format currency for Indonesian Rupiah.
 * @param {number} amount - The amount to format
 * @param {string} currency - Currency code (default: IDR)
 * @returns {string} Formatted currency string, e.g. \"Rp 1.250.000\"
 */
function formatCurrency(amount, currency = 'IDR') {
    if (currency === 'IDR') {
        return 'Rp ' + new Intl.NumberFormat('id-ID', {
            maximumFractionDigits: 0
        }).format(amount);
    }
    
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount);
}


/**
 * Utility function to format date
 * @param {string|Date} date - Date to format
 * @returns {string} Formatted date string
 */
function formatDate(date) {
    return new Intl.DateTimeFormat('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}
