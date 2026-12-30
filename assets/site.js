"use strict";

document.documentElement.classList.add("js");

const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#site-navigation");

if (menuButton && navigation) {
  menuButton.hidden = false;
  const compactNavigation = window.matchMedia("(max-width: 800px), (max-width: 1000px) and (max-height: 520px), (max-width: 1000px) and (pointer: coarse)");

  function closeMenu(restoreFocus = false) {
    navigation.removeAttribute("data-open");
    menuButton.setAttribute("aria-expanded", "false");
    if (restoreFocus) menuButton.focus();
  }

  menuButton.addEventListener("click", () => {
    if (navigation.dataset.open === "true") {
      closeMenu();
    } else {
      navigation.dataset.open = "true";
      navigation.scrollTop = 0;
      menuButton.setAttribute("aria-expanded", "true");
    }
  });

  navigation.querySelectorAll("a").forEach((item) => {
    item.addEventListener("click", () => closeMenu());
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && navigation.dataset.open === "true") closeMenu(true);
  });

  document.addEventListener("click", (event) => {
    if (navigation.dataset.open === "true" && !navigation.contains(event.target) && !menuButton.contains(event.target)) {
      closeMenu();
    }
  });

  const resetOnLayoutChange = () => closeMenu();
  if (compactNavigation.addEventListener) compactNavigation.addEventListener("change", resetOnLayoutChange);
  else compactNavigation.addListener(resetOnLayoutChange);
}

const evidence = {
  usable: {
    baseline: 1.67,
    hardened: 100,
    description: "59 of 60 hardened responses degraded gracefully. One retained full quality. Baseline returned one usable response.",
  },
  full: {
    baseline: 1.67,
    hardened: 1.67,
    description: "Both variants returned one full-quality response during the outage. Graceful degradation preserved usability, while full-quality service still failed its objective.",
  },
};

document.querySelectorAll("[data-evidence-widget]").forEach((widget) => {
  const buttons = widget.querySelectorAll("[data-evidence-mode]");
  const baselineValue = widget.querySelector("[data-baseline-value]");
  const hardenedValue = widget.querySelector("[data-hardened-value]");
  const baselineBar = widget.querySelector("[data-baseline-bar]");
  const hardenedBar = widget.querySelector("[data-hardened-bar]");
  const description = widget.querySelector("[data-evidence-description]");

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const result = evidence[button.dataset.evidenceMode];
      if (!result) return;
      buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
      baselineValue.textContent = `${result.baseline}%`;
      hardenedValue.textContent = `${result.hardened}%`;
      baselineBar.style.setProperty("--value", `${result.baseline}%`);
      hardenedBar.style.setProperty("--value", `${result.hardened}%`);
      description.textContent = result.description;
    });
  });
});

const gateScenarios = {
  healthy: {
    decision: "PROMOTE",
    exitCode: 0,
    style: "promote",
    description: "Complete observation windows meet the policy. The orchestrator may advance one rollout step.",
  },
  regression: {
    decision: "REJECT",
    exitCode: 2,
    style: "reject",
    description: "A trustworthy canary observation breaches an absolute or relative limit. The rollout stops and the orchestrator follows its reviewed abort procedure.",
  },
  missing: {
    decision: "HOLD",
    exitCode: 3,
    style: "hold",
    description: "Telemetry is missing, stale, or insufficient. Promotion waits until a complete and trustworthy analysis is available.",
  },
};

document.querySelectorAll("[data-gate-widget]").forEach((widget) => {
  const buttons = widget.querySelectorAll("[data-gate-mode]");
  const decision = widget.querySelector("[data-gate-decision]");
  const exitCode = widget.querySelector("[data-gate-exit]");
  const description = widget.querySelector("[data-gate-description]");

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const scenario = gateScenarios[button.dataset.gateMode];
      if (!scenario) return;
      buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
      decision.className = `decision decision--${scenario.style}`;
      decision.textContent = scenario.decision;
      exitCode.textContent = `Exit code ${scenario.exitCode}`;
      description.textContent = scenario.description;
    });
  });
});

const projectLibrary = document.querySelector("[data-project-library]");

if (projectLibrary) {
  const controls = document.querySelector("[data-project-controls]");
  const search = controls.querySelector("[data-project-search]");
  const filters = [...controls.querySelectorAll("[data-project-filter]")];
  const cards = [...projectLibrary.querySelectorAll("[data-project-card]")];
  const count = document.querySelector("[data-project-count]");
  const empty = document.querySelector("[data-project-empty]");
  const reset = empty.querySelector("[data-project-reset]");
  let category = "all";
  controls.hidden = false;

  function filterProjects() {
    const query = search.value.trim().toLowerCase();
    let visible = 0;

    cards.forEach((card) => {
      const categories = card.dataset.categories.split(" ");
      const matchesCategory = category === "all" || categories.includes(category);
      const matchesSearch = !query || query.split(/\s+/).every((word) => card.dataset.search.includes(word));
      card.hidden = !(matchesCategory && matchesSearch);
      if (!card.hidden) visible += 1;
    });

    count.textContent = `Showing ${visible} ${visible === 1 ? "project" : "projects"} of ${cards.length}`;
    empty.hidden = visible !== 0;
  }

  function selectCategory(value) {
    category = value;
    filters.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.projectFilter === value)));
    filterProjects();
  }

  filters.forEach((button) => button.addEventListener("click", () => selectCategory(button.dataset.projectFilter)));
  search.addEventListener("input", filterProjects);
  reset.addEventListener("click", () => {
    search.value = "";
    selectCategory("all");
    search.focus();
  });
}

document.querySelectorAll("[data-copy-email]").forEach((button) => {
  const wrapper = button.closest(".contact-email");
  const feedback = wrapper.querySelector(".copy-feedback");
  button.hidden = false;

  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.copyEmail);
      feedback.textContent = "Email copied.";
      button.textContent = "Copied";
      window.setTimeout(() => { button.textContent = "Copy"; }, 2000);
    } catch {
      const emailLink = wrapper.querySelector(".contact-address");
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(emailLink);
      selection.removeAllRanges();
      selection.addRange(range);
      feedback.textContent = "Email selected. Copy it using your keyboard.";
    }
  });
});

document.querySelectorAll("[data-print-resume]").forEach((button) => {
  button.hidden = false;
  button.addEventListener("click", () => window.print());
});

const networkAtlas = document.querySelector("[data-network-atlas]");
if (networkAtlas) {
  import(new URL(networkAtlas.dataset.atlasModule, document.baseURI).href)
    .then(({ mountNetworkAtlas }) => mountNetworkAtlas(networkAtlas))
    .catch((error) => {
      networkAtlas.querySelector("[data-atlas-canvas]").hidden = true;
      networkAtlas.querySelector(".atlas-poster").hidden = false;
      networkAtlas.querySelector("[data-atlas-motion]").hidden = true;
      networkAtlas.querySelector("[data-atlas-options]").hidden = true;
      networkAtlas.querySelector("[data-atlas-gesture]").hidden = true;
      console.warn("The interactive globe could not load.", error);
    });
}
