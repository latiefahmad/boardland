(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  /* ---------- Tab detail skin ---------- */

  const detailTabs = $$("[data-tab]");
  const panels = $$("[data-panel]");

  const activateDetail = (id, focus = false) => {
    detailTabs.forEach((tab) => {
      const active = tab.dataset.tab === id;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      if (active && focus) tab.focus();
    });
    panels.forEach((panel) => {
      const active = panel.dataset.panel === id;
      panel.hidden = !active;
    });
  };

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
    const hash = window.location.hash;
    const fromHash = hash.startsWith("#detail-") ? hash.replace("#detail-", "") : null;
    if (fromHash && panels.some((panel) => panel.dataset.panel === fromHash)) {
      activateDetail(fromHash);
    } else {
      activateDetail(firstTab);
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
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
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
