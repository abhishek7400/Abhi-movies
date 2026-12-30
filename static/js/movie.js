(function () {
  'use strict';

  /* ---------------------------------------------------------
     Overlay Navbar Scroll Transition (Home & Detail)
     --------------------------------------------------------- */
  const overlayHeader = document.querySelector('.site-header.is-overlay');
  if (overlayHeader) {
    const syncHeader = function () {
      overlayHeader.classList.toggle('is-scrolled', window.scrollY > 40);
    };
    syncHeader();
    window.addEventListener('scroll', syncHeader, { passive: true });
  }

  /* ---------------------------------------------------------
     Mobile Navigation Toggle
     --------------------------------------------------------- */
  const navToggle = document.querySelector('[data-nav-toggle]');
  const navLinks = document.querySelector('[data-nav-links]');
  if (navToggle && navLinks) {
    navToggle.addEventListener('click', function () {
      const expanded = navToggle.getAttribute('aria-expanded') === 'true';
      navToggle.setAttribute('aria-expanded', String(!expanded));
      navLinks.classList.toggle('is-open', !expanded);
    });
  }

  /* ---------------------------------------------------------
     Dismissible Toast Notifications
     --------------------------------------------------------- */
  document.querySelectorAll('[data-toast]').forEach(function (toast) {
    const closeBtn = toast.querySelector('[data-toast-close]');
    const dismiss = function () {
      if (toast.classList.contains('is-hiding')) return;
      toast.classList.add('is-hiding');
      setTimeout(function () {
        toast.remove();
      }, 260);
    };
    if (closeBtn) closeBtn.addEventListener('click', dismiss);
    setTimeout(dismiss, 4500);
  });

  /* ---------------------------------------------------------
     Home Hero Featured Carousel
     --------------------------------------------------------- */
  const heroShowcase = document.querySelector('[data-hero-showcase]');
  if (heroShowcase) {
    const slides = heroShowcase.querySelectorAll('[data-hero-slide]');
    const thumbs = heroShowcase.querySelectorAll('[data-hero-thumb]');
    if (slides.length > 1) {
      let current = 0;
      let timer = null;

      const showSlide = function (index) {
        current = (index + slides.length) % slides.length;
        slides.forEach(function (slide, idx) {
          slide.classList.toggle('is-active', idx === current);
          slide.setAttribute('aria-hidden', String(idx !== current));
        });
        thumbs.forEach(function (thumb, idx) {
          const active = idx === current;
          thumb.classList.toggle('is-active', active);
          thumb.setAttribute('aria-selected', String(active));
        });
      };

      const startAuto = function () {
        stopAuto();
        timer = setInterval(function () {
          showSlide(current + 1);
        }, 7000);
      };

      const stopAuto = function () {
        if (timer) {
          clearInterval(timer);
          timer = null;
        }
      };

      thumbs.forEach(function (thumb, idx) {
        thumb.addEventListener('click', function () {
          showSlide(idx);
          startAuto();
        });
      });

      heroShowcase.addEventListener('mouseenter', stopAuto);
      heroShowcase.addEventListener('mouseleave', startAuto);
      startAuto();
    }
  }

  /* ---------------------------------------------------------
     AJAX Watchlist Toggle Buttons
     --------------------------------------------------------- */
  document.querySelectorAll('[data-watchlist-form]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!window.fetch) return;
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const csrfInput = form.querySelector('input[name="csrfmiddlewaretoken"]');

      fetch(form.action, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': csrfInput ? csrfInput.value : '',
        },
        credentials: 'same-origin',
      })
        .then(function (res) {
          if (!res.ok) throw new Error('Request failed');
          return res.json();
        })
        .then(function (data) {
          if (!data || !data.ok) return;
          if (btn) {
            btn.classList.toggle('is-saved', data.is_watchlist);
            btn.setAttribute('aria-pressed', String(data.is_watchlist));
            const labelEl = btn.querySelector('[data-watchlist-label]');
            if (labelEl) {
              labelEl.textContent = data.is_watchlist ? 'In Watchlist' : 'Watchlist';
            }
            btn.setAttribute(
              'title',
              data.is_watchlist ? 'Remove from Watchlist' : 'Add to Watchlist'
            );
          }

          document.querySelectorAll('[data-watchlist-count]').forEach(function (badge) {
            badge.textContent = data.watchlist_count;
            badge.style.display = data.watchlist_count > 0 ? 'inline-flex' : 'none';
          });
        })
        .catch(function () {
          form.submit();
        });
    });
  });

  /* ---------------------------------------------------------
     Catalog: Poster Grid / List View Toggle
     --------------------------------------------------------- */
  const viewContainer = document.querySelector('[data-view-container]');
  const viewButtons = document.querySelectorAll('[data-view-btn]');
  if (viewContainer && viewButtons.length) {
    const STORAGE_KEY = 'abhi_movies_catalog_view';
    const applyView = function (view) {
      const validView = view === 'table' ? 'table' : 'grid';
      viewContainer.setAttribute('data-view', validView);
      viewButtons.forEach(function (btn) {
        const active = btn.getAttribute('data-view-btn') === validView;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', String(active));
      });
    };

    let saved = 'grid';
    try {
      saved = localStorage.getItem(STORAGE_KEY) || 'grid';
    } catch (_) {
      saved = 'grid';
    }
    applyView(saved);

    viewButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const nextView = btn.getAttribute('data-view-btn');
        applyView(nextView);
        try {
          localStorage.setItem(STORAGE_KEY, nextView);
        } catch (_) {
          // ignore
        }
      });
    });
  }

  /* ---------------------------------------------------------
     Auto-submit sort dropdown
     --------------------------------------------------------- */
  const sortSelect = document.querySelector('[data-auto-submit]');
  if (sortSelect && sortSelect.form) {
    sortSelect.addEventListener('change', function () {
      sortSelect.form.submit();
    });
  }

  /* ---------------------------------------------------------
     Delete Confirmation Modal
     --------------------------------------------------------- */
  const modal = document.querySelector('[data-delete-modal]');
  if (modal) {
    const modalForm = modal.querySelector('[data-delete-form]');
    const modalName = modal.querySelector('[data-delete-name]');
    const cancelBtn = modal.querySelector('[data-modal-cancel]');
    let lastFocused = null;

    const openModal = function (actionUrl, movieName, triggerEl) {
      lastFocused = triggerEl || document.activeElement;
      modalForm.setAttribute('action', actionUrl);
      modalName.textContent = movieName;
      modal.classList.add('is-open');
      modal.setAttribute('aria-hidden', 'false');
      if (cancelBtn) cancelBtn.focus();
    };

    const closeModal = function () {
      modal.classList.remove('is-open');
      modal.setAttribute('aria-hidden', 'true');
      if (lastFocused && typeof lastFocused.focus === 'function') {
        lastFocused.focus();
      }
    };

    document.querySelectorAll('[data-delete-trigger]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        openModal(
          btn.getAttribute('data-delete-url'),
          btn.getAttribute('data-delete-title'),
          btn
        );
      });
    });

    if (cancelBtn) cancelBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && modal.classList.contains('is-open')) closeModal();
    });
  }

  /* ---------------------------------------------------------
     Add / Edit Movie: Interactive Rating Picker & Live Poster Preview
     --------------------------------------------------------- */
  const movieForm = document.querySelector('[data-movie-form]');
  if (movieForm) {
    const nameInput = movieForm.querySelector('#id_moviename');
    const dateInput = movieForm.querySelector('#id_rdate');
    const genreInput = movieForm.querySelector('#id_genre');
    const langInput = movieForm.querySelector('#id_language');
    const ratingInput = movieForm.querySelector('#id_rating');
    const posterInput = movieForm.querySelector('#id_poster_url');
    const ratingChips = movieForm.querySelectorAll('[data-rating-chip]');

    const previewTitle = document.querySelector('[data-preview-title]');
    const previewFallbackTitle = document.querySelector('[data-preview-fallback-title]');
    const previewFallbackSub = document.querySelector('[data-preview-fallback-sub]');
    const previewMonogram = document.querySelector('[data-preview-monogram]');
    const previewMeta = document.querySelector('[data-preview-meta]');
    const previewScore = document.querySelector('[data-preview-score]');
    const previewImg = document.querySelector('[data-preview-img]');
    const previewFallback = document.querySelector('[data-preview-fallback]');

    const syncRatingPicker = function (value) {
      const num = parseInt(value, 10);
      ratingChips.forEach(function (chip) {
        const chipVal = parseInt(chip.getAttribute('data-rating-chip'), 10);
        const isSelected = !Number.isNaN(num) && chipVal === num;
        const isInRange = !Number.isNaN(num) && chipVal < num;
        chip.classList.toggle('is-selected', isSelected);
        chip.classList.toggle('is-in-range', isInRange);
        chip.setAttribute('aria-pressed', String(isSelected));
      });
    };

    const updatePreview = function () {
      const title = nameInput && nameInput.value.trim() ? nameInput.value.trim() : 'Movie Title';
      const year = dateInput && dateInput.value ? dateInput.value.slice(0, 4) : 'Year';
      const genre = genreInput && genreInput.value ? genreInput.value : '';
      const lang = langInput && langInput.value.trim() ? langInput.value.trim() : '';
      const rawRating = ratingInput ? parseInt(ratingInput.value, 10) : NaN;
      const rating = !Number.isNaN(rawRating) ? Math.max(1, Math.min(10, rawRating)) : 0;
      const metaParts = [year];
      if (genre) metaParts.push(genre);
      if (lang) metaParts.push(lang);

      if (previewTitle) previewTitle.textContent = title;
      if (previewFallbackTitle) previewFallbackTitle.textContent = title;
      if (previewFallbackSub) previewFallbackSub.textContent = metaParts.join(' · ');
      if (previewMonogram) previewMonogram.textContent = title.charAt(0).toUpperCase();
      if (previewMeta) previewMeta.textContent = metaParts.join(' · ');
      if (previewScore) previewScore.textContent = rating ? rating + '/10' : '—';

      const url = posterInput ? posterInput.value.trim() : '';
      if (previewImg && previewFallback) {
        if (url && (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('/static/'))) {
          previewImg.src = url;
          previewImg.style.display = 'block';
          previewFallback.style.display = 'none';
        } else {
          previewImg.removeAttribute('src');
          previewImg.style.display = 'none';
          previewFallback.style.display = 'flex';
        }
      }

      syncRatingPicker(ratingInput ? ratingInput.value : '');
    };

    if (previewImg && previewFallback) {
      previewImg.addEventListener('error', function () {
        previewImg.style.display = 'none';
        previewFallback.style.display = 'flex';
      });
    }

    ratingChips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        if (!ratingInput) return;
        ratingInput.value = chip.getAttribute('data-rating-chip');
        updatePreview();
      });
    });

    [nameInput, dateInput, genreInput, langInput, ratingInput, posterInput].forEach(function (input) {
      if (input) {
        input.addEventListener('input', updatePreview);
        input.addEventListener('change', updatePreview);
      }
    });

    updatePreview();
  }
})();
