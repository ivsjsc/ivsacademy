/** Single owner of shared header desktop disclosures and mobile drawer. */
'use strict';

const IVSHeaderController = {
    _ivs_initialized: false,
    activeDesktop: null,
    desktopTimer: 0,
    mobileCloseTimer: 0,
    mobileFocusTimer: 0,

    cacheDOM() {
        this.header = document.getElementById('ivs-main-header');
        this.desktopNav = document.getElementById('main-navigation');
        this.desktopMenus = Array.from(this.header?.querySelectorAll('.desktop-dropdown-container') || []).map((container, index) => {
            const trigger = container.querySelector('.desktop-nav-dropdown-toggle');
            const panel = container.querySelector('.desktop-dropdown, .desktop-mega-menu');
            if (!trigger || !panel) return null;
            panel.id ||= 'ivs-desktop-dropdown-' + (index + 1);
            trigger.setAttribute('aria-controls', panel.id);
            trigger.setAttribute('aria-expanded', 'false');
            panel.setAttribute('aria-hidden', 'true');
            panel.inert = true;
            return { container, trigger, panel };
        }).filter(Boolean);
        this.mobilePanel = document.getElementById('ivs-mobile-menu-panel');
        this.mobileOpenBtn = document.getElementById('mobile-menu-open-btn');
        this.mobileCloseBtn = document.getElementById('mobile-menu-close-btn');
        this.mobileBackdrop = document.getElementById('ivs-mobile-menu-backdrop');
        this.mobileMenuContainer = document.getElementById('ivs-mobile-menu-container');
        this.mobileMenu = document.getElementById('ivs-mobile-main-nav');
        this.navLinks = document.querySelectorAll('a.desktop-nav-link, .dropdown-item, #ivs-mobile-main-nav a, a.bottom-nav-item');
    },

    desktopVisible() {
        return Boolean(this.desktopNav?.getClientRects().length && getComputedStyle(this.desktopNav).display !== 'none');
    },

    clearDesktopTimer() {
        window.clearTimeout(this.desktopTimer);
        this.desktopTimer = 0;
    },

    closeLanguages() {
        for (const [buttonId, panelId] of [['lang-main-btn','lang-dropdown'],['mobile-lang-main-btn','mobile-lang-dropdown']]) {
            document.getElementById(panelId)?.classList.add('hidden');
            document.getElementById(buttonId)?.setAttribute('aria-expanded', 'false');
        }
    },

    positionDesktop(menu) {
        const viewport = document.documentElement.clientWidth;
        const header = this.header.getBoundingClientRect();
        const trigger = menu.trigger.getBoundingClientRect();
        const width = menu.panel.offsetWidth;
        if (!width) return;
        const left = menu.panel.classList.contains('desktop-mega-menu')
            ? (viewport - width) / 2
            : trigger.left + trigger.width / 2 - width / 2;
        const clamped = Math.max(12, Math.min(left, viewport - width - 12));
        menu.panel.style.setProperty('--ivs-menu-left', (clamped - header.left) + 'px');
        menu.panel.style.setProperty('--ivs-menu-top', Math.max(0, header.height + 4) + 'px');
    },

    closeDesktop(restoreFocus = false) {
        this.clearDesktopTimer();
        const active = this.activeDesktop;
        if (!active) return;
        if (restoreFocus && active.trigger.getClientRects().length) active.trigger.focus();
        active.container.classList.remove('open');
        active.trigger.setAttribute('aria-expanded', 'false');
        active.panel.setAttribute('aria-hidden', 'true');
        active.panel.inert = true;
        this.activeDesktop = null;
    },

    openDesktop(menu, mode = 'hover') {
        this.clearDesktopTimer();
        if (!this.desktopVisible()) return;
        if (this.activeDesktop !== menu) this.closeDesktop();
        this.closeLanguages();
        menu.mode = mode;
        this.activeDesktop = menu;
        this.positionDesktop(menu);
        menu.panel.inert = false;
        menu.container.classList.add('open');
        menu.trigger.setAttribute('aria-expanded', 'true');
        menu.panel.setAttribute('aria-hidden', 'false');
    },

    desktopItems(menu) {
        return Array.from(menu.panel.querySelectorAll('a[href], button:not([disabled])'));
    },

    bindDesktopMenus() {
        for (const menu of this.desktopMenus) {
            const { container, trigger, panel } = menu;
            const pointerEnter = event => {
                if (event.pointerType !== 'mouse') return;
                this.clearDesktopTimer();
                if (this.activeDesktop === menu) return;
                if (this.activeDesktop?.mode === 'keyboard' && this.activeDesktop.container.contains(document.activeElement)) return;
                this.desktopTimer = window.setTimeout(() => this.openDesktop(menu), 75);
            };
            const pointerLeave = event => {
                if (event.pointerType !== 'mouse') return;
                if (container.contains(event.relatedTarget)) return;
                this.clearDesktopTimer();
                if (this.activeDesktop === menu && menu.mode === 'hover') {
                    this.desktopTimer = window.setTimeout(() => {
                        if (this.activeDesktop === menu && !container.contains(document.activeElement)) this.closeDesktop();
                    }, 180);
                }
            };
            container.addEventListener('pointerenter', pointerEnter);
            container.addEventListener('pointerleave', pointerLeave);
            panel.addEventListener('pointerenter', () => this.clearDesktopTimer());
            trigger.addEventListener('click', event => {
                event.preventDefault();
                const wasOpen = this.activeDesktop === menu;
                if (wasOpen && menu.mode !== 'hover') this.closeDesktop();
                else this.openDesktop(menu, event.detail === 0 ? 'keyboard' : 'click');
            });
            trigger.addEventListener('keydown', event => {
                if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
                    event.preventDefault(); this.openDesktop(menu, 'keyboard');
                    const items = this.desktopItems(menu);
                    (event.key === 'ArrowDown' ? items[0] : items[items.length - 1])?.focus();
                }
            });
            container.addEventListener('keydown', event => {
                if (event.key === 'Escape' && this.activeDesktop === menu) {
                    event.preventDefault(); event.stopPropagation(); this.closeDesktop(true);
                } else if (panel.contains(event.target) && ['ArrowDown','ArrowUp','Home','End'].includes(event.key)) {
                    event.preventDefault();
                    const items = this.desktopItems(menu);
                    const index = items.indexOf(document.activeElement);
                    const target = event.key === 'Home' ? 0 : event.key === 'End' ? items.length - 1
                        : (index + (event.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
                    items[target]?.focus();
                }
            });
            container.addEventListener('focusout', event => {
                if (this.activeDesktop === menu && !container.contains(event.relatedTarget)) this.closeDesktop();
            });
            panel.addEventListener('click', event => {
                if (event.target.closest('a[href]')) this.closeDesktop();
            });
        }
        document.addEventListener('pointerdown', event => {
            if (this.activeDesktop && !this.activeDesktop.container.contains(event.target)) this.closeDesktop();
        });
    },

    resetSubmenus() {
        this.mobileMenu?.querySelectorAll('.mobile-submenu-toggle').forEach(trigger => this.setSubmenu(trigger, false));
    },

    setSubmenu(trigger, open) {
        const panel = document.getElementById(trigger.getAttribute('aria-controls'));
        if (!panel || !this.mobileMenu?.contains(panel)) return;
        trigger.setAttribute('aria-expanded', String(open));
        panel.setAttribute('aria-hidden', String(!open));
        panel.inert = !open;
    },

    toggleMobileMenu(show, { restoreFocus = true } = {}) {
        if (!this.mobilePanel || !this.mobileMenuContainer) return;
        const open = Boolean(show);
        const wasOpen = this.mobileOpenBtn?.getAttribute('aria-expanded') === 'true';
        if (open === wasOpen) return;
        window.clearTimeout(this.mobileCloseTimer);
        window.clearTimeout(this.mobileFocusTimer);
        this.mobileOpenBtn?.setAttribute('aria-expanded', String(open));
        if (open) {
            this.closeDesktop(); this.closeLanguages(); this.resetSubmenus();
            if (this.mobileMenu) this.mobileMenu.scrollTop = 0;
            this.mobilePanel.classList.remove('hidden', 'opacity-0');
            this.mobilePanel.inert = false;
            this.mobilePanel.setAttribute('aria-hidden', 'false');
            document.body.classList.add('menu-open');
            // Commit the closed transform first, then make the drawer visible
            // and focus its close button after the open style has taken effect.
            this.mobilePanel.getBoundingClientRect();
            this.mobilePanel.classList.add('is-open');
            const focusDrawer = () => {
                if (this.mobileOpenBtn?.getAttribute('aria-expanded') !== 'true') return;
                if (this.mobilePanel.contains(document.activeElement)) return;
                this.mobileCloseBtn?.getBoundingClientRect();
                this.mobileCloseBtn?.focus({ preventScroll: true });
            };
            // Defer focus past pointer default actions and the first rendered
            // frame. Do not steal focus if the user has already entered it.
            requestAnimationFrame(() => {
                focusDrawer();
                this.mobileFocusTimer = window.setTimeout(focusDrawer, 80);
            });
        } else {
            if (restoreFocus && this.mobileOpenBtn?.getClientRects().length) this.mobileOpenBtn.focus({ preventScroll: true });
            else if (this.mobilePanel.contains(document.activeElement)) document.activeElement.blur();
            this.mobilePanel.classList.remove('is-open');
            this.mobilePanel.setAttribute('aria-hidden', 'true');
            this.mobilePanel.inert = true;
            if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
                this.finishMobileMenuClose();
            } else {
                this.mobileCloseTimer = window.setTimeout(() => this.finishMobileMenuClose(), 300);
            }
        }
    },

    finishMobileMenuClose() {
        if (this.mobileOpenBtn?.getAttribute('aria-expanded') === 'true') return;
        this.mobilePanel?.classList.add('hidden');
        document.body.classList.remove('menu-open');
    },

    toggleSubmenu(trigger) {
        const willOpen = trigger.getAttribute('aria-expanded') !== 'true';
        this.mobileMenu?.querySelectorAll('.mobile-submenu-toggle').forEach(other =>
            this.setSubmenu(other, other === trigger && willOpen));
    },

    handleMobileMenuClick(event) {
        const trigger = event.target.closest('.mobile-submenu-toggle');
        if (trigger && this.mobileMenu.contains(trigger)) {
            event.preventDefault(); this.toggleSubmenu(trigger); return;
        }
        if (event.target.closest('a[href]')) this.toggleMobileMenu(false, { restoreFocus: false });
    },

    normalizePath(path) {
        return path.replace(/\/index\.html$/, '/').replace(/\.html$/, '').replace(/\/$/, '') || '/';
    },

    updateActiveLinks() {
        const current = this.normalizePath(window.location.pathname);
        this.navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('aria-current') === 'page') link.removeAttribute('aria-current');
            try {
                const url = new URL(link.href, location.origin);
                if (url.origin !== location.origin || url.hash || this.normalizePath(url.pathname) !== current) return;
                link.classList.add('active');
                link.setAttribute('aria-current', 'page');
            } catch (_) { /* malformed legacy href */ }
        });
        this.desktopMenus.forEach(({trigger, panel}) =>
            trigger.classList.toggle('active', Boolean(panel.querySelector('[aria-current="page"]'))));
    },

    onScroll() { this.header?.classList.toggle('scrolled', window.scrollY > 10); },

    bindEvents() {
        this.bindDesktopMenus();
        this.mobileOpenBtn?.addEventListener('click', event => { event.preventDefault(); this.toggleMobileMenu(true); });
        this.mobileCloseBtn?.addEventListener('click', event => { event.preventDefault(); this.toggleMobileMenu(false); });
        this.mobileBackdrop?.addEventListener('click', event => { if (event.target === this.mobileBackdrop) this.toggleMobileMenu(false); });
        this.mobileMenu?.addEventListener('click', event => this.handleMobileMenuClick(event));
        this.mobileMenuContainer?.addEventListener('transitionend', event => {
            if (event.target !== this.mobileMenuContainer || event.propertyName !== 'transform') return;
            if (this.mobileOpenBtn?.getAttribute('aria-expanded') === 'true') {
                if (!this.mobilePanel.contains(document.activeElement)) this.mobileCloseBtn?.focus({ preventScroll: true });
            } else this.finishMobileMenuClose();
        });
        window.addEventListener('scroll', () => this.onScroll(), { passive: true });
        window.addEventListener('resize', () => {
            if (this.desktopVisible()) {
                this.toggleMobileMenu(false, { restoreFocus: false });
                if (this.activeDesktop) this.positionDesktop(this.activeDesktop);
            } else this.closeDesktop();
            this.closeLanguages();
        }, { passive: true });
        window.addEventListener('languageChanged', () => {
            if (this.activeDesktop) this.positionDesktop(this.activeDesktop);
            this.updateActiveLinks();
        });
        document.addEventListener('keydown', event => {
            if (this.mobileOpenBtn?.getAttribute('aria-expanded') === 'true') {
                if (event.key === 'Escape') { event.preventDefault(); this.toggleMobileMenu(false); }
                if (event.key === 'Tab') {
                    const items = Array.from(this.mobilePanel.querySelectorAll('a[href], button:not([disabled]), input, select')).filter(item =>
                        item.getClientRects().length && !item.closest('[inert]'));
                    if (!items.length) return;
                    const first = items[0], last = items[items.length - 1];
                    if (!this.mobilePanel.contains(document.activeElement)) {
                        event.preventDefault();
                        (event.shiftKey ? last : this.mobileCloseBtn || first).focus({ preventScroll: true });
                        return;
                    }
                    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
                    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
                }
            }
        });
    },

    init() {
        if (this._ivs_initialized) return;
        this.cacheDOM();
        if (!this.header || !this.mobilePanel || !this.mobileMenu) return;
        // Ensure native drawer controls and all closed submenus have an inaccessible closed state.
        this.mobilePanel.inert = true;
        for (const panel of this.mobileMenu.querySelectorAll('.mobile-submenu-content')) {
            if (!panel.querySelector(':scope > .mobile-submenu-inner')) {
                const inner = document.createElement('div');
                inner.className = 'mobile-submenu-inner';
                while (panel.firstChild) inner.appendChild(panel.firstChild);
                panel.appendChild(inner);
            }
        }
        this.resetSubmenus();
        this.bindEvents();
        this.updateActiveLinks();
        this.onScroll();
        this._ivs_initialized = true;
    }
};
window.IVSHeaderController = IVSHeaderController;
if (document.getElementById('ivs-main-header')) IVSHeaderController.init();
