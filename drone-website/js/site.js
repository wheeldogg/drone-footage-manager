/* ==========================================================================
   Kerry Aerial — site behaviour
   Progressive enhancement only: every page works with JavaScript disabled.
   ========================================================================== */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }

  /* ------------------------------------------------------------------ *
   * 1. Mobile navigation
   * ------------------------------------------------------------------ */
  function initNav() {
    var toggle = $(".nav-toggle");
    var nav = $("#primary-nav");
    if (!toggle || !nav) return;

    var desktop = window.matchMedia("(min-width: 62.0625rem)");

    function open() {
      nav.hidden = false;
      toggle.setAttribute("aria-expanded", "true");
      toggle.querySelector(".nav-toggle__label").textContent = "Close";
    }
    function close(refocus) {
      if (!desktop.matches) nav.hidden = true;
      toggle.setAttribute("aria-expanded", "false");
      toggle.querySelector(".nav-toggle__label").textContent = "Menu";
      if (refocus) toggle.focus();
    }
    function sync() {
      if (desktop.matches) {
        nav.hidden = false;
        toggle.setAttribute("aria-expanded", "false");
      } else if (toggle.getAttribute("aria-expanded") !== "true") {
        nav.hidden = true;
      }
    }

    toggle.addEventListener("click", function () {
      toggle.getAttribute("aria-expanded") === "true" ? close(false) : open();
    });

    nav.addEventListener("click", function (e) {
      if (e.target.closest("a") && !desktop.matches) close(false);
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") close(true);
    });

    document.addEventListener("click", function (e) {
      if (desktop.matches || toggle.getAttribute("aria-expanded") !== "true") return;
      if (!nav.contains(e.target) && !toggle.contains(e.target)) close(false);
    });

    if (desktop.addEventListener) desktop.addEventListener("change", sync);
    else desktop.addListener(sync);
    sync();
  }

  /* ------------------------------------------------------------------ *
   * 2. Portfolio filters
   * ------------------------------------------------------------------ */
  function initFilters() {
    var bar = $("[data-filters]");
    if (!bar) return;
    var shots = $$("[data-shot]");
    var count = $("[data-filter-count]");

    bar.addEventListener("click", function (e) {
      var btn = e.target.closest(".filter");
      if (!btn) return;
      var want = btn.dataset.filter;

      $$(".filter", bar).forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === btn));
      });

      var shown = 0;
      shots.forEach(function (shot) {
        var match = want === "all" || (shot.dataset.tags || "").split(" ").indexOf(want) !== -1;
        shot.hidden = !match;
        if (match) shown++;
      });

      if (count) {
        count.textContent = shown === shots.length
          ? "Showing all " + shown + " frames"
          : "Showing " + shown + " of " + shots.length + " frames";
      }
    });
  }

  /* ------------------------------------------------------------------ *
   * 3. Lightbox
   * ------------------------------------------------------------------ */
  function initLightbox() {
    var box = $("#lightbox");
    if (!box) return;

    var img = $("[data-lb-image]", box);
    var title = $("[data-lb-title]", box);
    var meta = $("[data-lb-meta]", box);
    var live = $("[data-lb-live]", box);
    var lastFocus = null;
    var index = -1;

    function visibleShots() { return $$("[data-shot]").filter(function (s) { return !s.hidden; }); }

    function render(i) {
      var shots = visibleShots();
      if (!shots.length) return;
      index = (i + shots.length) % shots.length;
      var shot = shots[index];
      var full = shot.dataset.full;
      var thumb = $("img", shot);

      img.src = full;
      img.alt = thumb ? thumb.alt : "";
      title.textContent = shot.dataset.title || "";
      meta.textContent = shot.dataset.meta || "";
      if (live) live.textContent = "Image " + (index + 1) + " of " + shots.length + ": " + (shot.dataset.title || "");
    }

    function open(shot) {
      lastFocus = document.activeElement;
      var shots = visibleShots();
      render(shots.indexOf(shot));
      box.hidden = false;
      document.body.style.overflow = "hidden";
      $("[data-lb-close]", box).focus();
    }

    function close() {
      box.hidden = true;
      document.body.style.overflow = "";
      img.removeAttribute("src");
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    document.addEventListener("click", function (e) {
      var shot = e.target.closest("[data-shot]");
      if (shot && shot.dataset.full) { e.preventDefault(); open(shot); return; }

      if (e.target.closest("[data-lb-close]")) return close();
      if (e.target.closest("[data-lb-prev]")) return render(index - 1);
      if (e.target.closest("[data-lb-next]")) return render(index + 1);
      if (e.target === box || e.target.classList.contains("lightbox__stage")) return close();
    });

    document.addEventListener("keydown", function (e) {
      if (box.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); render(index - 1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); render(index + 1); }
      else if (e.key === "Tab") {
        // Trap focus inside the dialog.
        var items = $$(FOCUSABLE, box).filter(function (el) { return el.offsetParent !== null; });
        if (!items.length) return;
        var first = items[0], last = items[items.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }

  /* ------------------------------------------------------------------ *
   * 4. Enquiry form
   * ------------------------------------------------------------------ */
  var ENDPOINT_PLACEHOLDER = "REPLACE_WITH_FORM_ENDPOINT";

  function initForm() {
    var form = $("#enquiry-form");
    if (!form) return;

    var status = $("[data-form-status]", form);
    var submit = $("[data-submit]", form);
    var date = $("#preferred-date", form);

    if (date) date.min = new Date().toISOString().split("T")[0];

    function setError(field, message) {
      var wrap = field.closest(".field");
      if (!wrap) return;
      var slot = $(".field__error", wrap);
      wrap.dataset.invalid = message ? "true" : "false";
      field.setAttribute("aria-invalid", message ? "true" : "false");
      if (slot) slot.textContent = message || "";
    }

    function validate() {
      var ok = true, firstBad = null;
      $$("input, select, textarea", form).forEach(function (field) {
        if (field.type === "hidden" || field.name === "_gotcha") return;
        var message = "";
        if (!field.checkValidity()) {
          if (field.validity.valueMissing) {
            message = field.type === "checkbox" ? "Please tick this box to continue." : "This field is required.";
          } else if (field.validity.typeMismatch) {
            message = field.type === "email" ? "Enter a valid email address." : "Check the format of this value.";
          } else {
            message = field.validationMessage;
          }
          ok = false;
          if (!firstBad) firstBad = field;
        }
        setError(field, message);
      });
      if (firstBad) firstBad.focus();
      return ok;
    }

    $$("input, select, textarea", form).forEach(function (field) {
      field.addEventListener("blur", function () {
        if (field.closest(".field") && field.closest(".field").dataset.invalid === "true") {
          setError(field, field.checkValidity() ? "" : field.validationMessage);
        }
      });
    });

    form.addEventListener("submit", function (e) {
      var endpoint = form.getAttribute("action") || "";
      var configured = endpoint && endpoint.indexOf(ENDPOINT_PLACEHOLDER) === -1;

      if (!validate()) { e.preventDefault(); return; }

      if (!configured) {
        e.preventDefault();
        status.dataset.tone = "info";
        status.textContent =
          "This form is not connected to a form service yet. See SETUP.md — set the form action to your Formspree, Netlify Forms or Web3Forms endpoint.";
        status.focus && status.focus();
        return;
      }

      // Endpoint configured: submit over fetch so the visitor stays on the page.
      // If fetch is unavailable the browser performs the normal POST instead.
      if (!window.fetch) return;

      e.preventDefault();
      submit.disabled = true;
      submit.dataset.label = submit.textContent;
      submit.textContent = "Sending…";
      status.dataset.tone = "info";
      status.textContent = "Sending your enquiry…";

      fetch(endpoint, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" }
      })
        .then(function (res) {
          if (!res.ok) throw new Error("Request failed with status " + res.status);
          form.reset();
          status.dataset.tone = "ok";
          status.textContent = "Thanks — your enquiry is in. You'll get a reply within one working day.";
        })
        .catch(function () {
          status.dataset.tone = "error";
          status.textContent = "Sorry, that didn't send. Please email instead and I'll pick it up.";
        })
        .then(function () {
          submit.disabled = false;
          submit.textContent = submit.dataset.label || "Send enquiry";
        });
    });
  }

  /* ------------------------------------------------------------------ *
   * 5. Reveal on scroll
   * ------------------------------------------------------------------ */
  function initReveal() {
    var items = $$(".reveal");
    if (!items.length) return;
    if (reduceMotion || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-visible"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ------------------------------------------------------------------ *
   * 6. Setup guard
   * Surfaces unreplaced placeholders so real contact details are never
   * published by accident. Localhost/file:// only — invisible in production.
   * ------------------------------------------------------------------ */
  function initSetupGuard() {
    var host = location.hostname;
    var isLocal = host === "localhost" || host === "127.0.0.1" || host === "" || host.indexOf(".local") !== -1;
    if (!isLocal) return;

    var pending = [];
    $$("[data-setup]").forEach(function (el) {
      if (pending.indexOf(el.dataset.setup) === -1) pending.push(el.dataset.setup);
    });
    var form = $("#enquiry-form");
    if (form && (form.getAttribute("action") || "").indexOf(ENDPOINT_PLACEHOLDER) !== -1) {
      pending.push("form endpoint");
    }
    if (!pending.length) return;

    var bar = document.createElement("div");
    bar.className = "setup-banner";
    bar.setAttribute("role", "status");
    bar.innerHTML =
      '<div class="container"><strong>Setup incomplete</strong> — placeholder values still on this page: ' +
      pending.map(function (p) { return "<code>" + p + "</code>"; }).join(", ") +
      '. See <code>SETUP.md</code>. <span class="muted">(This notice only appears on localhost.)</span></div>';
    document.body.insertBefore(bar, document.body.firstChild);
  }

  /* ------------------------------------------------------------------ *
   * 7. Small niceties
   * ------------------------------------------------------------------ */
  function initMisc() {
    $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
  }

  function boot() {
    initNav();
    initFilters();
    initLightbox();
    initForm();
    initReveal();
    initMisc();
    initSetupGuard();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
