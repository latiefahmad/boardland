(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---------- Tab detail skin ---------- */

  const detailTabs = $$("[data-tab]");
  const panels = $$("[data-panel]");
  const tabsList = $("[data-tabs]");
  const tabsShell = tabsList ? tabsList.closest("[data-tabs-shell]") : null;
  const tabsPrev = tabsShell ? $("[data-tabs-prev]", tabsShell) : null;
  const tabsNext = tabsShell ? $("[data-tabs-next]", tabsShell) : null;

  const syncTabsScroll = () => {
    if (!tabsList || !tabsShell) return;
    const max = tabsList.scrollWidth - tabsList.clientWidth;
    const overflow = max > 4;
    const canPrev = overflow && tabsList.scrollLeft > 2;
    const canNext = overflow && tabsList.scrollLeft < max - 2;
    tabsShell.classList.toggle("is-scrollable", overflow);
    tabsShell.classList.toggle("can-prev", canPrev);
    tabsShell.classList.toggle("can-next", canNext);

    const hideArrow = (button, hide) => {
      if (!button) return;
      if (hide && document.activeElement === button) {
        const activeTab = detailTabs.find(
          (tab) => tab.getAttribute("aria-selected") === "true"
        );
        if (activeTab) activeTab.focus({ preventScroll: true });
      }
      button.hidden = hide;
    };
    hideArrow(tabsPrev, !canPrev);
    hideArrow(tabsNext, !canNext);
  };

  const ensureTabVisible = (tab, behavior = "smooth") => {
    if (!tabsList || !tab) return;
    const list = tabsList.getBoundingClientRect();
    const rect = tab.getBoundingClientRect();
    const edge = 48;
    let delta = 0;
    if (rect.left < list.left + 10) {
      delta = rect.left - list.left - 10;
    } else if (rect.right > list.right - edge) {
      delta = rect.right - list.right + edge;
    }
    if (Math.abs(delta) > 1) {
      tabsList.scrollBy({
        left: delta,
        behavior: reduceMotion.matches ? "auto" : behavior,
      });
    }
  };

  const activateDetail = (id, focus = false, behavior = "smooth") => {
    let activeTab = null;
    detailTabs.forEach((tab) => {
      const active = tab.dataset.tab === id;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      if (active) {
        activeTab = tab;
        if (focus) tab.focus();
      }
    });
    panels.forEach((panel) => {
      const active = panel.dataset.panel === id;
      panel.hidden = !active;
    });
    if (activeTab) ensureTabVisible(activeTab, behavior);
    syncTabsScroll();
  };

  if (tabsList && tabsShell) {
    syncTabsScroll();

    if (tabsPrev) {
      tabsPrev.addEventListener("click", () => {
        tabsList.scrollBy({
          left: -Math.max(180, tabsList.clientWidth * 0.6),
          behavior: reduceMotion.matches ? "auto" : "smooth",
        });
      });
    }
    if (tabsNext) {
      tabsNext.addEventListener("click", () => {
        tabsList.scrollBy({
          left: Math.max(180, tabsList.clientWidth * 0.6),
          behavior: reduceMotion.matches ? "auto" : "smooth",
        });
      });
    }

    tabsList.addEventListener("scroll", syncTabsScroll, { passive: true });
    window.addEventListener("load", syncTabsScroll);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(syncTabsScroll);
    }

    let resizeTabsFrame = 0;
    window.addEventListener("resize", () => {
      if (resizeTabsFrame) return;
      resizeTabsFrame = window.requestAnimationFrame(() => {
        resizeTabsFrame = 0;
        syncTabsScroll();
        const activeTab = detailTabs.find(
          (tab) => tab.getAttribute("aria-selected") === "true"
        );
        if (activeTab) ensureTabVisible(activeTab, "auto");
      });
    });

    let dragPointer = null;
    let dragStartX = 0;
    let dragStartScroll = 0;
    let dragMoved = false;
    let suppressTabClickUntil = 0;

    tabsList.addEventListener("pointerdown", (event) => {
      if (event.pointerType !== "mouse" || event.button !== 0) return;
      dragPointer = event.pointerId;
      dragStartX = event.clientX;
      dragStartScroll = tabsList.scrollLeft;
      dragMoved = false;
    });

    tabsList.addEventListener("pointermove", (event) => {
      if (event.pointerId !== dragPointer) return;
      const delta = event.clientX - dragStartX;
      if (!dragMoved && Math.abs(delta) > 5) {
        dragMoved = true;
        tabsList.classList.add("is-dragging");
        try {
          tabsList.setPointerCapture(dragPointer);
        } catch (_) {
          // Pointer sintetis atau sudah lepas tidak bisa dikunci.
        }
      }
      if (dragMoved) {
        event.preventDefault();
        tabsList.scrollLeft = dragStartScroll - delta;
      }
    });

    const endTabsDrag = (event) => {
      if (event.pointerId !== dragPointer) return;
      if (dragMoved) {
        suppressTabClickUntil = performance.now() + 250;
        if (tabsList.hasPointerCapture(dragPointer)) {
          tabsList.releasePointerCapture(dragPointer);
        }
      }
      dragPointer = null;
      tabsList.classList.remove("is-dragging");
    };

    tabsList.addEventListener("pointerup", endTabsDrag);
    tabsList.addEventListener("pointercancel", endTabsDrag);
    tabsList.addEventListener(
      "click",
      (event) => {
        if (performance.now() < suppressTabClickUntil) {
          event.preventDefault();
          event.stopPropagation();
        }
      },
      true
    );
  }

  if (detailTabs.length) {
    detailTabs.forEach((tab) => {
      tab.addEventListener("click", () => activateDetail(tab.dataset.tab));
      tab.addEventListener("keydown", (event) => {
        const index = detailTabs.indexOf(tab);
        let next = null;
        if (event.key === "ArrowRight") next = (index + 1) % detailTabs.length;
        if (event.key === "ArrowLeft") next = (index - 1 + detailTabs.length) % detailTabs.length;
        if (event.key === "Home") next = 0;
        if (event.key === "End") next = detailTabs.length - 1;
        if (next !== null) {
          event.preventDefault();
          activateDetail(detailTabs[next].dataset.tab, true);
        }
      });
    });

    // Tanpa JavaScript semua panel terlihat. Setelah JavaScript aktif,
    // sembunyikan panel lain dan tampilkan tab yang cocok dengan hash.
    const firstTab = detailTabs[0].dataset.tab;
    const heroLink = $(".preview__card[data-tab-link]");
    const initialTab = heroLink ? heroLink.dataset.tabLink : firstTab;
    const hash = window.location.hash;
    const fromHash = hash.startsWith("#detail-") ? hash.replace("#detail-", "") : null;
    if (fromHash && panels.some((panel) => panel.dataset.panel === fromHash)) {
      activateDetail(fromHash, false, "auto");
    } else {
      activateDetail(initialTab, false, "auto");
    }

    $$("[data-tab-link]").forEach((link) => {
      link.addEventListener("click", () => {
        const id = link.dataset.tabLink;
        if (id) activateDetail(id);
      });
    });

    window.addEventListener("hashchange", () => {
      const nextHash = window.location.hash;
      if (nextHash.startsWith("#detail-")) {
        const id = nextHash.replace("#detail-", "");
        if (panels.some((panel) => panel.dataset.panel === id)) activateDetail(id);
      }
    });
  }

  /* ---------- Pratinjau penuh gambar detail ---------- */

  const lightbox = $("#lightbox");
  if (lightbox && typeof lightbox.showModal === "function") {
    const lightboxImg = $(".lightbox__img", lightbox);
    const lightboxCaption = $(".lightbox__caption", lightbox);
    const lightboxClose = $("[data-lightbox-close]", lightbox);
    const root = document.documentElement;
    let lastTrigger = null;

    const closeLightbox = () => {
      if (lightbox.open) lightbox.close();
    };

    $$("[data-lightbox]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        const src = trigger.dataset.lightboxSrc;
        if (!src) return;
        lastTrigger = trigger;
        lightboxImg.src = src;
        lightboxImg.alt = trigger.dataset.lightboxAlt || "";
        lightboxCaption.textContent = trigger.dataset.lightboxCaption || "";
        root.style.setProperty("--scroll-gutter", `${window.innerWidth - root.clientWidth}px`);
        root.classList.add("lightbox-open");
        lightbox.showModal();
      });
    });

    if (lightboxClose) {
      lightboxClose.addEventListener("click", closeLightbox);
    }

    lightbox.addEventListener("click", (event) => {
      if (event.target === lightbox) closeLightbox();
    });

    lightbox.addEventListener("close", () => {
      root.classList.remove("lightbox-open");
      root.style.removeProperty("--scroll-gutter");
      if (lastTrigger) {
        lastTrigger.focus({ preventScroll: true });
        lastTrigger = null;
      }
    });
  }

  /* ---------- Menu seluler ---------- */

  const mobileMenu = $(".nav-mobile");
  if (mobileMenu) {
    mobileMenu.addEventListener("click", (event) => {
      if (event.target.closest("a")) mobileMenu.open = false;
    });
    document.addEventListener("click", (event) => {
      if (mobileMenu.open && !mobileMenu.contains(event.target)) mobileMenu.open = false;
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && mobileMenu.open) {
        mobileMenu.open = false;
        const summary = $("summary", mobileMenu);
        if (summary) summary.focus();
      }
    });
    window.addEventListener("resize", () => {
      if (window.innerWidth > 900) mobileMenu.open = false;
    });
  }

  /* ---------- Kembali ke atas dan dukungan ---------- */

  const toTop = $("[data-to-top]");
  const saweria = $("[data-saweria]");
  if (toTop || saweria) {
    let ticking = false;

    const syncFloating = () => {
      const visible = window.scrollY > 600;
      if (toTop) {
        toTop.classList.toggle("is-visible", visible);
        toTop.tabIndex = visible ? 0 : -1;
      }
      if (saweria) {
        saweria.classList.toggle("is-shifted", visible);
      }
      ticking = false;
    };

    syncFloating();
    window.addEventListener(
      "scroll",
      () => {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(syncFloating);
        }
      },
      { passive: true }
    );

    if (toTop) {
      toTop.addEventListener("click", () => {
        window.scrollTo({
          top: 0,
          behavior: reduceMotion.matches ? "auto" : "smooth",
        });
      });
    }
  }

  /* ---------- Salin checksum ---------- */

  const toast = $(".copy-toast");
  let toastTimer = null;

  const showToast = (message) => {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      toast.classList.remove("is-visible");
    }, 1900);
  };

  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_) {
      ok = false;
    }
    document.body.removeChild(area);
    return ok;
  };

  $$("[data-copy]").forEach((button) => {
    button.addEventListener("click", async () => {
      const text = button.dataset.copy || "";
      try {
        const ok = await copyText(text);
        showToast(ok ? "SHA-256 disalin." : "Gagal menyalin. Pilih teksnya manual.");
      } catch (_) {
        showToast("Gagal menyalin. Pilih teksnya manual.");
      }
    });
  });
})();
