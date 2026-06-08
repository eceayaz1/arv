(function () {
    function bindDesktopDropdownHover() {
        if (window.innerWidth < 992 || !window.bootstrap || !window.bootstrap.Dropdown) {
            return;
        }

        document.querySelectorAll('header .dropdown').forEach(function (dropdown) {
            if (dropdown.dataset.arvHoverBound === '1') {
                return;
            }
            dropdown.dataset.arvHoverBound = '1';
            var toggle = dropdown.querySelector('[data-bs-toggle="dropdown"]');
            if (!toggle) {
                return;
            }
            var instance = window.bootstrap.Dropdown.getOrCreateInstance(toggle, {autoClose: 'outside'});
            dropdown.addEventListener('mouseenter', function () {
                instance.show();
            });
            dropdown.addEventListener('mouseleave', function () {
                instance.hide();
            });
        });
    }

    function initMobileNav() {
        var hamburger = document.getElementById('arvHamburger');
        var navStrip = document.getElementById('arvNavStrip');
        var overlay = document.getElementById('arvNavOverlay');
        var closeBtn = document.getElementById('arvNavClose');

        if (!hamburger || !navStrip) return;

        function openNav() {
            navStrip.classList.add('arv-nav-open');
            if (overlay) overlay.classList.add('arv-overlay-show');
            hamburger.setAttribute('aria-expanded', 'true');
            document.body.classList.add('arv-nav-body-lock');
        }

        function closeNav() {
            navStrip.classList.remove('arv-nav-open');
            if (overlay) overlay.classList.remove('arv-overlay-show');
            hamburger.setAttribute('aria-expanded', 'false');
            document.body.classList.remove('arv-nav-body-lock');
        }

        hamburger.addEventListener('click', function () {
            if (navStrip.classList.contains('arv-nav-open')) {
                closeNav();
            } else {
                openNav();
            }
        });

        if (closeBtn) closeBtn.addEventListener('click', closeNav);
        if (overlay) overlay.addEventListener('click', closeNav);

        document.querySelectorAll('.arv-main-nav-item.has-children .arv-main-nav-link').forEach(function (link) {
            link.addEventListener('click', function (e) {
                if (window.innerWidth >= 992) return;
                e.preventDefault();
                var item = this.closest('.arv-main-nav-item');
                item.classList.toggle('arv-open');
            });
        });

        window.addEventListener('resize', function () {
            if (window.innerWidth >= 992) {
                closeNav();
                document.querySelectorAll('.arv-main-nav-item.arv-open').forEach(function (item) {
                    item.classList.remove('arv-open');
                });
            }
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        bindDesktopDropdownHover();
        initMobileNav();
    });

    window.addEventListener('resize', bindDesktopDropdownHover);
})();
