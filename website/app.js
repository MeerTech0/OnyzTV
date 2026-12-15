(function () {
  const cfg = window.ONYZ_CONFIG;

  const ICONS = {
    windows: `<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M3 5.55 10.35 4.5v7.1H3V5.55zm0 12.9 7.35 1.05v-7.05H3v6zm8.25 1.18L21 21v-8.55h-9.75v7.18zm0-15.26v7.23H21V3l-9.75 1.37z"/></svg>`,
    android: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="10" width="14" height="9" rx="2"/><path d="M8 10V8a4 4 0 0 1 8 0v2"/><path d="m7 4 1.5 2"/><path d="m17 4-1.5 2"/><circle cx="10" cy="8" r=".7" fill="currentColor"/><circle cx="14" cy="8" r=".7" fill="currentColor"/></svg>`,
    "android-tv": `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="14" rx="2.5"/><path d="M8 21h8"/><path d="M12 18v3"/></svg>`,
    macos: `<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M15.96 6.32c.67-.81 1.12-1.94 1-3.07-.96.04-2.13.64-2.82 1.45-.61.7-.115 1.85-1.01 2.96 1.07.08 2.16-.54 2.83-1.34z"/></svg>`,
    linux: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="m7 10 3 2-3 2"/><path d="M13 14h4"/></svg>`,
    ios: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/></svg>`
  };

  // Signature Waveform 29-Bar Visualizer
  const wfWrap = document.getElementById("waveform-bars");
  if (wfWrap) {
    const heights = [38, 62, 46, 76, 52, 92, 34, 98, 54, 68, 86, 44, 72, 90, 56, 82, 42, 70, 96, 36, 90, 50, 74, 48, 64, 40];
    wfWrap.innerHTML = heights.map((h, i) => {
      const dur = (2.1 + (i % 5) * 0.35).toFixed(2);
      const delay = ((i * 0.11) % 1.8).toFixed(2);
      return `<span class="wf-bar" style="--h:${h}%;--dur:${dur}s;--delay:-${delay}s"></span>`;
    }).join("");
  }

  function detectOS() {
    const ua = navigator.userAgent || "";
    const plat = (navigator.platform || "").toLowerCase();
    if (/android/i.test(ua)) {
      if (/tv|aft|shield|bravia|google tv/i.test(ua)) return "android-tv";
      return "android";
    }
    if (/iphone|ipad|ipod/i.test(ua) || (plat === "macintel" && navigator.maxTouchPoints > 1)) return "ios";
    if (/win/i.test(plat) || /windows/i.test(ua)) return "windows";
    if (/mac/i.test(plat) || /macintosh/i.test(ua)) return "macos";
    if (/linux/i.test(plat) || /linux/i.test(ua)) return "linux";
    return "windows";
  }

  const detectedId = detectOS();
  const detectedPlatform = cfg.platforms.find((p) => p.id === detectedId) || cfg.platforms[0];

  const heroBtn = document.getElementById("hero-download-btn");
  const finaleBtn = document.getElementById("finale-download-btn");
  const heroMeta = document.getElementById("hero-meta");
  const releasesLink = document.getElementById("all-releases-link");
  const footerGithub = document.getElementById("footer-github");

  function configureDownloadCta(button, platform) {
    if (!button) return;
    const label = button.querySelector("#hero-download-text") || button;
    if (platform.comingSoon) {
      // Keep the CTA useful without sending visitors to a release asset that does not exist.
      button.href = "#downloads";
      button.classList.add("coming-soon-cta");
      label.textContent = `${platform.name} — Coming Soon`;
      return;
    }
    button.href = `${cfg.releasesBase}/${platform.primaryFile}`;
    button.classList.remove("coming-soon-cta");
    label.textContent = `Download for ${platform.name}`;
  }

  if (heroBtn) configureDownloadCta(heroBtn, detectedPlatform);
  if (finaleBtn) configureDownloadCta(finaleBtn, detectedPlatform);
  if (heroMeta) {
    heroMeta.innerHTML = detectedPlatform.comingSoon
      ? `<strong>${detectedPlatform.name} release coming soon</strong> · Free &amp; Open Source (${cfg.license}) · <strong>Created by ${cfg.studioName}</strong>`
      : `Version <strong>v${cfg.version}</strong> · ${detectedPlatform.primaryLabel} · Free &amp; Open Source (${cfg.license}) · <strong>Created by ${cfg.studioName}</strong>`;
  }
  if (releasesLink) releasesLink.href = cfg.releasesPage;
  if (footerGithub) footerGithub.href = cfg.repoUrl;

  // Render Waveform 3x2 Downloads Grid
  const grid = document.getElementById("download-grid");
  let activeFilter = "all";

  function renderGrid() {
    if (!grid) return;
    const list = activeFilter === "all"
      ? cfg.platforms
      : cfg.platforms.filter((p) => p.category === activeFilter);

    grid.innerHTML = list.map((p) => {
      const isDetected = p.id === detectedId;
      const badgeText = isDetected
        ? (p.comingSoon ? "Your Device · Coming Soon" : "Your Device")
        : p.badge;
      const dlHtml = p.comingSoon
        ? `<div class="coming-soon-note" role="status">Coming Soon</div>`
        : p.downloads.map((d) => `
          <a class="dl-btn ${d.primary ? "primary" : ""}" href="${cfg.releasesBase}/${d.file}" rel="noopener">
            <span class="dl-btn-info">
              <span class="dl-btn-title">${d.label}</span>
              <span class="dl-btn-sub">${d.arch} · ${d.file}</span>
            </span>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/></svg>
          </a>
        `).join("");

      return `
        <article class="platform-card ${isDetected ? "detected" : ""}">
          <div class="platform-cover">
            <div class="pc-top">
              <div class="pc-icon">${ICONS[p.id] || ""}</div>
              <span class="pc-badge">${badgeText}</span>
            </div>
            <div class="pc-title-row">
              <div>
                <h3>${p.name}</h3>
                <div class="pc-minos">${p.minOs}</div>
              </div>
              <img src="/assets/panther-512.png" alt="" class="pc-panther" />
            </div>
          </div>
          <div class="platform-body">
            <p class="platform-desc">${p.summary}</p>
            <div class="dl-list">${dlHtml}</div>
            ${p.comingSoon ? "" : `<button class="guide-trigger" type="button" data-guide="${p.id}">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>
              First-time install guide
            </button>`}
          </div>
        </article>
      `;
    }).join("");

    grid.querySelectorAll("[data-guide]").forEach((btn) => {
      btn.addEventListener("click", () => openGuide(btn.getAttribute("data-guide")));
    });
  }

  document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeFilter = btn.getAttribute("data-filter");
      renderGrid();
    });
  });

  // Waveform Accordion FAQ
  document.querySelectorAll(".faq-q").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.parentElement;
      const body = item.querySelector(".faq-a");
      const wasOpen = item.classList.contains("open");
      document.querySelectorAll(".faq-item.open").forEach((el) => {
        el.classList.remove("open");
        el.querySelector(".faq-a").style.maxHeight = null;
      });
      if (!wasOpen) {
        item.classList.add("open");
        body.style.maxHeight = body.scrollHeight + "px";
      }
    });
  });

  // Install Guide Modal
  const backdrop = document.getElementById("guide-modal");
  const modalTitle = document.getElementById("modal-title");
  const modalSteps = document.getElementById("modal-steps");
  const modalCmdWrap = document.getElementById("modal-cmd-wrap");
  const modalCmd = document.getElementById("modal-cmd");
  const modalCopy = document.getElementById("modal-copy");
  const modalDl = document.getElementById("modal-dl");
  const modalClose = document.getElementById("modal-close");

  function openGuide(platformId) {
    const p = cfg.platforms.find((x) => x.id === platformId);
    if (!p || !backdrop) return;
    modalTitle.textContent = `Install OnyzTV on ${p.name}`;
    modalSteps.innerHTML = p.guide.map((step, i) => `
      <li><span class="step-num">${i + 1}</span><span>${step}</span></li>
    `).join("");

    if (p.command) {
      modalCmdWrap.style.display = "flex";
      modalCmd.textContent = p.command;
      modalCopy.textContent = "Copy";
    } else {
      modalCmdWrap.style.display = "none";
    }

    modalDl.href = `${cfg.releasesBase}/${p.primaryFile}`;
    modalDl.textContent = `Download ${p.primaryFile}`;
    backdrop.classList.add("open");
  }

  function closeGuide() {
    if (backdrop) backdrop.classList.remove("open");
  }

  if (modalClose) modalClose.addEventListener("click", closeGuide);
  if (backdrop) {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeGuide();
    });
  }
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeGuide();
  });

  if (modalCopy) {
    modalCopy.addEventListener("click", () => {
      navigator.clipboard.writeText(modalCmd.textContent).then(() => {
        modalCopy.textContent = "Copied!";
        setTimeout(() => (modalCopy.textContent = "Copy"), 1800);
      });
    });
  }

  renderGrid();
})();
