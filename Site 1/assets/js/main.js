// Main JavaScript for Dr. Mahmoud Amin Website
// Using vanilla JavaScript with jQuery for enhanced functionality

$(document).ready(function() {
    'use strict';

    // Initialize all components
    initNavbar();
    initScrollAnimations();
    initBackToTop();
    initCarousels();
    initMobileFloatingBar();
    initSmoothScrolling();
    initLazyLoading();
    initFormValidation();
    initGalleryFilters();
    initModals();
    initAccordions();
    initCounters();
    initParallax();
    initPreloader();
    
    // Animations removed for static design

    // Navbar functionality
    function initNavbar() {
        const navbar = $('.navbar');
        const topBar = $('.top-bar');
        
        // Navbar scroll effect
        $(window).scroll(function() {
            const scrollTop = $(window).scrollTop();
            
            if (scrollTop > 100) {
                navbar.addClass('scrolled');
                topBar.fadeOut(300);
            } else {
                navbar.removeClass('scrolled');
                topBar.fadeIn(300);
            }
        });

        // Mobile menu close on link click
        $('.navbar-nav .nav-link').on('click', function() {
            if ($(window).width() < 992) {
                $('.navbar-collapse').collapse('hide');
            }
        });

        // Active link highlighting
        const currentPage = window.location.pathname.split('/').pop() || 'index.html';
        $('.navbar-nav .nav-link').each(function() {
            const href = $(this).attr('href');
            if (href === currentPage || (currentPage === '' && href === 'index.html')) {
                $(this).addClass('active');
            }
        });
    }

    // Scroll animations using Intersection Observer
    function initScrollAnimations() {
        if ('IntersectionObserver' in window) {
            const observerOptions = {
                threshold: 0.1,
                rootMargin: '0px 0px -50px 0px'
            };

            const observer = new IntersectionObserver(function(entries) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('animate-in');
                        observer.unobserve(entry.target);
                    }
                });
            }, observerOptions);

            // Observe elements for animation
            $('.service-card, .testimonial-card, .value-prop, .trust-item, .before-after-item').each(function() {
                $(this).addClass('animate-on-scroll');
                observer.observe(this);
            });
        } else {
            // Fallback for older browsers
            $(window).scroll(function() {
                $('.animate-on-scroll').each(function() {
                    const elementTop = $(this).offset().top;
                    const elementBottom = elementTop + $(this).outerHeight();
                    const viewportTop = $(window).scrollTop();
                    const viewportBottom = viewportTop + $(window).height();

                    if (elementBottom > viewportTop && elementTop < viewportBottom) {
                        $(this).addClass('animate-in');
                    }
                });
            });
        }
    }

    // Back to top button
    function initBackToTop() {
        const backToTopBtn = $('#backToTop');
        
        $(window).scroll(function() {
            if ($(window).scrollTop() > 300) {
                backToTopBtn.addClass('show');
            } else {
                backToTopBtn.removeClass('show');
            }
        });

        backToTopBtn.on('click', function(e) {
            e.preventDefault();
            $('html, body').animate({
                scrollTop: 0
            }, 800, 'easeInOutCubic');
        });
    }

    // Carousel initialization
    function initCarousels() {
        // Before/After carousel
        $('#beforeAfterCarousel').carousel({
            interval: 5000,
            pause: 'hover'
        });

        // Custom carousel controls
        $('.carousel-control-prev, .carousel-control-next').on('click', function(e) {
            e.preventDefault();
            const target = $(this).data('bs-target');
            const direction = $(this).hasClass('carousel-control-prev') ? 'prev' : 'next';
            
            $(target).carousel(direction);
        });

        // Carousel indicators
        $('.carousel-indicators button').on('click', function() {
            const target = $(this).data('bs-target');
            const slideTo = $(this).data('bs-slide-to');
            
            $(target).carousel(slideTo);
        });
    }

    // Mobile floating bar
    function initMobileFloatingBar() {
        const mobileBar = $('.mobile-floating-bar');
        
        $(window).scroll(function() {
            if ($(window).width() < 992) {
                const scrollTop = $(window).scrollTop();
                const windowHeight = $(window).height();
                const documentHeight = $(document).height();
                
                if (scrollTop + windowHeight < documentHeight - 100) {
                    mobileBar.fadeIn(300);
                } else {
                    mobileBar.fadeOut(300);
                }
            }
        });

        // Hide on desktop
        if ($(window).width() >= 992) {
            mobileBar.hide();
        }
    }

    // Smooth scrolling for anchor links
    function initSmoothScrolling() {
        $('a[href^="#"]').on('click', function(e) {
            const target = $(this.getAttribute('href'));
            
            if (target.length) {
                e.preventDefault();
                $('html, body').animate({
                    scrollTop: target.offset().top - 80
                }, 800, 'easeInOutCubic');
            }
        });
    }

    // Lazy loading for images
    function initLazyLoading() {
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver(function(entries, observer) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        img.src = img.dataset.src;
                        img.classList.remove('lazy');
                        imageObserver.unobserve(img);
                    }
                });
            });

            $('img[data-src]').each(function() {
                imageObserver.observe(this);
            });
        }
    }

    // Form validation (for any future forms)
    function initFormValidation() {
        $('form').on('submit', function(e) {
            e.preventDefault();
            
            let isValid = true;
            const form = $(this);
            
            // Remove previous error states
            form.find('.is-invalid').removeClass('is-invalid');
            form.find('.invalid-feedback').remove();
            
            // Validate required fields
            form.find('[required]').each(function() {
                const field = $(this);
                const value = field.val().trim();
                
                if (!value) {
                    field.addClass('is-invalid');
                    field.after('<div class="invalid-feedback">This field is required.</div>');
                    isValid = false;
                }
            });
            
            // Validate email
            form.find('input[type="email"]').each(function() {
                const field = $(this);
                const value = field.val().trim();
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                
                if (value && !emailRegex.test(value)) {
                    field.addClass('is-invalid');
                    field.after('<div class="invalid-feedback">Please enter a valid email address.</div>');
                    isValid = false;
                }
            });
            
            if (isValid) {
                // Form is valid, proceed with submission
                console.log('Form is valid');
            }
        });
    }

    // Gallery filters
    function initGalleryFilters() {
        console.log('Initializing gallery filters...'); // Debug log
        
        // Remove any existing event handlers
        $('.btn-filter').off('click');
        
        // Add click event handler
        $('.btn-filter').on('click', function(e) {
            e.preventDefault();
            const filter = $(this).data('filter');
            console.log('Filter clicked:', filter); // Debug log
            
            // Update active filter
            $('.btn-filter').removeClass('active');
            $(this).addClass('active');
            
            // Filter gallery items with animation
            if (filter === 'all') {
                $('.gallery-item').each(function() {
                    $(this).fadeIn(300);
                });
                console.log('Showing all items'); // Debug log
            } else {
                $('.gallery-item').each(function() {
                    if ($(this).data('category') === filter) {
                        $(this).fadeIn(300);
                    } else {
                        $(this).fadeOut(300);
                    }
                });
                console.log(`Filtering for category: ${filter}`); // Debug log
            }
        });
        
        console.log('Gallery filters initialized'); // Debug log
    }

    // Modal initialization
    function initModals() {
        // Gallery modal
        $('.gallery-item').on('click', function() {
            const img = $(this).find('img');
            const src = img.attr('src');
            const alt = img.attr('alt');
            
            const modal = $(`
                <div class="modal fade" id="galleryModal" tabindex="-1">
                    <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">${alt}</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body text-center">
                                <img src="${src}" alt="${alt}" class="img-fluid">
                            </div>
                        </div>
                    </div>
                </div>
            `);
            
            $('body').append(modal);
            $('#galleryModal').modal('show');
            
            $('#galleryModal').on('hidden.bs.modal', function() {
                $(this).remove();
            });
        });
    }

    // Accordion functionality
    function initAccordions() {
        $('.accordion-button').on('click', function() {
            const target = $(this).data('bs-target');
            const collapse = $(target);
            
            // Close other accordions in the same group
            const accordion = $(this).closest('.accordion');
            accordion.find('.accordion-collapse').not(collapse).collapse('hide');
        });
    }

    // Counter animations
    function initCounters() {
        $('.counter').each(function() {
            const counter = $(this);
            const target = parseInt(counter.data('target'));
            const duration = counter.data('duration') || 2000;
            
            const observer = new IntersectionObserver(function(entries) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        animateCounter(counter, target, duration);
                        observer.unobserve(entry.target);
                    }
                });
            });
            
            observer.observe(counter[0]);
        });
    }

    function animateCounter(element, target, duration) {
        let start = 0;
        const increment = target / (duration / 16);
        
        const timer = setInterval(function() {
            start += increment;
            element.text(Math.floor(start));
            
            if (start >= target) {
                element.text(target);
                clearInterval(timer);
            }
        }, 16);
    }

    // Parallax effects
    function initParallax() {
        if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            $(window).scroll(function() {
                const scrolled = $(window).scrollTop();
                const parallaxElements = $('.parallax');
                
                parallaxElements.each(function() {
                    const element = $(this);
                    const speed = element.data('speed') || 0.5;
                    const yPos = -(scrolled * speed);
                    element.css('transform', `translateY(${yPos}px)`);
                });
            });
        }
    }

    // Preloader
    function initPreloader() {
        $(window).on('load', function() {
            $('.preloader').fadeOut(500);
        });
    }

    // Utility functions
    function debounce(func, wait, immediate) {
        let timeout;
        return function() {
            const context = this;
            const args = arguments;
            const later = function() {
                timeout = null;
                if (!immediate) func.apply(context, args);
            };
            const callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func.apply(context, args);
        };
    }

    function throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    // Animation functions removed for static design

    // Window resize handler
    $(window).on('resize', debounce(function() {
        // Recalculate layouts on resize
        if ($(window).width() >= 992) {
            $('.mobile-floating-bar').hide();
        } else {
            $('.mobile-floating-bar').show();
        }
    }, 250));

    // Performance optimization
    $(window).on('scroll', throttle(function() {
        // Throttled scroll events for better performance
    }, 16));

    // Console welcome message
    console.log('%cDr. Mahmoud Amin Website', 'color: #d4af37; font-size: 20px; font-weight: bold;');
    console.log('%cWelcome to our website! For any technical inquiries, please contact our development team.', 'color: #cccccc; font-size: 14px;');
});

// Additional CSS for animations
const animationCSS = `
    .animate-on-scroll {
        opacity: 0;
        transform: translateY(30px);
        transition: all 0.6s ease;
    }
    
    .animate-fadeInUp {
        opacity: 1;
        transform: translateY(0);
    }
    
    .animate-fadeInLeft {
        opacity: 1;
        transform: translateX(0);
    }
    
    .animate-fadeInRight {
        opacity: 1;
        transform: translateX(0);
    }
    
    .animate-scaleIn {
        opacity: 1;
        transform: scale(1);
    }
    
    .animate-rotateIn {
        opacity: 1;
        transform: rotate(0deg);
    }
    
    .lazy {
        opacity: 0;
        transition: opacity 0.3s;
    }
    
    .lazy.loaded {
        opacity: 1;
    }
`;


});

// Inject animation CSS
const style = document.createElement('style');
style.textContent = animationCSS;
document.head.appendChild(style);
