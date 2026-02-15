// ==========================================
// RFCELL - PROFESSIONAL E-COMMERCE JAVASCRIPT
// ==========================================

(function() {
    'use strict';

    // === DOM READY ===
    const ready = (fn) => {
        if (document.readyState !== 'loading') {
            fn();
        } else {
            document.addEventListener('DOMContentLoaded', fn);
        }
    };

    // === NAVIGATION ===
    const initNavigation = () => {
        const navbar = document.querySelector('.navbar');
        const navLinks = document.querySelectorAll('.nav-link');
        
        // Sticky navbar on scroll
        let lastScroll = 0;
        window.addEventListener('scroll', () => {
            const currentScroll = window.pageYOffset;
            
            if (currentScroll > 100) {
                navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.1)';
            } else {
                navbar.style.boxShadow = 'none';
            }
            
            lastScroll = currentScroll;
        });
        
        // Active link on scroll
        const sections = document.querySelectorAll('section[id]');
        window.addEventListener('scroll', () => {
            const scrollY = window.pageYOffset;
            
            sections.forEach(section => {
                const sectionHeight = section.offsetHeight;
                const sectionTop = section.offsetTop - 100;
                const sectionId = section.getAttribute('id');
                
                if (scrollY > sectionTop && scrollY <= sectionTop + sectionHeight) {
                    navLinks.forEach(link => {
                        link.classList.remove('active');
                        if (link.getAttribute('href') === `#${sectionId}`) {
                            link.classList.add('active');
                        }
                    });
                }
            });
        });
        
        // Smooth scroll for anchor links
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const targetId = link.getAttribute('href');
                const targetSection = document.querySelector(targetId);
                
                if (targetSection) {
                    targetSection.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    };

    // === MOBILE MENU ===
    const initMobileMenu = () => {
        const toggle = document.querySelector('.mobile-menu-toggle');
        const navMenu = document.querySelector('.nav-menu');
        
        if (!toggle || !navMenu) return;
        
        toggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
            toggle.classList.toggle('active');
            
            // Animate hamburger icon
            const spans = toggle.querySelectorAll('span');
            if (toggle.classList.contains('active')) {
                spans[0].style.transform = 'rotate(45deg) translateY(10px)';
                spans[1].style.opacity = '0';
                spans[2].style.transform = 'rotate(-45deg) translateY(-10px)';
            } else {
                spans[0].style.transform = '';
                spans[1].style.opacity = '';
                spans[2].style.transform = '';
            }
        });
    };

    // === BACK TO TOP BUTTON ===
    const initBackToTop = () => {
        const btn = document.getElementById('backToTop');
        if (!btn) return;
        
        window.addEventListener('scroll', () => {
            if (window.pageYOffset > 500) {
                btn.classList.add('show');
            } else {
                btn.classList.remove('show');
            }
        });
        
        btn.addEventListener('click', () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    };

    // === SHOPPING CART ===
    const initCart = () => {
        let cartCount = 0;
        const cartBadge = document.querySelector('.cart-badge');
        const addToCartBtns = document.querySelectorAll('.btn-add-cart');
        
        addToCartBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                
                // Increment cart
                cartCount++;
                if (cartBadge) {
                    cartBadge.textContent = cartCount;
                    cartBadge.style.animation = 'none';
                    setTimeout(() => {
                        cartBadge.style.animation = 'pop 0.3s ease';
                    }, 10);
                }
                
                // Button feedback
                const originalHTML = btn.innerHTML;
                btn.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"></polyline></svg>';
                btn.style.background = '#10B981';
                
                setTimeout(() => {
                    btn.innerHTML = originalHTML;
                    btn.style.background = '';
                }, 1500);
                
                // Show toast notification
                showToast('Produto adicionado ao carrinho!', 'success');
            });
        });
    };

    // === TOAST NOTIFICATIONS ===
    const showToast = (message, type = 'info') => {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        
        // Toast styles
        Object.assign(toast.style, {
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            padding: '16px 24px',
            background: type === 'success' ? '#10B981' : '#FF6B35',
            color: 'white',
            borderRadius: '12px',
            fontWeight: '600',
            fontSize: '15px',
            boxShadow: '0 8px 24px rgba(0, 0, 0, 0.2)',
            zIndex: '10000',
            animation: 'slideInRight 0.3s ease, slideOutRight 0.3s ease 2.7s',
            maxWidth: '320px'
        });
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, 3000);
    };

    // === NEWSLETTER FORM ===
    const initNewsletter = () => {
        const form = document.querySelector('.newsletter-form');
        if (!form) return;
        
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const input = form.querySelector('.newsletter-input');
            const btn = form.querySelector('.newsletter-btn');
            const email = input.value;
            
            if (!email || !isValidEmail(email)) {
                showToast('Por favor, insira um e-mail válido', 'error');
                return;
            }
            
            // Simulate subscription
            const originalHTML = btn.innerHTML;
            btn.innerHTML = '<span>Processando...</span>';
            btn.disabled = true;
            
            setTimeout(() => {
                showToast('Inscrição realizada com sucesso!', 'success');
                input.value = '';
                btn.innerHTML = originalHTML;
                btn.disabled = false;
            }, 1500);
        });
    };

    // === EMAIL VALIDATION ===
    const isValidEmail = (email) => {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    };

    // === SCROLL ANIMATIONS ===
    const initScrollAnimations = () => {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -100px 0px'
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);
        
        // Observe elements
        const animateElements = document.querySelectorAll(
            '.feature-card, .category-card, .product-card, .testimonial-card'
        );
        
        animateElements.forEach((el, index) => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(30px)';
            el.style.transition = 'all 0.6s ease';
            el.style.transitionDelay = `${index * 0.1}s`;
            observer.observe(el);
        });
    };

    // === PRODUCT CARD HOVER EFFECTS ===
    const initProductCards = () => {
        const productCards = document.querySelectorAll('.product-card');
        
        productCards.forEach(card => {
            const image = card.querySelector('.product-image');
            
            card.addEventListener('mouseenter', () => {
                if (image) {
                    image.style.transform = 'scale(1.05)';
                    image.style.transition = 'transform 0.5s ease';
                }
            });
            
            card.addEventListener('mouseleave', () => {
                if (image) {
                    image.style.transform = 'scale(1)';
                }
            });
        });
    };

    // === PARALLAX EFFECT FOR HERO ===
    const initParallax = () => {
        const spheres = document.querySelectorAll('.gradient-sphere');
        
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            
            spheres.forEach((sphere, index) => {
                const speed = (index + 1) * 0.3;
                sphere.style.transform = `translateY(${scrolled * speed}px)`;
            });
        });
    };

    // === COUNTER ANIMATION ===
    const initCounters = () => {
        const counters = document.querySelectorAll('.stat-number');
        
        const animateCounter = (counter) => {
            const target = parseInt(counter.textContent.replace(/\D/g, ''));
            const duration = 2000;
            const increment = target / (duration / 16);
            let current = 0;
            
            const updateCounter = () => {
                current += increment;
                if (current < target) {
                    counter.textContent = Math.floor(current) + (counter.textContent.includes('+') ? '+' : '');
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.textContent = target + (counter.textContent.includes('+') ? '+' : '') + 
                                        (counter.textContent.includes('★') ? '★' : '');
                }
            };
            
            updateCounter();
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !entry.target.dataset.animated) {
                    animateCounter(entry.target);
                    entry.target.dataset.animated = 'true';
                }
            });
        }, { threshold: 0.5 });
        
        counters.forEach(counter => observer.observe(counter));
    };

    // === LAZY LOADING IMAGES & SMOOTH FADE-IN ===
    const initLazyLoading = () => {
        // Handle images with data-src (IntersectionObserver fallback)
        const lazyImages = document.querySelectorAll('img[data-src]');
        
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                        imageObserver.unobserve(img);
                    }
                });
            }, { rootMargin: '50px 0px' });
            
            lazyImages.forEach(img => imageObserver.observe(img));
        } else {
            // Fallback for older browsers
            lazyImages.forEach(img => {
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
            });
        }
        
        // Add loaded class when images finish loading (for fade-in effect)
        const allImages = document.querySelectorAll('.product-image img, .detail-image img');
        allImages.forEach(img => {
            if (img.complete) {
                img.classList.add('loaded');
            } else {
                img.addEventListener('load', () => {
                    img.classList.add('loaded');
                });
                img.addEventListener('error', () => {
                    // On error, show placeholder
                    img.style.display = 'none';
                });
            }
        });
    };

    // === KEYBOARD SHORTCUTS ===
    const initKeyboardShortcuts = () => {
        document.addEventListener('keydown', (e) => {
            // Escape key - close modals/menus
            if (e.key === 'Escape') {
                const mobileMenu = document.querySelector('.nav-menu.active');
                if (mobileMenu) {
                    mobileMenu.classList.remove('active');
                    document.querySelector('.mobile-menu-toggle').classList.remove('active');
                }
            }
            
            // Ctrl/Cmd + K - Focus search
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                const searchBtn = document.querySelector('.search-btn');
                if (searchBtn) {
                    searchBtn.click();
                }
            }
        });
    };

    // === PERFORMANCE OPTIMIZATION ===
    const initPerformance = () => {
        // Debounce scroll events
        let scrollTimeout;
        const originalScrollHandler = window.onscroll;
        
        window.onscroll = () => {
            if (scrollTimeout) {
                clearTimeout(scrollTimeout);
            }
            
            scrollTimeout = setTimeout(() => {
                if (originalScrollHandler) {
                    originalScrollHandler();
                }
            }, 10);
        };
    };

    // === SMOOTH SCROLL POLYFILL ===
    const initSmoothScrollPolyfill = () => {
        const links = document.querySelectorAll('a[href^="#"]');
        
        links.forEach(link => {
            link.addEventListener('click', (e) => {
                const href = link.getAttribute('href');
                
                // Skip if it's just "#" or empty
                if (!href || href === '#') {
                    return;
                }
                
                // Only handle pure anchors (no full URLs)
                if (link.href !== window.location.origin + window.location.pathname + href) {
                    return;
                }
                
                const target = document.querySelector(href);
                
                if (target) {
                    e.preventDefault();
                    const offsetTop = target.offsetTop - 80; // Account for navbar height
                    window.scrollTo({
                        top: offsetTop,
                        behavior: 'smooth'
                    });
                }
            });
        });
        
        // Handle anchor links from other pages
        if (window.location.hash) {
            const target = document.querySelector(window.location.hash);
            if (target) {
                setTimeout(() => {
                    const offsetTop = target.offsetTop - 80;
                    window.scrollTo({
                        top: offsetTop,
                        behavior: 'smooth'
                    });
                }, 100);
            }
        }
    };

    // === ADD CSS ANIMATIONS ===
    const initDynamicStyles = () => {
        const style = document.createElement('style');
        style.textContent = `
            @keyframes slideInRight {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            
            @keyframes slideOutRight {
                from {
                    transform: translateX(0);
                    opacity: 1;
                }
                to {
                    transform: translateX(100%);
                    opacity: 0;
                }
            }
            
            @keyframes pop {
                0% { transform: scale(1); }
                50% { transform: scale(1.3); }
                100% { transform: scale(1); }
            }
            
            .nav-menu.active {
                display: flex !important;
                flex-direction: column;
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                padding: 20px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
                animation: slideDown 0.3s ease;
            }
            
            @media (max-width: 768px) {
                .nav-menu {
                    display: none;
                }
            }
        `;
        document.head.appendChild(style);
    };

    // === INITIALIZE ALL ===
    ready(() => {
        console.log('🚀 RFCell - Initializing...');
        
        initNavigation();
        initMobileMenu();
        initBackToTop();
        initCart();
        initNewsletter();
        initScrollAnimations();
        initProductCards();
        initParallax();
        initCounters();
        initLazyLoading();
        initKeyboardShortcuts();
        initPerformance();
        initSmoothScrollPolyfill();
        initDynamicStyles();
        
        console.log('✅ RFCell - Ready!');
        
        // Show welcome message
        setTimeout(() => {
            showToast('Bem-vindo à RFCell! 🎉', 'success');
        }, 1000);
    });

    // === GLOBAL UTILITIES ===
    window.RFCell = {
        showToast: showToast,
        
        // Add product to cart programmatically
        addToCart: (productId, quantity = 1) => {
            console.log(`Adding product ${productId} (qty: ${quantity}) to cart`);
            showToast('Produto adicionado ao carrinho!', 'success');
        },
        
        // Update cart count
        updateCartCount: (count) => {
            const badge = document.querySelector('.cart-badge');
            if (badge) {
                badge.textContent = count;
            }
        },
        
        // Show loading state
        showLoading: () => {
            const loader = document.createElement('div');
            loader.id = 'rfcell-loader';
            Object.assign(loader.style, {
                position: 'fixed',
                top: '0',
                left: '0',
                right: '0',
                bottom: '0',
                background: 'rgba(0, 0, 0, 0.5)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: '99999'
            });
            loader.innerHTML = '<div style="width:50px;height:50px;border:4px solid rgba(255,255,255,0.3);border-top-color:#FF6B35;border-radius:50%;animation:spin 1s linear infinite"></div>';
            document.body.appendChild(loader);
        },
        
        // Hide loading state
        hideLoading: () => {
            const loader = document.getElementById('rfcell-loader');
            if (loader) {
                loader.remove();
            }
        }
    };

})();

// === SPIN ANIMATION FOR LOADER ===
const spinStyle = document.createElement('style');
spinStyle.textContent = `
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(spinStyle);