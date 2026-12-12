// Main JavaScript for Drone Content Management System

// Initialize Alpine.js components
document.addEventListener('alpine:init', () => {
    // Global search component
    Alpine.data('globalSearch', () => ({
        query: '',
        results: [],
        loading: false,

        async search() {
            if (this.query.length < 2) {
                this.results = [];
                return;
            }

            this.loading = true;
            setTimeout(() => {
                this.loading = false;
            }, 500);
        }
    }));

    // Lightbox component
    Alpine.data('lightbox', () => ({
        open: false,
        currentImage: null,
        images: [],
        currentIndex: 0,

        init() {
            // Close on escape key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape') this.close();
                if (e.key === 'ArrowLeft') this.prev();
                if (e.key === 'ArrowRight') this.next();
            });
        },

        show(imageSrc, images = [], index = 0) {
            this.currentImage = imageSrc;
            this.images = images;
            this.currentIndex = index;
            this.open = true;
            document.body.style.overflow = 'hidden';
        },

        close() {
            this.open = false;
            this.currentImage = null;
            document.body.style.overflow = '';
        },

        prev() {
            if (this.images.length > 0) {
                this.currentIndex = (this.currentIndex - 1 + this.images.length) % this.images.length;
                this.currentImage = this.images[this.currentIndex];
            }
        },

        next() {
            if (this.images.length > 0) {
                this.currentIndex = (this.currentIndex + 1) % this.images.length;
                this.currentImage = this.images[this.currentIndex];
            }
        }
    }));

    // Cart store for e-commerce
    Alpine.store('cart', {
        items: JSON.parse(localStorage.getItem('drone_cms_cart') || '[]'),

        get count() {
            return this.items.reduce((sum, item) => sum + item.quantity, 0);
        },

        get total() {
            return this.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
        },

        addItem(item) {
            const existing = this.items.find(i =>
                i.photoId === item.photoId &&
                i.size === item.size &&
                i.material === item.material &&
                i.frame === item.frame
            );

            if (existing) {
                existing.quantity += item.quantity || 1;
            } else {
                this.items.push({
                    ...item,
                    quantity: item.quantity || 1
                });
            }

            this.save();
        },

        removeItem(index) {
            this.items.splice(index, 1);
            this.save();
        },

        updateQuantity(index, quantity) {
            if (quantity <= 0) {
                this.removeItem(index);
            } else {
                this.items[index].quantity = quantity;
                this.save();
            }
        },

        clear() {
            this.items = [];
            this.save();
        },

        save() {
            localStorage.setItem('drone_cms_cart', JSON.stringify(this.items));
        }
    });
});

// HTMX Event Handlers
document.body.addEventListener('htmx:configRequest', (event) => {
    // Add CSRF token to all HTMX requests
    event.detail.headers['X-CSRFToken'] = getCookie('csrftoken');
});

document.body.addEventListener('htmx:afterSwap', (event) => {
    console.log('HTMX content swapped');
});

document.body.addEventListener('htmx:sendError', (event) => {
    console.error('HTMX request failed:', event.detail);
    showNotification('Request failed. Please try again.', 'error');
});

// Utility Functions
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    const bgColor = type === 'error' ? 'bg-red-100 text-red-800' :
                    type === 'success' ? 'bg-green-100 text-green-800' :
                    'bg-blue-100 text-blue-800';

    notification.className = `fixed top-4 right-4 p-4 rounded-md ${bgColor} fade-in z-50`;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.classList.add('fade-out');
        setTimeout(() => notification.remove(), 500);
    }, 3000);
}

// Auto-hide messages after 5 seconds
document.addEventListener('DOMContentLoaded', () => {
    const messages = document.querySelectorAll('[x-data="{ show: true }"]');
    messages.forEach(message => {
        setTimeout(() => {
            if (message.__x && message.__x.$data) {
                message.__x.$data.show = false;
            }
        }, 5000);
    });
});

// Format currency
function formatCurrency(amount, currency = 'EUR') {
    return new Intl.NumberFormat('en-IE', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

// Format date
function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-IE', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}
