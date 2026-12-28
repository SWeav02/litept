(() => {
  "use strict";

  const BOOT = window.__LITEPT_BOOTSTRAP__;
  const ELEMENTS = BOOT.elements;
  const PROPERTIES = BOOT.properties;
  const PRESETS = BOOT.presets;
  const REFERENCES = BOOT.references;
  const PROP_SOURCES = BOOT.propertySources || {};
  const REF_BY_ID = Object.fromEntries(REFERENCES.map((r) => [r.id, r]));

  const BY_Z = Object.fromEntries(ELEMENTS.map((e) => [e.z, e]));
  const PROP_BY_KEY = Object.fromEntries(PROPERTIES.map((p) => [p.key, p]));

  const COLORMAPS = {
    viridis: [[0, [68, 1, 84]], [0.25, [59, 82, 139]], [0.5, [33, 145, 140]], [0.75, [94, 201, 98]], [1, [253, 231, 37]]],
    plasma: [[0, [13, 8, 135]], [0.25, [126, 3, 168]], [0.5, [204, 71, 120]], [0.75, [248, 149, 64]], [1, [240, 249, 33]]],
    cividis: [[0, [0, 32, 77]], [0.25, [65, 77, 107]], [0.5, [124, 123, 120]], [0.75, [188, 175, 111]], [1, [253, 234, 69]]],
    inferno: [[0, [0, 0, 4]], [0.25, [87, 16, 110]], [0.5, [188, 55, 84]], [0.75, [249, 142, 9]], [1, [252, 255, 164]]],
    YlGnBu: [[0, [255, 255, 217]], [0.25, [199, 233, 180]], [0.5, [65, 182, 196]], [0.75, [34, 94, 168]], [1, [8, 29, 88]]],
    bwr: [[0, [0, 0, 255]], [0.25, [128, 128, 255]], [0.5, [255, 255, 255]], [0.75, [255, 128, 128]], [1, [255, 0, 0]]],
    coolwarm: [[0, [59, 76, 192]], [0.25, [141, 176, 254]], [0.5, [221, 221, 221]], [0.75, [244, 154, 123]], [1, [180, 4, 38]]],
  };

  // Distinct qualitative colors for Crystal Systems (used by Space Group & Crystal System)
  const CRYSTAL_SYSTEM_COLORS = {
    Cubic: "#2563EB",
    Hexagonal: "#0D9488",
    Trigonal: "#7C3AED",
    Tetragonal: "#D97706",
    Orthorhombic: "#E11D48",
    Monoclinic: "#16A34A",
    Triclinic: "#64748B",
  };

  const CAT_PALETTE = [
    "#2563EB", "#DC2626", "#16A34A", "#9333EA", "#D97706",
    "#0891B2", "#DB2777", "#4F46E5", "#65A30D", "#EA580C",
    "#0D9488", "#7C3AED", "#CA8A04", "#0284C7", "#475569",
  ];

  // In standalone browser / GitHub Pages mode, restore session from localStorage
  const IS_NATIVE_SHELL = Boolean(window.webkit?.messageHandlers?.litept || window.pywebview?.api);
  let INIT_SETTINGS = { ...BOOT.settings };
  if (!IS_NATIVE_SHELL) {
    try {
      const saved = JSON.parse(localStorage.getItem("litept_settings") || "null");
      if (saved && typeof saved === "object") INIT_SETTINGS = { ...INIT_SETTINGS, ...saved };
    } catch (_) {}
  }

  // State initialized from persisted settings
  const state = {
    property: PROP_BY_KEY[INIT_SETTINGS.property] ? INIT_SETTINGS.property : "ionic_radius",
    propParams: (INIT_SETTINGS.propParams && typeof INIT_SETTINGS.propParams === "object") ? { ...INIT_SETTINGS.propParams } : {},
    colormap: COLORMAPS[INIT_SETTINGS.colormap] ? INIT_SETTINGS.colormap : "viridis",
    vizMode: ["heatmap", "balls", "hybrid"].includes(INIT_SETTINGS.vizMode) ? INIT_SETTINGS.vizMode : "heatmap",
    logScale: Boolean(INIT_SETTINGS.logScale),
    clipLow: Math.max(0, Math.min(49, Number(INIT_SETTINGS.clipLow ?? 0))),
    clipHigh: Math.max(51, Math.min(100, Number(INIT_SETTINGS.clipHigh ?? 100))),
    scopeMode: INIT_SETTINGS.scopeMode === "subset" ? "subset" : "bulk",
    selectedZs: Array.isArray(INIT_SETTINGS.selectedZs) ? INIT_SETTINGS.selectedZs.filter((z) => BY_Z[z]) : [],
    inspectedZ: BY_Z[INIT_SETTINGS.inspectedZ] ? INIT_SETTINGS.inspectedZ : 26,
    sortMode: INIT_SETTINGS.sortMode === "z" ? "z" : "value",
    themeMode: ["auto", "light", "dark"].includes(INIT_SETTINGS.themeMode) ? INIT_SETTINGS.themeMode : "auto",
    activeTab: INIT_SETTINGS.activeTab === "inspector" ? "inspector" : "table",
    tableSortCol: "z",
    tableSortAsc: true,
    hoveredZ: null,
  };

  // ---- Native Bridge Helpers ----
  let saveTimer = null;
  function persistSettings() {
    const payload = {
      property: state.property,
      propParams: state.propParams,
      colormap: state.colormap,
      vizMode: state.vizMode,
      logScale: state.logScale,
      clipLow: state.clipLow,
      clipHigh: state.clipHigh,
      scopeMode: state.scopeMode,
      selectedZs: state.selectedZs,
      inspectedZ: state.inspectedZ,
      sortMode: state.sortMode,
      themeMode: state.themeMode,
      activeTab: state.activeTab,
    };
    try {
      localStorage.setItem("litept_settings", JSON.stringify(payload));
    } catch (_) {}

    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      if (window.webkit?.messageHandlers?.litept) {
        window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "save_settings", data: payload }));
      } else if (window.pywebview?.api?.save_settings) {
        window.pywebview.api.save_settings(payload);
      }
    }, 180);
  }

  function nativeCopy(text, okMsg) {
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "copy_text", text }));
    } else if (window.pywebview?.api?.copy_text) {
      window.pywebview.api.copy_text(text);
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(text).catch(() => {});
    }
    setStatus(okMsg);
  }

  function nativeExportCsv(filename, content) {
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "export_csv", filename, content }));
      setStatus(`Exporting ${filename}…`);
    } else if (window.pywebview?.api?.export_csv) {
      window.pywebview.api.export_csv(filename, content).then((ok) => {
        if (ok) setStatus(`Exported ${filename}`);
      });
    } else {
      const blob = new Blob([content], { type: "text/csv;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
    }
  }

  function nativeOpenUrl(url) {
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "open_url", url }));
    } else if (window.pywebview?.api?.open_url) {
      window.pywebview.api.open_url(url);
    } else {
      window.open(url, "_blank", "noopener");
    }
  }

  // ---- Color & Math Helpers ----
  function rgbToHex(r, g, b) {
    return "#" + [r, g, b].map((c) => c.toString(16).padStart(2, "0")).join("");
  }

  function hexToRgb(hex) {
    const h = hex.replace("#", "");
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }

  function interpolateCmap(name, t) {
    const stops = COLORMAPS[name] || COLORMAPS.viridis;
    const x = Math.max(0, Math.min(1, Number(t)));
    for (let i = 0; i < stops.length - 1; i++) {
      const [t0, c0] = stops[i];
      const [t1, c1] = stops[i + 1];
      if (x <= t1) {
        const f = t1 === t0 ? 0 : (x - t0) / (t1 - t0);
        return rgbToHex(
          Math.round(c0[0] + f * (c1[0] - c0[0])),
          Math.round(c0[1] + f * (c1[1] - c0[1])),
          Math.round(c0[2] + f * (c1[2] - c0[2]))
        );
      }
    }
    const last = stops[stops.length - 1][1];
    return rgbToHex(last[0], last[1], last[2]);
  }

  function contrastText(bgHex) {
    const [r, g, b] = hexToRgb(bgHex);
    const lin = (c) => {
      const s = c / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    const lum = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    return lum > 0.36 ? "#0F172A" : "#FFFFFF";
  }

  function computeBounds(values, logScale, clipLow, clipHigh, symZero) {
    let clean = values.filter((v) => v !== null && v !== undefined && !Number.isNaN(Number(v))).map(Number);
    if (logScale) clean = clean.filter((v) => v > 0);
    if (!clean.length) return [null, null];
    clean.sort((a, b) => a - b);

    const loPct = Math.max(0, Math.min(49, Number(clipLow) || 0));
    const hiPct = Math.max(loPct + 1, Math.min(100, Number(clipHigh) || 100));
    let vmin = clean[0];
    let vmax = clean[clean.length - 1];
    if ((loPct > 0 || hiPct < 100) && clean.length >= 4) {
      vmin = clean[Math.max(0, Math.round((loPct / 100) * (clean.length - 1)))];
      vmax = clean[Math.min(clean.length - 1, Math.round((hiPct / 100) * (clean.length - 1)))];
    }
    if (symZero && !logScale) {
      const m = Math.max(Math.abs(vmin), Math.abs(vmax));
      vmin = -m;
      vmax = m;
    }
    if (vmin === vmax) {
      if (logScale && vmin > 0) {
        vmin *= 0.5;
        vmax *= 2.0;
      } else {
        const pad = vmin !== 0 ? Math.abs(vmin) * 0.1 : 1.0;
        vmin -= pad;
        vmax += pad;
      }
    }
    return [vmin, vmax];
  }

  function normalizeVal(val, vmin, vmax, logScale) {
    if (val === null || val === undefined || vmin === null || vmax === null) return null;
    const v = Number(val);
    if (Number.isNaN(v)) return null;
    if (logScale) {
      if (v <= 0 || vmin <= 0 || vmax <= 0) return null;
      const lv = Math.log10(v), lmin = Math.log10(vmin), lmax = Math.log10(vmax);
      return lmax === lmin ? 0.5 : Math.max(0, Math.min(1, (lv - lmin) / (lmax - lmin)));
    }
    return vmax === vmin ? 0.5 : Math.max(0, Math.min(1, (v - vmin) / (vmax - vmin)));
  }

  function fmtNum(val, decimals = 2) {
    if (val === null || val === undefined || val === "") return "—";
    if (typeof val === "string") return val;
    const f = Number(val);
    if (Number.isNaN(f)) return "—";
    if (f === 0) return "0";
    const av = Math.abs(f);
    if (av >= 1e5 || (av > 0 && av < 1e-3)) return f.toExponential(2);
    if (av >= 1000) return f.toFixed(0);
    if (av >= 100) return f.toFixed(1);
    if (av >= 1) return Number(f.toFixed(decimals)).toString();
    return Number(f.toPrecision(3)).toString();
  }

  // Element family colors for "Balls" mode (so magnitude is pure size & family is subtle context)
  const SERIES_LIST = [...new Set(ELEMENTS.map((e) => e.category).filter(Boolean))].sort();
  const SERIES_COLOR = Object.fromEntries(SERIES_LIST.map((s, i) => [s, CAT_PALETTE[i % CAT_PALETTE.length]]));

  function getCategoryColors(prop) {
    if (prop.type === "space_group" || prop.key === "crystal_system") {
      return CRYSTAL_SYSTEM_COLORS;
    }
    const cats = [...new Set(ELEMENTS.map((e) => e[prop.key]).filter((v) => v !== null && v !== undefined && v !== "").map(String))].sort();
    const map = {};
    cats.forEach((c, i) => { map[c] = CAT_PALETTE[i % CAT_PALETTE.length]; });
    return map;
  }

  // ---- DOM Elements ----
  const $ = (id) => document.getElementById(id);
  const propSelect = $("prop-select");
  const cmapSelect = $("cmap-select");
  const logChk = $("log-chk");
  const clipLowInput = $("clip-low");
  const clipHighInput = $("clip-high");
  const searchInput = $("search-input");
  const themeSelect = $("theme-select");
  const ptableGrid = $("ptable-grid");
  const ptableLegend = $("ptable-legend");
  const barChart = $("bar-chart");
  const compTable = $("comp-table");
  const inspHeader = $("insp-header");
  const inspTbody = $("insp-tbody");
  const inspFilter = $("insp-filter");
  const statusText = $("status-text");
  const statusMeta = $("status-meta");
  const selBadge = $("sel-badge");

  function setStatus(msg) {
    statusText.textContent = msg;
  }

  // ---- Theme Handling ----
  const mqlDark = window.matchMedia("(prefers-color-scheme: dark)");
  function applyTheme() {
    const isDark = state.themeMode === "dark" || (state.themeMode === "auto" && mqlDark.matches);
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "set_theme", dark: isDark }));
    }
  }
  mqlDark.addEventListener("change", () => {
    if (state.themeMode === "auto") applyTheme();
  });

  // ---- Populate Static Controls ----
  function initControls() {
    // Group properties by group name into <optgroup>
    const groups = new Map();
    for (const p of PROPERTIES) {
      if (!groups.has(p.group)) groups.set(p.group, []);
      groups.get(p.group).push(p);
    }
    propSelect.innerHTML = "";
    for (const [grp, list] of groups.entries()) {
      const og = document.createElement("optgroup");
      // Avoid '&' in optgroup label so WebKitGTK's Pango markup parser never emits a warning
      og.label = grp.replace(/\s*&\s*/g, " / ");
      for (const p of list) {
        const opt = document.createElement("option");
        opt.value = p.key;
        const suffix = p.unit ? ` (${p.unit})` : (p.type !== "numeric" ? " · Discrete" : "");
        opt.textContent = `${p.short}${suffix}`;
        og.appendChild(opt);
      }
      propSelect.appendChild(og);
    }
    propSelect.value = state.property;

    cmapSelect.innerHTML = "";
    for (const name of Object.keys(COLORMAPS)) {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name;
      cmapSelect.appendChild(opt);
    }
    cmapSelect.value = state.colormap;

    logChk.checked = state.logScale;
    clipLowInput.value = state.clipLow;
    clipHighInput.value = state.clipHigh;
    themeSelect.value = state.themeMode;

    // Preset chips
    const chips = $("preset-chips");
    chips.innerHTML = "";
    for (const pname of Object.keys(PRESETS)) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.textContent = pname;
      btn.addEventListener("click", () => {
        state.selectedZs = PRESETS[pname].filter((z) => BY_Z[z]);
        if (state.selectedZs.length) {
          state.inspectedZ = state.selectedZs[0];
          state.scopeMode = "subset";
        }
        renderAll();
        persistSettings();
      });
      chips.appendChild(btn);
    }

    // Build periodic table tiles once
    const addPlaceholder = (row, col, text, cls) => {
      const el = document.createElement("div");
      el.className = cls;
      el.style.gridRow = row;
      el.style.gridColumn = col;
      el.textContent = text;
      ptableGrid.appendChild(el);
    };
    addPlaceholder(6, 3, "57–71", "tile placeholder");
    addPlaceholder(7, 3, "89–103", "tile placeholder");
    addPlaceholder(9, 3, "La–Lu", "fblock-label");
    addPlaceholder(10, 3, "Ac–Lr", "fblock-label");

    for (const e of ELEMENTS) {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.dataset.z = e.z;
      // Row 8 is the thin spacer row; f-block rows (8,9 in 0-indexed) map to CSS grid rows 9,10
      const cssRow = e.row >= 8 ? e.row + 1 : e.row + 1;
      tile.style.gridRow = cssRow;
      tile.style.gridColumn = e.col + 1;
      tile.innerHTML = `<span class="tile-z">${e.z}</span><span class="tile-sym">${e.symbol}</span><span class="tile-val"></span>`;

      tile.addEventListener("mouseenter", () => onHoverElement(e.z));
      tile.addEventListener("mouseleave", () => onHoverElement(null));
      tile.addEventListener("click", () => toggleSelectElement(e.z));
      ptableGrid.appendChild(tile);
    }

    statusMeta.textContent = `LitePT v${BOOT.version} · ${ELEMENTS.length} elements · ${PROPERTIES.length} properties`;
  }

  function getCurrentPropertyRefs() {
    const prop = currentProp();
    let lookupKey = prop.key;
    if (prop.param_kind === "variant" && prop.params?.length) {
      const pvals = getPropParams(prop);
      const vkey = pvals[prop.params[0].id];
      if (PROP_SOURCES[vkey]) lookupKey = vkey;
    }
    const ids = PROP_SOURCES[lookupKey] || PROP_SOURCES[prop.key] || ["mendeleev"];
    return ids.map((id) => REF_BY_ID[id]).filter(Boolean);
  }

  function renderSourcesModal() {
    const prop = currentProp();
    const activeRefs = getCurrentPropertyRefs();
    const activeIds = new Set(activeRefs.map((r) => r.id));
    const otherRefs = REFERENCES.filter((r) => !activeIds.has(r.id));
    const propLabel = `${prop.short}${activeParamSubtitle(prop)}`;

    const renderCard = (r, isActive) => `
      <div class="ref-item${isActive ? " active-ref" : ""}">
        <div class="ref-cat">${escapeHtml(r.category)}</div>
        <div class="ref-title">${escapeHtml(r.title)}</div>
        <div class="ref-cite">${escapeHtml(r.citation)}</div>
        <div class="ref-cov"><strong>Covers:</strong> ${escapeHtml(r.coverage)}</div>
        <a class="ref-link" href="#" data-url="${escapeHtml(r.url)}">${escapeHtml(r.url)} ↗</a>
      </div>`;

    const body = $("sources-body");
    body.innerHTML = `
      <div class="ref-section-hdr primary">
        <span>Currently Viewing: ${escapeHtml(propLabel)}</span>
        <button type="button" id="copy-active-cite-btn" class="btn small">Copy This Citation</button>
      </div>
      ${activeRefs.map((r) => renderCard(r, true)).join("")}
      <div class="ref-section-hdr">All Dataset References (${REFERENCES.length})</div>
      ${otherRefs.map((r) => renderCard(r, false)).join("")}
    `;

    body.querySelectorAll(".ref-link").forEach((a) => {
      a.addEventListener("click", (ev) => {
        ev.preventDefault();
        nativeOpenUrl(a.dataset.url);
      });
    });

    const copyActiveBtn = $("copy-active-cite-btn");
    if (copyActiveBtn) {
      copyActiveBtn.addEventListener("click", () => {
        const txt = activeRefs.map((r) => `${r.citation} (${r.url})`).join("\n");
        nativeCopy(txt, `Copied citation for ${propLabel}.`);
      });
    }
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  // ---- Active Bounds & Rendering ----
  function currentProp() {
    return PROP_BY_KEY[state.property] || PROPERTIES[0];
  }

  const ANION_ZS = new Set([1, 6, 7, 8, 9, 15, 16, 17, 34, 35, 52, 53]);

  function getPropParams(prop) {
    const saved = state.propParams[prop.key] || {};
    const out = {};
    for (const pdef of prop.params || []) {
      const val = saved[pdef.id];
      const valid = pdef.options.some((o) => o.value === val);
      out[pdef.id] = valid ? val : pdef.default;
    }
    return out;
  }

  function resolveValue(elem, prop) {
    if (!prop.params || !prop.params.length) {
      return { value: elem[prop.key], meta: "" };
    }
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      const vkey = pvals[prop.params[0].id];
      return { value: elem[vkey], meta: "" };
    }
    if (prop.param_kind === "ionic") {
      const { kind, coord, charge, spin } = pvals;
      const valIdx = kind === "crystal" ? 4 : 3;
      if (kind === "ionic" && coord === "auto" && charge === "common" && spin === "HS") {
        return { value: elem.ionic_radius ?? null, meta: elem.ionic_radius_state || "" };
      }
      const rows = elem.ionic_radii;
      if (!Array.isArray(rows) || !rows.length) return { value: null, meta: "" };
      let cand = rows.filter((r) => r[valIdx] !== null && r[valIdx] !== undefined);
      if (charge !== "common") {
        const targetChg = Number(charge);
        cand = cand.filter((r) => r[0] === targetChg);
      }
      if (coord !== "auto") {
        cand = cand.filter((r) => r[1] === coord);
      }
      if (!cand.length) return { value: null, meta: "" };
      const spinPref = cand.filter((r) => r[2] === spin || r[2] === "");
      if (spinPref.length) cand = spinPref;
      if (charge === "common" && ANION_ZS.has(elem.z)) {
        const anions = cand.filter((r) => r[0] < 0);
        if (anions.length) cand = anions;
      }
      const score = (r) => {
        const isVi = r[1] === "VI" ? 0 : (["IV", "VIII"].includes(r[1]) ? 1 : 2);
        const rel = r[5] ? 0 : 1;
        const sp = r[2] === spin ? 0 : (r[2] === "" ? 1 : 2);
        const absChg = Math.abs(r[0]);
        return isVi * 10000 + rel * 1000 + sp * 100 + absChg;
      };
      let best = cand[0];
      let bestScore = score(best);
      for (let i = 1; i < cand.length; i++) {
        const sc = score(cand[i]);
        if (sc < bestScore) { best = cand[i]; bestScore = sc; }
      }
      const chgStr = best[0] >= 0 ? `+${best[0]}` : String(best[0]);
      const spStr = best[2] ? ` ${best[2]}` : "";
      return { value: best[valIdx], meta: `${chgStr} (${best[1]}${spStr})` };
    }
    if (prop.key === "std_reduction_potential") {
      return { value: elem[prop.key], meta: elem.redox_couple || "" };
    }
    if (prop.key === "nmr_active") {
      return { value: elem[prop.key], meta: elem.nmr_isotope || "" };
    }
    return { value: elem[prop.key], meta: "" };
  }

  function activeParamSubtitle(prop) {
    if (!prop.params || !prop.params.length) return "";
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      const pdef = prop.params[0];
      const opt = pdef.options.find((o) => o.value === pvals[pdef.id]);
      return opt ? ` · ${opt.label}` : "";
    }
    if (prop.param_kind === "ionic") {
      const parts = [];
      if (pvals.kind === "crystal") parts.push("Crystal");
      if (pvals.coord !== "auto") parts.push(`CN=${pvals.coord}`);
      if (pvals.charge !== "common") parts.push(`q=${pvals.charge}`);
      if (pvals.spin !== "HS") parts.push(pvals.spin);
      return parts.length ? ` · ${parts.join(", ")}` : "";
    }
    return "";
  }

  function renderParamControls(prop) {
    const host = $("param-controls");
    if (!prop.params || !prop.params.length) {
      host.classList.add("hidden");
      host.innerHTML = "";
      return;
    }
    const pvals = getPropParams(prop);
    host.classList.remove("hidden");
    host.innerHTML = "";
    for (const pdef of prop.params) {
      const wrap = document.createElement("div");
      wrap.className = "param-item";
      const lbl = document.createElement("label");
      lbl.className = "param-label";
      lbl.textContent = pdef.label;
      const sel = document.createElement("select");
      sel.className = "select param-select";
      for (const opt of pdef.options) {
        const o = document.createElement("option");
        o.value = opt.value;
        o.textContent = opt.label;
        sel.appendChild(o);
      }
      sel.value = pvals[pdef.id];
      sel.addEventListener("change", () => {
        if (!state.propParams[prop.key]) state.propParams[prop.key] = {};
        state.propParams[prop.key][pdef.id] = sel.value;
        renderAll();
        persistSettings();
      });
      wrap.appendChild(lbl);
      wrap.appendChild(sel);
      host.appendChild(wrap);
    }
  }

  function activeBounds(prop) {
    if (prop.type !== "numeric") return [null, null];
    const sub = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const pool = sub ? state.selectedZs.map((z) => BY_Z[z]) : ELEMENTS;
    const vals = pool.map((e) => resolveValue(e, prop).value).filter((v) => v !== null && v !== undefined);
    return computeBounds(
      vals,
      state.logScale,
      sub ? 0 : state.clipLow,
      sub ? 100 : state.clipHigh,
      Boolean(prop.signed) && (state.colormap === "bwr" || state.colormap === "coolwarm")
    );
  }

  function syncControlStates(prop) {
    renderParamControls(prop);
    const isNum = prop.type === "numeric";
    $("viz-mode-wrap").classList.toggle("disabled", !isNum);
    $("cmap-wrap").classList.toggle("disabled", !isNum || state.vizMode === "balls");
    $("log-wrap").classList.toggle("disabled", !isNum);
    $("clip-wrap").classList.toggle("disabled", !isNum);

    // Update compact visual summary badge on the Visual button
    const vSum = $("visual-summary");
    if (vSum) {
      if (!isNum) {
        vSum.textContent = "Discrete";
      } else {
        const modeLbl = state.vizMode === "balls" ? "Balls" : (state.vizMode === "hybrid" ? "Color+Size" : state.colormap);
        const extras = [];
        if (state.logScale) extras.push("Log");
        if (state.clipLow > 0 || state.clipHigh < 100) extras.push(`${state.clipLow}–${state.clipHigh}%`);
        vSum.textContent = extras.length ? `${modeLbl} · ${extras.join(" · ")}` : modeLbl;
      }
    }

    document.querySelectorAll("#viz-mode-group .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.viz === state.vizMode);
    });
    document.querySelectorAll("#scope-group .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.scope === state.scopeMode);
    });
    document.querySelectorAll("#sort-group .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.sort === state.sortMode);
    });
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === state.activeTab);
    });
    $("tab-table").classList.toggle("active", state.activeTab === "table");
    $("tab-inspector").classList.toggle("active", state.activeTab === "inspector");
    $("table-actions").classList.toggle("hidden", state.activeTab !== "table");
    $("inspector-actions").classList.toggle("hidden", state.activeTab !== "inspector");
  }

  function renderTable() {
    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";
    const subActive = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const selSet = new Set(state.selectedZs);
    const [vmin, vmax] = activeBounds(prop);
    const catColors = isNum ? {} : getCategoryColors(prop);
    const useBalls = isNum && (state.vizMode === "balls" || state.vizMode === "hybrid");

    selBadge.textContent = `Selected: ${state.selectedZs.length} (${subActive ? "Subset Rescaled" : "Bulk"})`;

    ptableGrid.querySelectorAll(".tile[data-z]").forEach((tile) => {
      const z = Number(tile.dataset.z);
      const e = BY_Z[z];
      const isSel = selSet.has(z);
      tile.classList.toggle("selected", isSel);
      tile.classList.toggle("ball-tile", useBalls);

      const oldBall = tile.querySelector(".tile-ball");
      if (oldBall) oldBall.remove();

      const valEl = tile.querySelector(".tile-val");
      const raw = resolveValue(e, prop).value;

      if (subActive && !isSel) {
        tile.style.background = "var(--tile-dim)";
        tile.style.color = "var(--tile-dim-fg)";
        valEl.textContent = isSG ? (e.space_group_hm || "—") : (isNum ? fmtNum(raw, prop.decimals) : (raw || "—"));
        return;
      }

      if (raw === null || raw === undefined || raw === "") {
        tile.style.background = "var(--tile-empty)";
        tile.style.color = "var(--tile-empty-fg)";
        valEl.textContent = "—";
        return;
      }

      if (!isNum) {
        const colorKey = isSG ? e.crystal_system : String(raw);
        const bg = catColors[colorKey] || "#64748B";
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
        valEl.textContent = isSG ? `${e.space_group_hm}` : String(raw).slice(0, 7);
        return;
      }

      const t = normalizeVal(raw, vmin, vmax, state.logScale);
      valEl.textContent = fmtNum(raw, prop.decimals);

      if (t === null) {
        tile.style.background = "var(--tile-empty)";
        tile.style.color = "var(--tile-empty-fg)";
        return;
      }

      if (!useBalls) {
        const bg = interpolateCmap(state.colormap, t);
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
      } else {
        tile.style.background = "var(--ball-bg)";
        tile.style.color = "var(--text)";
        const ballColor = state.vizMode === "hybrid"
          ? interpolateCmap(state.colormap, t)
          : (SERIES_COLOR[e.category] || "#3B82F6");
        // Area-proportional perfect sphere scaled to tile height
        const pct = Math.round(28 + 60 * Math.sqrt(t));
        const ball = document.createElement("div");
        ball.className = "tile-ball";
        ball.style.height = `${pct}%`;
        ball.style.aspectRatio = "1 / 1";
        ball.style.background = `radial-gradient(circle at 32% 30%, rgba(255,255,255,0.58) 0%, ${ballColor} 45%, ${ballColor} 100%)`;
        ball.style.opacity = "0.88";
        tile.appendChild(ball);
      }
    });

    renderLegend(prop, vmin, vmax, subActive, catColors);
  }

  function renderLegend(prop, vmin, vmax, subActive, catColors) {
    const availCount = ELEMENTS.filter((e) => {
      const v = resolveValue(e, prop).value;
      return v !== null && v !== undefined && v !== "";
    }).length;
    const scope = subActive ? `Selected (${state.selectedZs.length})` : `All Elements (${availCount} with data)`;
    const unitTag = prop.unit ? ` (${prop.unit})` : "";
    const paramSub = activeParamSubtitle(prop);
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";

    let pillHtml = "";
    if (isSG) {
      pillHtml = `<span class="mode-pill discrete">Discrete · By Crystal System</span>`;
    } else if (!isNum) {
      pillHtml = `<span class="mode-pill discrete">Discrete</span>`;
    } else if (state.vizMode === "balls") {
      pillHtml = `<span class="mode-pill">Ball Area</span>`;
    } else if (state.vizMode === "hybrid") {
      pillHtml = `<span class="mode-pill">Color + Size</span>`;
    }

    const scaleTag = (isNum && state.logScale ? " · Log10" : "")
      + (isNum && !subActive && (state.clipLow > 0 || state.clipHigh < 100) ? ` · Clip ${state.clipLow}–${state.clipHigh}%` : "");
    let bodyHtml = "";

    if (!isNum) {
      const entries = Object.entries(catColors);
      bodyHtml = `<div class="cat-legend">${entries.map(([cat, col]) =>
        `<span class="cat-swatch" data-cat="${escapeHtml(cat)}" title="Click to select all ${escapeHtml(cat)} elements">
          <span class="cat-dot" style="background:${col}"></span>${escapeHtml(cat)}
        </span>`
      ).join("")}</div>`;
    } else if (vmin === null || vmax === null) {
      bodyHtml = `<div style="color:var(--text-muted)">No numeric data available for current selection</div>`;
    } else if (state.vizMode === "balls") {
      const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => {
        const val = state.logScale && vmin > 0 && vmax > 0
          ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin)))
          : vmin + f * (vmax - vmin);
        const px = Math.round(10 + 24 * Math.sqrt(f));
        return `<div class="ball-legend-item">
          <div class="ball-sample" style="width:${px}px;height:${px}px;background:radial-gradient(circle at 32% 30%, rgba(255,255,255,0.6), #3B82F6 50%)"></div>
          <span>${fmtNum(val, prop.decimals)}</span>
        </div>`;
      }).join("");
      bodyHtml = `<div class="ball-legend">${ticks}</div>`;
    } else {
      const gradStops = Array.from({ length: 16 }, (_, i) => `${interpolateCmap(state.colormap, i / 15)} ${(i / 15 * 100).toFixed(1)}%`).join(", ");
      const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => {
        const val = state.logScale && vmin > 0 && vmax > 0
          ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin)))
          : vmin + f * (vmax - vmin);
        return `<span>${fmtNum(val, prop.decimals)}</span>`;
      }).join("");
      bodyHtml = `
        <div class="colorbar-wrap">
          <div class="colorbar" style="background:linear-gradient(90deg, ${gradStops})"></div>
          <div class="colorbar-ticks">${ticks}</div>
        </div>`;
    }

    ptableLegend.innerHTML = `
      <div class="legend-header">${escapeHtml(prop.short)}${escapeHtml(unitTag)}${escapeHtml(paramSub)} — ${escapeHtml(scope)}${scaleTag} ${pillHtml}</div>
      ${bodyHtml}
    `;

    // Clicking a categorical / crystal-system swatch selects all matching elements!
    ptableLegend.querySelectorAll(".cat-swatch").forEach((sw) => {
      sw.addEventListener("click", () => {
        const cat = sw.dataset.cat;
        const matchKey = prop.type === "space_group" ? "crystal_system" : prop.key;
        state.selectedZs = ELEMENTS.filter((e) => String(e[matchKey]) === cat).map((e) => e.z);
        if (state.selectedZs.length) {
          state.inspectedZ = state.selectedZs[0];
          state.scopeMode = "subset";
        }
        renderAll();
        persistSettings();
      });
    });
  }

  function renderBarChart() {
    const prop = currentProp();
    const unitStr = prop.unit ? ` (${prop.unit})` : "";
    $("chart-title").textContent = `${prop.short}${unitStr}${activeParamSubtitle(prop)} — Selected Elements`;

    if (!state.selectedZs.length) {
      barChart.innerHTML = `<div class="empty-hint">Click elements on the periodic table (or a Quick Select chip / Legend swatch)<br/>to compare them head-to-head here.</div>`;
      return;
    }

    const items = state.selectedZs.map((z) => ({ z, sym: BY_Z[z].symbol, elem: BY_Z[z], val: resolveValue(BY_Z[z], prop).value }));
    if (prop.type === "numeric" && state.sortMode === "value") {
      items.sort((a, b) => {
        if (a.val == null && b.val == null) return a.z - b.z;
        if (a.val == null) return 1;
        if (b.val == null) return -1;
        return Number(b.val) - Number(a.val);
      });
    } else {
      items.sort((a, b) => a.z - b.z);
    }

    if (prop.type !== "numeric") {
      const catColors = getCategoryColors(prop);
      barChart.innerHTML = items.map((it) => {
        const vstr = it.val || "Unknown";
        const ckey = prop.type === "space_group" ? it.elem.crystal_system : String(vstr);
        const bg = catColors[ckey] || "#64748B";
        const fg = contrastText(bg);
        const extra = prop.type === "space_group" && it.elem.crystal_system ? ` · ${it.elem.crystal_system}` : "";
        return `<div class="bar-row">
          <div class="bar-lbl">${it.sym} (${it.z})</div>
          <div><span class="cat-pill-bar" style="background:${bg};color:${fg}">${escapeHtml(vstr)}${escapeHtml(extra)}</span></div>
          <div class="bar-num"></div>
        </div>`;
      }).join("");
      return;
    }

    const valid = items.filter((it) => it.val !== null && it.val !== undefined);
    if (!valid.length) {
      barChart.innerHTML = `<div class="empty-hint">No numeric data for selected elements.</div>`;
      return;
    }

    const [vmin, vmax] = computeBounds(valid.map((x) => x.val), state.logScale, 0, 100, false);
    const axisMin = !state.logScale && vmin > 0 && !prop.signed ? 0 : vmin;
    const axisMax = vmax === axisMin ? axisMin + 1 : vmax;

    barChart.innerHTML = valid.map((it) => {
      const v = Number(it.val);
      let pct = 0;
      if (state.logScale) {
        if (v > 0 && axisMin > 0 && axisMax > 0) {
          pct = ((Math.log10(v) - Math.log10(axisMin)) / (Math.log10(axisMax) - Math.log10(axisMin))) * 100;
        }
      } else {
        pct = ((v - axisMin) / (axisMax - axisMin)) * 100;
      }
      pct = Math.max(2, Math.min(100, pct));
      const t = normalizeVal(v, vmin, vmax, state.logScale);
      const col = state.vizMode === "balls"
        ? (SERIES_COLOR[it.elem.category] || "#3B82F6")
        : interpolateCmap(state.colormap, t === null ? 0.5 : t);
      return `<div class="bar-row">
        <div class="bar-lbl">${it.sym} (${it.z})</div>
        <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${col}"></div></div>
        <div class="bar-num">${fmtNum(v, prop.decimals)}</div>
      </div>`;
    }).join("");
  }

  function renderComparisonTable() {
    const prop = currentProp();
    const defaultCols = [
      "ionic_radius", "phase_temp", "electronegativity", "ionization_energy",
      "std_reduction_potential", "cohesive_energy", "elastic_modulus",
      "space_group", "density", "work_function", "mohs_hardness",
    ];
    const colKeys = [prop.key, ...defaultCols.filter((k) => PROP_BY_KEY[k] && k !== prop.key)];

    const headers = [
      { key: "symbol", label: "El", cls: "ctr" },
      { key: "z", label: "Z", cls: "num" },
      ...colKeys.map((k) => ({
        key: k,
        label: PROP_BY_KEY[k].short + (PROP_BY_KEY[k].unit ? ` (${PROP_BY_KEY[k].unit})` : ""),
        cls: PROP_BY_KEY[k].type === "numeric" ? "num" : "",
      })),
    ];

    const getCellVal = (e, k) => (PROP_BY_KEY[k] ? resolveValue(e, PROP_BY_KEY[k]).value : e[k]);
    const rows = state.selectedZs.map((z) => BY_Z[z]);
    const sortKey = state.tableSortCol;
    const asc = state.tableSortAsc ? 1 : -1;
    rows.sort((a, b) => {
      const va = getCellVal(a, sortKey), vb = getCellVal(b, sortKey);
      if (va == null && vb == null) return 0;
      if (va == null) return 1;
      if (vb == null) return -1;
      if (typeof va === "number" && typeof vb === "number") return (va - vb) * asc;
      return String(va).localeCompare(String(vb)) * asc;
    });

    const thead = `<thead><tr>${headers.map((h) => {
      const arrow = state.tableSortCol === h.key ? (state.tableSortAsc ? " ▲" : " ▼") : "";
      return `<th class="${h.cls}" data-col="${h.key}">${escapeHtml(h.label)}${arrow}</th>`;
    }).join("")}</tr></thead>`;

    const tbody = `<tbody>${rows.map((e) => `<tr>${headers.map((h) => {
      const raw = getCellVal(e, h.key);
      const txt = h.key === "symbol" || h.key === "z" ? String(raw) : fmtNum(raw, PROP_BY_KEY[h.key]?.decimals ?? 2);
      return `<td class="${h.cls}">${escapeHtml(txt)}</td>`;
    }).join("")}</tr>`).join("")}</tbody>`;

    compTable.innerHTML = thead + tbody;
    compTable.querySelectorAll("th").forEach((th) => {
      th.addEventListener("click", () => {
        const k = th.dataset.col;
        if (state.tableSortCol === k) state.tableSortAsc = !state.tableSortAsc;
        else { state.tableSortCol = k; state.tableSortAsc = true; }
        renderComparisonTable();
      });
    });
  }

  function renderInspector(z) {
    const e = BY_Z[z] || BY_Z[26];
    const quickBits = [e.category, e.electronic_configuration, e.common_oxidation_states ? `Ox: ${e.common_oxidation_states}` : "", e.dominant_isotope].filter(Boolean).join(" · ");
    inspHeader.textContent = `${e.name} (${e.symbol}, Z = ${e.z})${quickBits ? " — " + quickBits : ""}`;
    const filt = inspFilter.value.trim().toLowerCase();

    const rows = [];
    for (const p of PROPERTIES) {
      if (filt && !p.short.toLowerCase().includes(filt) && !p.group.toLowerCase().includes(filt) && !p.key.toLowerCase().includes(filt)) {
        continue;
      }
      const res = resolveValue(e, p);
      const raw = res.value;
      let vstr = fmtNum(raw, p.decimals);
      if (p.unit && raw !== null && raw !== undefined && raw !== "") vstr += ` ${p.unit}`;
      if (res.meta && raw !== null && raw !== undefined) vstr += ` [${res.meta}]`;
      rows.push(`<tr><td>${escapeHtml(p.group)}</td><td>${escapeHtml(p.short + activeParamSubtitle(p))}</td><td class="num">${escapeHtml(vstr)}</td></tr>`);
    }
    inspTbody.innerHTML = rows.join("");
  }

  function renderAll() {
    applyTheme();
    syncControlStates(currentProp());
    renderTable();
    renderBarChart();
    renderComparisonTable();
    renderInspector(state.hoveredZ || state.inspectedZ);
  }

  // ---- Interactions ----
  function onHoverElement(z) {
    state.hoveredZ = z;
    if (z === null) {
      renderInspector(state.inspectedZ);
      return;
    }
    const e = BY_Z[z];
    const prop = currentProp();
    const res = resolveValue(e, prop);
    const raw = res.value;
    const stateTag = res.meta && raw != null ? ` [${res.meta}]` : "";
    const vstr = fmtNum(raw, prop.decimals) + (prop.unit && raw != null ? ` ${prop.unit}` : "") + stateTag;
    const sg = e.space_group ? ` · Space Group: ${e.space_group} [${e.crystal_system || ""}]` : "";
    setStatus(`Z=${z} ${e.symbol} (${e.name}) · ${e.category || ""} · ${prop.short}: ${vstr}${sg}`);
    renderInspector(z);
  }

  function toggleSelectElement(z) {
    const idx = state.selectedZs.indexOf(z);
    if (idx >= 0) state.selectedZs.splice(idx, 1);
    else state.selectedZs.push(z);
    state.inspectedZ = z;
    renderAll();
    persistSettings();
  }

  function buildCsv() {
    const cols = ["z", "symbol", "name", "category"];
    for (const p of PROPERTIES) {
      if (p.param_kind === "variant" && p.params?.length) {
        for (const opt of p.params[0].options) {
          if (!cols.includes(opt.value)) cols.push(opt.value);
        }
      } else if (!cols.includes(p.key)) {
        cols.push(p.key);
      }
    }
    const esc = (v) => {
      if (v === null || v === undefined) return "";
      const s = String(v);
      return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    };
    const lines = [cols.join(",")];
    for (const z of [...state.selectedZs].sort((a, b) => a - b)) {
      const e = BY_Z[z];
      lines.push(cols.map((c) => esc(e[c])).join(","));
    }
    return lines.join("\n") + "\n";
  }

  // ---- Event Wiring ----
  propSelect.addEventListener("change", () => {
    state.property = propSelect.value;
    const p = currentProp();
    if (p.signed) {
      state.colormap = "bwr";
      cmapSelect.value = "bwr";
    } else if (state.colormap === "bwr") {
      state.colormap = p.default_cmap || "viridis";
      cmapSelect.value = state.colormap;
    }
    renderAll();
    persistSettings();
  });

  cmapSelect.addEventListener("change", () => {
    state.colormap = cmapSelect.value;
    renderAll();
    persistSettings();
  });

  logChk.addEventListener("change", () => {
    state.logScale = logChk.checked;
    renderAll();
    persistSettings();
  });

  function onClipChanged() {
    const lo = Math.max(0, Math.min(49, Math.round(Number(clipLowInput.value) || 0)));
    const hi = Math.max(51, Math.min(100, Math.round(Number(clipHighInput.value) || 100)));
    state.clipLow = lo;
    state.clipHigh = hi;
    clipLowInput.value = lo;
    clipHighInput.value = hi;
    renderAll();
    persistSettings();
  }
  clipLowInput.addEventListener("change", onClipChanged);
  clipHighInput.addEventListener("change", onClipChanged);

  document.querySelectorAll("#viz-mode-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.vizMode = btn.dataset.viz;
      renderAll();
      persistSettings();
    });
  });

  document.querySelectorAll("#scope-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.scopeMode = btn.dataset.scope;
      renderAll();
      persistSettings();
    });
  });

  document.querySelectorAll("#sort-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.sortMode = btn.dataset.sort;
      syncControlStates(currentProp());
      renderBarChart();
      persistSettings();
    });
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeTab = btn.dataset.tab;
      syncControlStates(currentProp());
      persistSettings();
    });
  });

  themeSelect.addEventListener("change", () => {
    state.themeMode = themeSelect.value;
    applyTheme();
    persistSettings();
  });

  $("clear-btn").addEventListener("click", () => {
    state.selectedZs = [];
    state.scopeMode = "bulk";
    renderAll();
    persistSettings();
  });

  searchInput.addEventListener("keydown", (ev) => {
    if (ev.key !== "Enter") return;
    const q = searchInput.value.trim().toLowerCase();
    if (!q) return;
    let match = null;
    if (/^\d+$/.test(q)) match = BY_Z[Number(q)];
    else match = ELEMENTS.find((e) => e.symbol.toLowerCase() === q || e.name.toLowerCase() === q)
      || ELEMENTS.find((e) => e.name.toLowerCase().startsWith(q));
    if (match) {
      toggleSelectElement(match.z);
      searchInput.value = "";
    } else {
      setStatus(`No element matching "${q}"`);
    }
  });

  inspFilter.addEventListener("input", () => renderInspector(state.hoveredZ || state.inspectedZ));

  $("copy-csv-btn").addEventListener("click", () => {
    if (!state.selectedZs.length) { setStatus("Select at least one element to copy CSV."); return; }
    nativeCopy(buildCsv(), `Copied CSV (${state.selectedZs.length} elements × ${PROPERTIES.length} properties) to clipboard.`);
  });

  $("export-csv-btn").addEventListener("click", () => {
    if (!state.selectedZs.length) { setStatus("Select at least one element to export CSV."); return; }
    nativeExportCsv("litept_comparison.csv", buildCsv());
  });

  // Visual Settings popover
  const visualBtn = $("visual-btn");
  const visualPopover = $("visual-popover");
  visualBtn.addEventListener("click", (ev) => {
    ev.stopPropagation();
    visualPopover.classList.toggle("hidden");
  });
  visualPopover.addEventListener("click", (ev) => ev.stopPropagation());
  document.addEventListener("click", () => visualPopover.classList.add("hidden"));

  // Sources modal
  const sourcesModal = $("sources-modal");
  $("sources-btn").addEventListener("click", () => {
    visualPopover.classList.add("hidden");
    renderSourcesModal();
    sourcesModal.classList.remove("hidden");
  });
  $("close-sources-btn").addEventListener("click", () => sourcesModal.classList.add("hidden"));
  sourcesModal.addEventListener("click", (ev) => {
    if (ev.target === sourcesModal) sourcesModal.classList.add("hidden");
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      sourcesModal.classList.add("hidden");
      visualPopover.classList.add("hidden");
    }
  });
  $("copy-citations-btn").addEventListener("click", () => {
    const txt = REFERENCES.map((r) => `[${r.category}] ${r.citation} (${r.url})`).join("\n");
    nativeCopy(txt, "Copied all data citations to clipboard.");
  });
  $("request-dataset-btn").addEventListener("click", () => {
    nativeOpenUrl("https://github.com/SWeav02/litept/issues/new?template=dataset-request.yml");
  });

  // Boot!
  if (!IS_NATIVE_SHELL) {
    $("repo-btn")?.classList.remove("hidden");
  }
  initControls();
  renderAll();
})();
