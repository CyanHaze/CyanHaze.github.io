(function () {
  'use strict';

  /* 1. Sticky top navigation bar shadow & active section highlighting */
  var topNav = document.querySelector('.top-nav');
  if (topNav) {
    var syncNav = function () {
      topNav.classList.toggle('is-scrolled', window.scrollY > 48);
    };
    window.addEventListener('scroll', syncNav, { passive: true });
    syncNav();

    // Keep the links visible and wrapping until the menu button is ready.
    var links = topNav.querySelector('.top-nav__links');
    var menu = document.createElement('button');
    menu.type = 'button';
    menu.className = 'top-nav__menu';
    menu.textContent = 'Menu';
    links.id = 'primary-links';
    menu.setAttribute('aria-controls', links.id);
    menu.setAttribute('aria-expanded', 'false');
    links.before(menu);

    var closeMenu = function () {
      menu.setAttribute('aria-expanded', 'false');
    };
    menu.addEventListener('click', function () {
      menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true');
    });
    document.addEventListener('click', function (e) {
      if (!menu.contains(e.target)) closeMenu();
    });
    document.addEventListener('focusin', function (e) {
      if (e.target !== menu && !links.contains(e.target)) closeMenu();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        closeMenu();
        menu.focus();
      }
    });
    window.matchMedia('(max-width: 40rem)').addEventListener('change', closeMenu);
  }

  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.top-nav__links a[href^="#"]'));
  if (navLinks.length && 'IntersectionObserver' in window) {
    var sections = navLinks
      .map(function (link) {
        return document.querySelector(link.getAttribute('href'));
      })
      .filter(Boolean);

    var sectionObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var id = '#' + entry.target.id;
          navLinks.forEach(function (link) {
            link.classList.toggle('is-active', link.getAttribute('href') === id);
          });
        });
      },
      { rootMargin: '-25% 0px -65% 0px' }
    );
    sections.forEach(function (sec) {
      sectionObserver.observe(sec);
    });
  }

  /* 2. Light / Dark theme toggle */
  var themeToggle = document.getElementById('theme-toggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var html = document.documentElement;
      var next = html.dataset.theme === 'dark' ? 'light' : 'dark';
      html.dataset.theme = next;
      try {
        localStorage.setItem('cyanhaze-theme', next);
      } catch (e) {}
    });
  }

  /* 3. Click-to-copy email */
  var emailBtn = document.getElementById('email-copy');
  if (emailBtn) {
    var hint = emailBtn.querySelector('.email-copy__hint');
    var copyTimer = null;
    var addr = emailBtn.getAttribute('data-u') + '@' + emailBtn.getAttribute('data-h');

    emailBtn.addEventListener('click', function () {
      var showCopied = function () {
        emailBtn.classList.add('is-copied');
        if (hint) hint.textContent = 'Copied!';
        clearTimeout(copyTimer);
        copyTimer = setTimeout(function () {
          emailBtn.classList.remove('is-copied');
          if (hint) hint.textContent = 'Copy';
        }, 1600);
      };

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(addr).then(showCopied, function () {
          window.location.href = 'mailto:' + addr;
        });
      } else {
        window.location.href = 'mailto:' + addr;
      }
    });
  }

  /* 4. News board bottom fade mask */
  var newsBoard = document.querySelector('.news-board');
  if (newsBoard) {
    var updateNewsFade = function () {
      var hasMore = newsBoard.scrollTop + newsBoard.clientHeight < newsBoard.scrollHeight - 4;
      newsBoard.classList.toggle('has-more', hasMore);
    };
    newsBoard.addEventListener('scroll', updateNewsFade, { passive: true });
    window.addEventListener('resize', updateNewsFade);
    updateNewsFade();
  }

  /* 5. Accessible WeChat QR modal */
  var wechatTrigger = document.getElementById('wechat-trigger');
  var wechatModal = document.getElementById('wechat-modal');
  if (wechatTrigger && wechatModal) {
    var closeBtn = wechatModal.querySelector('.modal__close');
    var prevFocus = null;

    var closeModal = function () {
      if (wechatModal.hidden) return;
      wechatModal.hidden = true;
      document.body.classList.remove('modal-open');
      if (prevFocus && typeof prevFocus.focus === 'function') {
        prevFocus.focus();
      }
    };

    var openModal = function () {
      prevFocus = document.activeElement;
      var qr = wechatModal.querySelector('img[data-src]');
      if (qr) {
        qr.src = qr.getAttribute('data-src');
        qr.removeAttribute('data-src');
      }
      wechatModal.hidden = false;
      document.body.classList.add('modal-open');
      if (closeBtn) closeBtn.focus();
    };

    wechatTrigger.addEventListener('click', openModal);
    wechatModal.addEventListener('click', function (e) {
      if (e.target && e.target.getAttribute('data-close-modal') === 'true') {
        closeModal();
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !wechatModal.hidden) {
        closeModal();
      }
    });
  }

  /* 6. Quietly refresh GitHub star counts if API is reachable */
  var starNodes = Array.prototype.slice.call(document.querySelectorAll('[data-gh-repo]'));
  if (starNodes.length && window.fetch) {
    var fmtStars = function (n) {
      return n >= 1000 ? (n / 1000).toFixed(1).replace(/\.0$/, '') + 'k' : String(n);
    };
    starNodes.forEach(function (el) {
      var repo = el.getAttribute('data-gh-repo');
      var countEl = el.querySelector('.gh-stars-count');
      if (!repo || !countEl) return;
      var cacheKey = 'gh-stars:' + repo;
      try {
        var cached = sessionStorage.getItem(cacheKey);
        if (cached) {
          countEl.textContent = cached;
          el.hidden = false;
          return;
        }
      } catch (e) {}

      fetch('https://api.github.com/repos/' + repo)
        .then(function (res) {
          return res.ok ? res.json() : null;
        })
        .then(function (data) {
          if (!data || typeof data.stargazers_count !== 'number') return;
          var formatted = fmtStars(data.stargazers_count);
          countEl.textContent = formatted;
          el.hidden = false;
          try {
            sessionStorage.setItem(cacheKey, formatted);
          } catch (e) {}
        })
        .catch(function () {});
    });
  }

  /* 7. Filter tabs (Journal year groups & Course category tags) */
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll('[data-filter-group]'));
  if (filterButtons.length) {
    var groups = Array.prototype.slice.call(document.querySelectorAll('[data-group]'));
    filterButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var target = btn.getAttribute('data-filter-group');
        filterButtons.forEach(function (b) {
          b.setAttribute('aria-pressed', String(b === btn));
        });
        groups.forEach(function (g) {
          g.hidden = target !== 'all' && g.getAttribute('data-group') !== target;
        });
      });
    });
  }

  /* 8. Click-to-zoom lightbox for prose images */
  var proseImgs = Array.prototype.slice.call(document.querySelectorAll('.prose img'));
  if (proseImgs.length) {
    var lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.hidden = true;
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Image preview');
    lb.innerHTML =
      '<button type="button" class="lightbox__close" aria-label="Close image preview">&times;</button>' +
      '<div><img class="lightbox__img" alt=""><div class="lightbox__caption"></div></div>';
    document.body.appendChild(lb);

    var lbImg = lb.querySelector('.lightbox__img');
    var lbCap = lb.querySelector('.lightbox__caption');
    var lbClose = lb.querySelector('.lightbox__close');

    var closeLb = function () {
      if (lb.hidden) return;
      lb.hidden = true;
      document.body.classList.remove('modal-open');
    };

    proseImgs.forEach(function (img) {
      img.addEventListener('click', function () {
        lbImg.src = img.currentSrc || img.src;
        lbImg.alt = img.alt || '';
        lbCap.textContent = img.title || (img.alt && img.alt !== '本地图片' && !/^image-/.test(img.alt) ? img.alt : '');
        lb.hidden = false;
        document.body.classList.add('modal-open');
        lbClose.focus();
      });
    });

    lbClose.addEventListener('click', closeLb);
    lb.addEventListener('click', function (e) {
      if (e.target === lb) closeLb();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !lb.hidden) closeLb();
    });
  }
})();
