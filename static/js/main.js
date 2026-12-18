document.addEventListener('DOMContentLoaded', function () {
    const navbar = document.querySelector('.app-navbar');
    const themeToggle = document.getElementById('theme-toggle');
    const themeStorageKey = 'bustrack-theme';

    function applyTheme(theme) {
        const isDark = theme === 'dark';
        document.documentElement.setAttribute('data-bs-theme', isDark ? 'dark' : 'light');
        if (themeToggle) {
            themeToggle.setAttribute('aria-pressed', String(isDark));
            const icon = themeToggle.querySelector('i');
            const label = themeToggle.querySelector('.visually-hidden');
            if (icon) icon.className = isDark ? 'bi bi-sun' : 'bi bi-moon-stars';
            if (label) label.textContent = isDark ? 'Switch to light mode' : 'Switch to dark mode';
        }
    }

    let initialTheme = 'light';
    try {
        initialTheme = localStorage.getItem(themeStorageKey) ||
            (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    } catch (error) {
        console.warn('Theme preference storage is unavailable:', error);
    }
    applyTheme(initialTheme);

    if (themeToggle) {
        themeToggle.addEventListener('click', function () {
            const nextTheme = document.documentElement.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
            applyTheme(nextTheme);
            try {
                localStorage.setItem(themeStorageKey, nextTheme);
            } catch (error) {
                console.warn('Theme preference could not be saved:', error);
            }
        });
    }

    document.querySelectorAll('[data-toggle-password]').forEach(function (button) {
        button.addEventListener('click', function () {
            const input = document.getElementById(button.dataset.togglePassword);
            if (!input) return;
            const visible = input.type === 'password';
            input.type = visible ? 'text' : 'password';
            button.setAttribute('aria-label', visible ? 'Hide password' : 'Show password');
            const icon = button.querySelector('i');
            if (icon) icon.className = visible ? 'bi bi-eye-slash' : 'bi bi-eye';
        });
    });

    const updateNavbar = function () {
        if (!navbar) return;
        navbar.classList.toggle('navbar-scrolled', window.scrollY > 12);
    };

    window.addEventListener('scroll', updateNavbar, { passive: true });
    updateNavbar();

    document.querySelectorAll('[data-confirm]').forEach(function (element) {
        element.addEventListener('click', function (event) {
            if (!window.confirm(element.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });
});