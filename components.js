/* Offline support: register the service worker (see /sw.js) */
(function () {
    if (!('serviceWorker' in navigator)) return;
    var secure = location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    if (!secure) return;
    window.addEventListener('load', function () {
        navigator.serviceWorker.register('/sw.js').catch(function () {});
    });
})();

/* Ad slots: show a small "Advertisement" label only while an ad is actually shown,
 * and collapse slots AdSense could not fill. Only the wrapper gets a class — the <ins>
 * itself is never moved, so AdSense is unaffected. Wrappers that hold anything besides
 * the ad (and its init <script>) are skipped on purpose. */
(function () {
    var css = '.ad-wrap::before{content:"Advertisement";display:none;text-align:center;font:600 10px/1 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.08em;text-transform:uppercase;opacity:.6;margin:0 0 6px}' +
        '.ad-wrap:has(ins[data-ad-status="filled"])::before{display:block}' +
        '.ad-wrap:has(ins[data-ad-status="unfilled"]){display:none}';
    function tag() {
        var st = document.createElement('style');
        st.textContent = css;
        document.head.appendChild(st);
        document.querySelectorAll('ins.adsbygoogle').forEach(function (ins) {
            var p = ins.parentElement;
            if (!p || p === document.body) return;
            var alone = Array.prototype.every.call(p.children, function (c) { return c === ins || c.tagName === 'SCRIPT'; });
            if (alone) p.classList.add('ad-wrap');
        });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tag); else tag();
})();

/**
 * components.js - Fixed & Improved for thenepal.io
 * Loads header and footer + Mobile Menu + Active Link
 */

(async function () {
    /**
     * Execute scripts inside loaded HTML (important for future ads)
     */
    function executeScripts(container) {
        const scripts = container.querySelectorAll('script');
        scripts.forEach(oldScript => {
            const newScript = document.createElement('script');
            Array.from(oldScript.attributes).forEach(attr => {
                newScript.setAttribute(attr.name, attr.value);
            });
            newScript.textContent = oldScript.innerHTML;
            oldScript.parentNode.replaceChild(newScript, oldScript);
        });
    }

    /**
     * Load HTML component
     */
    async function loadComponent(id, url) {
        const element = document.getElementById(id);
        if (!element) {
            console.warn(`Element with id "${id}" not found`);
            return;
        }

        try {
            const response = await fetch(url);
            if (!response.ok) throw new Error(`HTTP error! Status: ${response.status}`);
            
            const html = await response.text();
            element.innerHTML = html;
            
            // Execute any scripts inside the loaded content
            executeScripts(element);
            
        } catch (error) {
            console.error(`❌ Failed to load ${url}:`, error);
            element.innerHTML = `<div style="color:red; text-align:center; padding:20px;">
                Could not load ${id}. Please check file path.
            </div>`;
        }
    }

    // Load Header and Footer in parallel
    await Promise.all([
        loadComponent('header', '/header.html'),
        loadComponent('footer', '/footer.html')
    ]);

    // ====================== ACTIVE LINK HIGHLIGHT ======================
    // This runs AFTER header and footer are loaded
    const currentPath = window.location.pathname.replace(/\/$/, '') || '/';
    
    document.querySelectorAll('.nav-links a, .mobile-nav-links a').forEach(link => {
        try {
            const linkPath = new URL(link.href, window.location.origin).pathname.replace(/\/$/, '') || '/';
            if (linkPath === currentPath || link.classList.contains('active')) {
                link.classList.add('active');
            }
        } catch (e) {
            // Ignore external links
        }
    });

})();
