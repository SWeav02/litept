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

  const DEFAULT_TABLE_COLS = [];

  const PROP_DESCRIPTIONS = {
    ionic_radius: "Effective radius of an ion in a crystal lattice (Shannon 1976), varying with oxidation state, coordination number, and spin state.",
    atomic_radius_group: "Characteristic size of a neutral atom, either empirical in crystals (Slater) or quantum-mechanical non-bonded isosurface (Rahm).",
    covalent_radius: "Half the equilibrium distance between two covalently bonded identical atoms (single, double, or triple bond).",
    metallic_radius_group: "Half the interatomic distance between nearest-neighbor atoms in a pure metallic crystal.",
    vdw_radius_group: "Effective distance of closest non-bonded approach between two atoms governed by van der Waals forces.",
    electronegativity: "Tendency of an atom to attract shared electrons in a chemical bond, selectable across major thermochemical and spectroscopic scales.",
    ionization_energy: "Minimum energy (eV) required to remove the nth electron from an isolated gaseous atom or ion.",
    electron_affinity: "Energy released when an electron is added to a neutral gaseous atom to form a negative ion.",
    valence_electrons: "Number of outer-shell electrons available to participate in chemical bonding.",
    z_eff: "Effective nuclear charge experienced by a valence electron after accounting for inner-shell electron shielding (Clementi–Raimondi).",
    oxidation_state_metric: "Summary of common textbook oxidation states (maximum, minimum, or total count of common states).",
    std_reduction_potential: "Standard electrode potential E° (V vs. SHE at 298 K) measuring the tendency of an elemental species to gain electrons in aqueous solution.",
    pourbaix_diagram: "Aqueous electrochemical stability (E vs. pH at 298 K) showing Immunity, Passivation, and Corrosion domains in the Explore tab.",
    dipole_polarizability: "Ease with which an atom's electron cloud is distorted by an external electric field (atomic units).",
    c6: "London dispersion van der Waals coefficient describing long-range induced-dipole attraction between two identical atoms.",
    c6_gb: "Gould–Bučko dispersion C6 coefficient computed via time-dependent density functional theory.",
    proton_affinity: "Negative enthalpy change upon adding a proton (H⁺) to a neutral atom in the gas phase.",
    gas_basicity: "Negative Gibbs free energy change upon gas-phase protonation at 298 K.",
    phase_temp: "Standard phase-transition temperature (K) at 1 atm: Melting Point, Boiling Point, Critical Temperature, or Triple Point.",
    phase_at_temp: "Physical state (Solid, Liquid, or Gas) at 1 atm for any user-selected temperature T (0–6000 K).",
    cohesive_energy: "Energy required to disassemble a solid crystal into isolated neutral atoms at 0 K (eV/atom).",
    elastic_modulus: "Mechanical stiffness of the elemental solid: Bulk (compression), Young's (tension), or Shear modulus (GPa).",
    poissons_ratio: "Ratio of transverse contraction strain to longitudinal extension strain under uniaxial tension.",
    mohs_hardness: "Qualitative scratch-resistance scale from 1 (talc) to 10 (diamond).",
    speed_of_sound: "Longitudinal acoustic wave velocity through the elemental solid, liquid, or gas at standard conditions.",
    superconducting_tc: "Critical temperature (K) below which the element exhibits zero electrical resistance at ambient pressure.",
    density: "Mass per unit volume (g/cm³) of the element in its standard state near room temperature.",
    thermal_conductivity: "Ability of the material to conduct heat (W/(m·K)) at room temperature.",
    electrical_conductivity: "Ability of the material to conduct electric current (MS/m) at room temperature.",
    specific_heat_capacity: "Heat energy required to raise 1 gram of the element by 1 K at constant pressure.",
    molar_heat_capacity: "Heat energy required to raise 1 mole of the element by 1 K at constant pressure.",
    debye_temperature: "Characteristic temperature ΘD marking the highest phonon vibration frequency in a crystal; opens Debye Cv(T) in Explore.",
    fusion_heat: "Enthalpy of fusion (kJ/mol) required to melt 1 mole of the solid at its melting point.",
    evaporation_heat: "Enthalpy of vaporization (kJ/mol) required to boil 1 mole of the liquid at its boiling point.",
    heat_of_formation: "Standard enthalpy of formation of gaseous monatomic atoms from the element's reference state (kJ/mol).",
    work_function: "Minimum energy (eV) needed to remove an electron from the Fermi level of a solid surface into vacuum.",
    thermal_expansion: "Fractional change in linear length per kelvin of temperature increase (10⁻⁶ K⁻¹).",
    lattice_constant: "Conventional unit-cell edge length a (Å) of the ambient-pressure crystal structure.",
    lattice_structure: "Bravais lattice / structure type (e.g., FCC, BCC, HCP, Diamond) at ambient conditions.",
    space_group: "Hermann–Mauguin symmetry symbol and ITA number (1–230) of the ambient crystal structure, colored by parent Crystal System.",
    crystal_system: "One of the 7 crystallographic symmetry families (Cubic, Hexagonal, Trigonal, Tetragonal, Orthorhombic, Monoclinic, Triclinic).",
    magnetic_ordering: "Bulk magnetic behavior at room temperature (~298 K): Ferromagnetic, Antiferromagnetic, Paramagnetic, or Diamagnetic.",
    xray_energy: "Characteristic X-ray emission photon energy (Kα1 or Lα1 in keV) used in XRD, XRF, and EDX spectroscopy.",
    stable_isotopes_count: "Number of observationally stable (non-radioactive) isotopes for the element.",
    nmr_active: "Whether the element has naturally abundant spin-1/2 or quadrupolar nuclei suitable for NMR spectroscopy.",
    neutron_cross_section: "Thermal neutron (2200 m/s) absorption cross-section in barns (10⁻²⁴ cm²).",
    radioactivity: "Whether all known isotopes of the element are radioactive or at least one stable isotope exists.",
    alloy_compatibility: "Evaluates binary Hume–Rothery solid-solution rules and Miedema / regular-solution binary phase diagrams in the Explore tab.",
    miedema_molar_volume: "Molar volume (cm³/mol) parameterized for Miedema's semi-empirical alloy cohesion model.",
    miedema_electron_density: "Electron density at the Wigner–Seitz cell boundary (density units) used in Miedema alloy enthalpy calculations.",
    abundance_crust: "Average mass concentration of the element in Earth's continental crust (mg/kg).",
    abundance_sea: "Average dissolved concentration of the element in Earth's oceans (mg/L).",
    price_per_kg: "Approximate reference market price per kilogram of the pure element (USD/kg).",
    relative_supply_risk: "British Geological Survey (BGS) supply risk index (1–10) reflecting geographic concentration and substitutability.",
    recycling_rate: "Estimated end-of-life functional recycling rate (%) globally.",
    atomic_weight: "IUPAC standard atomic weight (unified atomic mass units, u) weighted by natural terrestrial isotopic abundance.",
    standard_phase: "Physical state of the element (Solid, Liquid, or Gas) at standard temperature and pressure (298 K, 1 atm).",
    block: "Periodic table orbital block (s, p, d, or f) corresponding to the highest-energy occupied subshell.",
    period: "Horizontal row (1–7) of the periodic table indicating the highest principal quantum number n.",
    discovery_year: "Historical year of the element's discovery or first isolation.",
  };

  // Properties where only a single element of focus is meaningful (no multi-select comparison)
  const SINGLE_SELECT_PROPS = new Set(["pourbaix_diagram"]);

  // Map main Property key -> contextual Explore view
  const PROP_TO_EXPLORE = {
    pourbaix_diagram: "pourbaix",
    phase_temp: "pt",
    phase_at_temp: "pt",
    evaporation_heat: "vapor",
    debye_temperature: "debye",
    specific_heat_capacity: "debye",
    molar_heat_capacity: "debye",
    ionization_energy: "ie",
    alloy_compatibility: "alloy",
    miedema_molar_volume: "alloy",
    miedema_electron_density: "alloy",
  };

  const VALID_TABS = ["inspector", "plots", "table", "explore"];
  const IS_NATIVE_SHELL = Boolean(window.webkit?.messageHandlers?.litept || window.pywebview?.api);
  let INIT = { ...BOOT.settings };
  if (!IS_NATIVE_SHELL) {
    try {
      const saved = JSON.parse(localStorage.getItem("litept_settings") || "null");
      if (saved && typeof saved === "object") INIT = { ...INIT, ...saved };
    } catch (_) {}
  }

  const DEFAULT_CMAP_KEYS = Object.keys(COLORMAPS);
  const DEFAULT_THEME_KEYS = ["Light", "Dark"];

  const initEnabledCmaps = Array.isArray(INIT.enabledColormaps) && INIT.enabledColormaps.length
    ? INIT.enabledColormaps
    : [...DEFAULT_CMAP_KEYS, ...Object.keys(INIT.customColormaps || {}).filter((k) => !DEFAULT_CMAP_KEYS.includes(k))];
  const initEnabledThemes = Array.isArray(INIT.enabledThemes) && INIT.enabledThemes.length
    ? INIT.enabledThemes
    : [...DEFAULT_THEME_KEYS, ...Object.keys(INIT.customThemes || {}).filter((k) => !DEFAULT_THEME_KEYS.includes(k))];

  const state = {
    category: "All",
    property: PROP_BY_KEY[INIT.property] ? INIT.property : "ionic_radius",
    propParams: (INIT.propParams && typeof INIT.propParams === "object") ? { ...INIT.propParams } : {},
    colormap: INIT.colormap || "viridis",
    reverseCmap: Boolean(INIT.reverseCmap),
    useColor: INIT.useColor !== undefined ? Boolean(INIT.useColor) : (INIT.vizMode !== "balls"),
    useSize: INIT.useSize !== undefined ? Boolean(INIT.useSize) : (INIT.vizMode === "balls" || INIT.vizMode === "hybrid"),
    sizeShape: ["sphere", "circle", "square", "bar", "diamond"].includes(INIT.sizeShape) ? INIT.sizeShape : (INIT.sizeStyle === "flat" ? "circle" : "sphere"),
    baseColorMode: ["series", "block", "accent", "custom"].includes(INIT.baseColorMode) ? INIT.baseColorMode : "series",
    baseColorCustom: INIT.baseColorCustom || "#3b82f6",
    logScale: Boolean(INIT.logScale),
    colorMin: "",
    colorMax: "",
    scopeMode: INIT.scopeMode === "subset" ? "subset" : "bulk",
    selectedZs: Array.isArray(INIT.selectedZs) ? INIT.selectedZs.filter((z) => BY_Z[z]) : [],
    inspectedZ: BY_Z[INIT.inspectedZ] ? INIT.inspectedZ : 26,
    sortMode: INIT.sortMode === "z" ? "z" : "value",
    themeMode: INIT.themeMode || "auto",
    activeTab: VALID_TABS.includes(INIT.activeTab) ? INIT.activeTab : "inspector",
    splitOpen: Boolean(INIT.splitOpen),
    splitTab: VALID_TABS.includes(INIT.splitTab) ? INIT.splitTab : "plots",
    dockPosition: INIT.dockPosition === "right" ? "right" : "bottom",
    panelSize: Number(INIT.panelSize) > 150 ? Number(INIT.panelSize) : 270,
    tableCols: Array.isArray(INIT.tableCols) ? INIT.tableCols.filter((k) => PROP_BY_KEY[k]) : [],
    inspFilter: "",
    // Composable filters
    fltPeriod: "",
    fltGroup: "",
    fltBlock: "",
    fltSeries: "",
    fltValMin: "",
    fltValMax: "",
    fltValCat: "",
    // Plots & Explore sub-states
    plotMode: ["bar", "scatter", "trend", "hist", "box"].includes(INIT.plotMode) ? INIT.plotMode : "bar",
    ptSubMode: "pt",
    scatterYCat: "All",
    scatterY: PROP_BY_KEY[INIT.scatterY] ? INIT.scatterY : "phase_temp",
    scatterLogX: Boolean(INIT.scatterLogX),
    scatterLogY: Boolean(INIT.scatterLogY),
    scatterColor: INIT.scatterColor || "family",
    scatterLabels: INIT.scatterLabels || "selected",
    scatterFitMode: INIT.scatterFitMode || (INIT.scatterFit === false ? "none" : "linear"),
    scatterScope: INIT.scatterScope === "all" ? "all" : "selected",
    scatterGrid: INIT.scatterGrid !== false,
    scatterIdentity: Boolean(INIT.scatterIdentity),
    scatterCrosshair: INIT.scatterCrosshair !== false,
    scatterRadius: Number(INIT.scatterRadius) || 3.8,
    scatterOpacity: Number(INIT.scatterOpacity) || 0.82,
    trendLogY: Boolean(INIT.trendLogY),
    trendLines: INIT.trendLines !== false,
    trendPeriods: INIT.trendPeriods !== false,
    histBins: Number(INIT.histBins) || 16,
    histLogX: Boolean(INIT.histLogX),
    boxGroupBy: ["series", "block", "period"].includes(INIT.boxGroupBy) ? INIT.boxGroupBy : "series",
    boxLogY: Boolean(INIT.boxLogY),
    boxShowPoints: INIT.boxShowPoints !== false,
    enabledColormaps: initEnabledCmaps,
    enabledThemes: initEnabledThemes,
    customColormaps: (INIT.customColormaps && typeof INIT.customColormaps === "object") ? { ...INIT.customColormaps } : {},
    customThemes: (INIT.customThemes && typeof INIT.customThemes === "object") ? { ...INIT.customThemes } : {},
    alloyView: INIT.alloyView === "phase" ? "phase" : "rules",
    alloyHostZ: BY_Z[INIT.alloyHostZ] ? INIT.alloyHostZ : null,
    alloySoluteZ: BY_Z[INIT.alloySoluteZ] ? INIT.alloySoluteZ : null,
    tableSortCol: "z",
    tableSortAsc: true,
    hoveredZ: null,
  };

  // ---- Persistence & Native Bridge ----
  let saveTimer = null;
  function persistSettings() {
    const payload = {
      property: state.property,
      propParams: state.propParams,
      colormap: state.colormap,
      reverseCmap: state.reverseCmap,
      useColor: state.useColor,
      useSize: state.useSize,
      sizeShape: state.sizeShape,
      baseColorMode: state.baseColorMode,
      baseColorCustom: state.baseColorCustom,
      logScale: state.logScale,
      scopeMode: state.scopeMode,
      selectedZs: state.selectedZs,
      inspectedZ: state.inspectedZ,
      sortMode: state.sortMode,
      themeMode: state.themeMode,
      activeTab: state.activeTab,
      splitOpen: state.splitOpen,
      splitTab: state.splitTab,
      dockPosition: state.dockPosition,
      panelSize: state.panelSize,
      tableCols: state.tableCols,
      plotMode: state.plotMode,
      scatterY: state.scatterY,
      scatterLogX: state.scatterLogX,
      scatterLogY: state.scatterLogY,
      scatterColor: state.scatterColor,
      scatterLabels: state.scatterLabels,
      scatterFitMode: state.scatterFitMode,
      scatterScope: state.scatterScope,
      scatterGrid: state.scatterGrid,
      scatterIdentity: state.scatterIdentity,
      scatterCrosshair: state.scatterCrosshair,
      scatterRadius: state.scatterRadius,
      scatterOpacity: state.scatterOpacity,
      trendLogY: state.trendLogY,
      trendLines: state.trendLines,
      trendPeriods: state.trendPeriods,
      histBins: state.histBins,
      histLogX: state.histLogX,
      boxGroupBy: state.boxGroupBy,
      boxLogY: state.boxLogY,
      boxShowPoints: state.boxShowPoints,
      enabledColormaps: state.enabledColormaps,
      enabledThemes: state.enabledThemes,
      customColormaps: state.customColormaps,
      customThemes: state.customThemes,
      alloyView: state.alloyView,
      alloyHostZ: state.alloyHostZ,
      alloySoluteZ: state.alloySoluteZ,
    };
    try { localStorage.setItem("litept_settings", JSON.stringify(payload)); } catch (_) {}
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

  function nativeExportFile(filename, content, encoding = "utf-8") {
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "export_file", filename, content, encoding }));
      setStatus(`Exporting ${filename}…`);
    } else if (window.pywebview?.api?.export_file) {
      window.pywebview.api.export_file(filename, content, encoding).then((ok) => { if (ok) setStatus(`Exported ${filename}`); });
    } else {
      const mime = filename.endsWith(".svg") ? "image/svg+xml" : (filename.endsWith(".png") ? "image/png" : (filename.endsWith(".json") ? "application/json" : "text/csv"));
      let blob;
      if (encoding === "base64") {
        const bin = atob(content);
        const arr = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
        blob = new Blob([arr], { type: mime });
      } else {
        blob = new Blob([content], { type: `${mime};charset=utf-8` });
      }
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
      setStatus(`Exported ${filename}`);
    }
  }

  function nativeExportCsv(filename, content) {
    nativeExportFile(filename, content, "utf-8");
  }

  function resolveExportBg(bgOpt) {
    const mode = bgOpt?.bgMode || "theme";
    if (mode === "transparent") return null;
    if (mode === "white") return "#FFFFFF";
    if (mode === "dark") return "#0B1220";
    if (mode === "custom") return bgOpt.customColor || "#FFFFFF";
    const cs = getComputedStyle(document.documentElement);
    return cs.getPropertyValue("--surface").trim() || "#FFFFFF";
  }

  function serializeSvgForExport(container, bgOpt = { bgMode: "theme" }) {
    const svg = container.querySelector("svg.diag-svg");
    if (!svg) return null;
    const cs = getComputedStyle(document.documentElement);
    const clone = svg.cloneNode(true);
    clone.querySelector(".diag-xhair")?.remove();
    clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    let raw = new XMLSerializer().serializeToString(clone);
    // Inline CSS variables so exported SVG/PNG renders identically in any external app
    const bg = resolveExportBg(bgOpt);
    const overrideLight = bgOpt?.bgMode === "white" || (bgOpt?.bgMode === "custom" && contrastText(bg || "#FFFFFF") === "#0F172A");
    const overrideDark = bgOpt?.bgMode === "dark" || (bgOpt?.bgMode === "custom" && contrastText(bg || "#0B1220") === "#FFFFFF");
    raw = raw.replace(/var\((--[a-zA-Z0-9-]+)\)/g, (_, v) => {
      if (overrideLight) {
        if (v === "--text") return "#0F172A";
        if (v === "--text-muted") return "#475569";
        if (v === "--border" || v === "--border-strong") return "#CBD5E1";
        if (v === "--surface" || v === "--bg") return bg || "#FFFFFF";
      } else if (overrideDark) {
        if (v === "--text") return "#F1F5F9";
        if (v === "--text-muted") return "#94A3B8";
        if (v === "--border" || v === "--border-strong") return "#334155";
        if (v === "--surface" || v === "--bg") return bg || "#0B1220";
      }
      return cs.getPropertyValue(v).trim() || "#94A3B8";
    });
    if (bg) {
      raw = raw.replace(/(<svg[^>]*>)/, `$1<rect width="100%" height="100%" fill="${bg}"/>`);
    }
    return raw;
  }

  // ---- Unified Tabbed Export Modal ----
  const expState = {
    title: "Export",
    tabs: [],
    activeIdx: 0,
    bgMode: "theme",
    customColor: "#ffffff",
    scale: 2,
  };

  function updateExportModalUI() {
    const tab = expState.tabs[expState.activeIdx];
    if (!tab) return;

    const tabsBar = $("exp-tabs-bar");
    tabsBar.innerHTML = expState.tabs.map((t, i) =>
      `<button type="button" class="tab-btn${i === expState.activeIdx ? " active" : ""}" data-ei="${i}">${esc(t.label)}</button>`
    ).join("");
    tabsBar.querySelectorAll(".tab-btn").forEach((b) => b.addEventListener("click", () => {
      expState.activeIdx = Number(b.dataset.ei);
      updateExportModalUI();
    }));

    $("exp-modal-title").textContent = expState.title;
    $("exp-modal-subtitle").textContent = tab.subtitle || "";

    const isImg = tab.kind === "svg" || tab.kind === "png";
    $("exp-img-opts").classList.toggle("hidden", !isImg);
    $("exp-res-row").classList.toggle("hidden", tab.kind !== "png");
    $("exp-data-info").classList.toggle("hidden", isImg);
    if (!isImg) {
      $("exp-data-info").innerHTML = tab.infoHtml || "";
    }

    if (isImg) {
      document.querySelectorAll("#exp-scale-group .seg-btn").forEach((b) => b.classList.toggle("active", Number(b.dataset.scale) === expState.scale));
      $("exp-bg-select").value = expState.bgMode;
      $("exp-bg-custom").classList.toggle("hidden", expState.bgMode !== "custom");
      $("exp-bg-custom").value = expState.customColor;
      $("exp-dims-lbl").textContent = `${Math.round((tab.baseW || 700) * expState.scale)} × ${Math.round((tab.baseH || 340) * expState.scale)} px`;
    }

    const copyBtn = $("exp-copy-btn");
    copyBtn.classList.toggle("hidden", !tab.onCopy);
    copyBtn.textContent = tab.copyLabel || "Copy to Clipboard";

    $("exp-confirm-btn").textContent = tab.confirmLabel || "⤓ Download";
  }

  function openExportModal({ title, tabs }) {
    expState.title = title;
    expState.tabs = tabs;
    expState.activeIdx = 0;
    updateExportModalUI();
    $("export-img-modal").classList.remove("hidden");
  }

  function openImageExportModal({ title, baseName, buildSvg, baseW = 700, baseH = 340 }) {
    openExportModal({
      title,
      tabs: [
        {
          label: "SVG (Vector)",
          kind: "svg",
          subtitle: `${baseName}.svg — scalable vector graphic`,
          baseW,
          baseH,
          onConfirm: () => {
            const raw = buildSvg({ bgMode: expState.bgMode, customColor: expState.customColor });
            if (!raw) { setStatus("Nothing to export."); return; }
            nativeExportFile(`${baseName}.svg`, raw, "utf-8");
          },
        },
        {
          label: "PNG (Raster)",
          kind: "png",
          subtitle: `${baseName}.png — high-resolution raster image`,
          baseW,
          baseH,
          onConfirm: () => {
            const raw = buildSvg({ bgMode: expState.bgMode, customColor: expState.customColor });
            if (!raw) { setStatus("Nothing to export."); return; }
            const w = Math.round(baseW * expState.scale);
            const h = Math.round(baseH * expState.scale);
            const img = new Image();
            img.onload = () => {
              const canvas = document.createElement("canvas");
              canvas.width = w;
              canvas.height = h;
              canvas.getContext("2d").drawImage(img, 0, 0, w, h);
              nativeExportFile(`${baseName}.png`, canvas.toDataURL("image/png").split(",")[1], "base64");
            };
            img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(raw);
          },
        },
      ],
    });
  }

  function createExportButton(onClick, title = "Export") {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn small";
    btn.textContent = "⤓ Export";
    btn.title = title;
    btn.addEventListener("click", onClick);
    return btn;
  }

  // ---- Standardized 18x10 Publication-Grade Periodic Table SVG/PNG Exporter ----
  function buildStandardizedPeriodicTableSvg(bgOpt = { bgMode: "theme" }) {
    const cs = getComputedStyle(document.documentElement);
    const cssVar = (v, fb) => cs.getPropertyValue(v).trim() || fb;
    const mode = bgOpt?.bgMode || "theme";
    let bgPage = cssVar("--bg", "#0B1220");
    let bgCard = cssVar("--surface", "#131D31");
    let fgText = cssVar("--text", "#F1F5F9");
    let fgMuted = cssVar("--text-muted", "#94A3B8");
    let borderCol = cssVar("--border-strong", "#3B4E6E");
    const accent = cssVar("--accent", "#3B82F6");
    let emptyBg = cssVar("--tile-empty", "#1E293B");
    let emptyFg = cssVar("--tile-empty-fg", "#64748B");
    let dimBg = cssVar("--tile-dim", "#11192B");
    let dimFg = cssVar("--tile-dim-fg", "#475569");
    let ballBg = cssVar("--ball-bg", "#0F172A");

    if (mode === "white") {
      bgPage = "#FFFFFF"; bgCard = "#FFFFFF"; fgText = "#0F172A"; fgMuted = "#475569";
      borderCol = "#CBD5E1"; emptyBg = "#E2E8F0"; emptyFg = "#64748B"; dimBg = "#F1F5F9"; dimFg = "#94A3B8"; ballBg = "#F8FAFC";
    } else if (mode === "dark") {
      bgPage = "#0B1220"; bgCard = "#131D31"; fgText = "#F1F5F9"; fgMuted = "#94A3B8";
      borderCol = "#3B4E6E"; emptyBg = "#1E293B"; emptyFg = "#64748B"; dimBg = "#11192B"; dimFg = "#475569"; ballBg = "#0F172A";
    } else if (mode === "custom") {
      const c = bgOpt.customColor || "#FFFFFF";
      const isLight = contrastText(c) === "#0F172A";
      bgPage = c; bgCard = c;
      fgText = isLight ? "#0F172A" : "#F1F5F9";
      fgMuted = isLight ? "#475569" : "#CBD5E1";
      borderCol = isLight ? "#CBD5E1" : "#475569";
      emptyBg = isLight ? "#E2E8F0" : "#1E293B";
      emptyFg = isLight ? "#64748B" : "#94A3B8";
      ballBg = c;
    }

    const W = 1800, H = 1020;
    const padX = 36, padY = 36, gap = 8, fGap = 24;
    const tileW = (W - 2 * padX - 17 * gap) / 18;
    const tileH = (H - 2 * padY - 9 * gap - fGap) / 10;

    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";
    const subActive = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const selSet = new Set(state.selectedZs);
    const [vmin, vmax] = activeBounds(prop);
    const catColors = isNum ? {} : getCategoryColors(prop);
    const useBalls = isNum && state.useSize;
    const useColor = isNum && state.useColor;

    let parts = [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">`,
    ];
    if (mode !== "transparent") {
      parts.push(`<rect width="${W}" height="${H}" fill="${bgPage}"/>`);
      parts.push(`<rect x="14" y="14" width="${W - 28}" height="${H - 28}" rx="16" fill="${bgCard}" stroke="${borderCol}" stroke-width="1.5"/>`);
    }

    // Placeholders 57-71 & 89-103 + La-Lu / Ac-Lr labels
    const cellXY = (r, c) => [padX + c * (tileW + gap), padY + r * (tileH + gap) + (r >= 8 ? fGap : 0)];
    for (const [r, txt] of [[5, "57–71"], [6, "89–103"]]) {
      const [x, y] = cellXY(r, 2);
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${tileW.toFixed(1)}" height="${tileH.toFixed(1)}" rx="7" fill="${mode === "transparent" ? "none" : bgPage}" stroke="${borderCol}" stroke-dasharray="4,4"/>`);
      parts.push(`<text x="${(x + tileW / 2).toFixed(1)}" y="${(y + tileH / 2 + 5).toFixed(1)}" text-anchor="middle" fill="${fgMuted}" font-size="14" font-weight="600">${txt}</text>`);
    }
    for (const [r, txt] of [[8, "La–Lu"], [9, "Ac–Lr"]]) {
      const [x, y] = cellXY(r, 2);
      parts.push(`<text x="${(x + tileW / 2).toFixed(1)}" y="${(y + tileH / 2 + 5).toFixed(1)}" text-anchor="middle" fill="${fgMuted}" font-size="15" font-weight="600">${txt}</text>`);
    }

    // Legend in s/p-block gap (cols 2..11, rows 0..2)
    const [lx, ly] = cellXY(0, 2.3);
    const lw = 9.4 * (tileW + gap);
    const availCount = ELEMENTS.filter((e) => { const v = resolveValue(e, prop).value; return v != null && v !== ""; }).length;
    const scope = subActive ? `Selected (${state.selectedZs.length})` : `All Elements (${availCount} with data)`;
    const title = `${prop.short}${prop.unit ? ` (${prop.unit})` : ""}${activeParamSubtitle(prop)} — ${scope}${isNum && state.logScale ? " · Log10" : ""}`;
    parts.push(`<text x="${(lx + lw / 2).toFixed(1)}" y="${(ly + 32).toFixed(1)}" text-anchor="middle" fill="${fgText}" font-size="22" font-weight="700">${esc(title)}</text>`);

    if (!isNum) {
      const entries = Object.entries(catColors);
      const colsN = Math.min(5, Math.max(2, entries.length));
      const cw = lw / colsN;
      entries.forEach(([cat, col], i) => {
        const rr = Math.floor(i / colsN), cc = i % colsN;
        const bx = lx + cc * cw + 12, by = ly + 58 + rr * 28;
        parts.push(`<rect x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="16" height="16" rx="3" fill="${col}"/>`);
        parts.push(`<text x="${(bx + 24).toFixed(1)}" y="${(by + 13).toFixed(1)}" fill="${fgText}" font-size="15">${esc(cat)}</text>`);
      });
    } else if (vmin != null && vmax != null) {
      const bx = lx + 60, bw = lw - 120, by = ly + 56, bh = 24;
      const gradId = "ptGrad";
      const stops = Array.from({ length: 16 }, (_, i) => `<stop offset="${(i / 15 * 100).toFixed(1)}%" stop-color="${interpolateCmap(state.colormap, i / 15)}"/>`).join("");
      parts.push(`<defs><linearGradient id="${gradId}" x1="0" y1="0" x2="1" y2="0">${stops}</linearGradient></defs>`);
      parts.push(`<rect x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh}" rx="5" fill="url(#${gradId})" stroke="${borderCol}"/>`);
      for (let i = 0; i <= 4; i++) {
        const f = i / 4;
        const val = state.logScale && vmin > 0 && vmax > 0 ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin))) : vmin + f * (vmax - vmin);
        parts.push(`<text x="${(bx + f * bw).toFixed(1)}" y="${(by + bh + 22).toFixed(1)}" text-anchor="middle" fill="${fgMuted}" font-size="15">${esc(fmtNum(val, prop.decimals))}</text>`);
      }
    }

    // Element tiles
    for (const e of ELEMENTS) {
      const [x, y] = cellXY(e.row, e.col);
      const isSel = selSet.has(e.z);
      const raw = resolveValue(e, prop).value;
      let fill = emptyBg, fg = emptyFg, ballHtml = "";
      const vtxt = raw == null || raw === "" ? "—" : (isSG ? e.space_group_hm : (isNum ? fmtNum(raw, prop.decimals) : String(raw).slice(0, 7)));

      if (subActive && !isSel) { fill = dimBg; fg = dimFg; }
      else if (raw != null && raw !== "") {
        if (!isNum) {
          fill = catColors[isSG ? e.crystal_system : String(raw)] || "#64748B";
          fg = contrastText(fill);
        } else {
          const t = normalizeVal(raw, vmin, vmax, state.logScale);
          if (t != null) {
            if (!useBalls) {
              fill = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
              fg = contrastText(fill);
            } else {
              fill = mode === "transparent" ? "none" : ballBg; fg = fgText;
              const bCol = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
              const sFrac = 0.28 + 0.60 * Math.sqrt(t);
              if (state.sizeShape === "bar") {
                const bh = tileH * (0.15 + 0.85 * t);
                ballHtml = `<rect x="${x.toFixed(1)}" y="${(y + tileH - bh).toFixed(1)}" width="${tileW.toFixed(1)}" height="${bh.toFixed(1)}" rx="4" fill="${bCol}" opacity="0.72"/>`;
              } else if (state.sizeShape === "square") {
                const sz = tileH * sFrac;
                ballHtml = `<rect x="${(x + (tileW - sz) / 2).toFixed(1)}" y="${(y + (tileH - sz) / 2).toFixed(1)}" width="${sz.toFixed(1)}" height="${sz.toFixed(1)}" rx="5" fill="${bCol}" opacity="0.78"/>`;
              } else if (state.sizeShape === "diamond") {
                const sz = tileH * sFrac * 0.76;
                const cx = x + tileW / 2, cy = y + tileH / 2;
                ballHtml = `<rect x="${(cx - sz / 2).toFixed(1)}" y="${(cy - sz / 2).toFixed(1)}" width="${sz.toFixed(1)}" height="${sz.toFixed(1)}" rx="3" fill="${bCol}" opacity="0.78" transform="rotate(45 ${cx.toFixed(1)} ${cy.toFixed(1)})"/>`;
              } else {
                const rad = (tileH * sFrac) / 2;
                ballHtml = `<circle cx="${(x + tileW / 2).toFixed(1)}" cy="${(y + tileH / 2).toFixed(1)}" r="${rad.toFixed(1)}" fill="${bCol}" opacity="0.82"/>`;
              }
            }
          }
        }
      }

      const stroke = isSel ? accent : borderCol;
      const sw = isSel ? 2.8 : 1.0;
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${tileW.toFixed(1)}" height="${tileH.toFixed(1)}" rx="7" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`);
      if (ballHtml) parts.push(ballHtml);
      parts.push(`<text x="${(x + 7).toFixed(1)}" y="${(y + 18).toFixed(1)}" fill="${fg}" font-size="13" font-weight="600" opacity="0.85">${e.z}</text>`);
      parts.push(`<text x="${(x + tileW / 2).toFixed(1)}" y="${(y + tileH * 0.56).toFixed(1)}" text-anchor="middle" fill="${fg}" font-size="24" font-weight="800">${e.symbol}</text>`);
      parts.push(`<text x="${(x + tileW / 2).toFixed(1)}" y="${(y + tileH - 8).toFixed(1)}" text-anchor="middle" fill="${fg}" font-size="13" font-weight="500">${esc(vtxt)}</text>`);
    }

    parts.push(`<text x="${W - 28}" y="${H - 22}" text-anchor="end" fill="${fgMuted}" font-size="13">Generated by LitePT v${BOOT.version}</text>`);
    parts.push(`</svg>`);
    return parts.join("");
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
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));

  function rgbToHex(r, g, b) { return "#" + [r, g, b].map((c) => c.toString(16).padStart(2, "0")).join(""); }
  function hexToRgb(hex) { const h = hex.replace("#", ""); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }

  function interpolateCmap(name, t) {
    const stops = (previewCmap && previewCmap.name === name ? previewCmap.stops : null) || COLORMAPS[name] || COLORMAPS.viridis;
    const raw = state.reverseCmap ? 1 - Number(t) : Number(t);
    const x = Math.max(0, Math.min(1, raw));
    for (let i = 0; i < stops.length - 1; i++) {
      const [t0, c0] = stops[i], [t1, c1] = stops[i + 1];
      if (x <= t1) {
        const f = t1 === t0 ? 0 : (x - t0) / (t1 - t0);
        return rgbToHex(Math.round(c0[0] + f * (c1[0] - c0[0])), Math.round(c0[1] + f * (c1[1] - c0[1])), Math.round(c0[2] + f * (c1[2] - c0[2])));
      }
    }
    const last = stops[stops.length - 1][1];
    return rgbToHex(last[0], last[1], last[2]);
  }

  function contrastText(bgHex) {
    const [r, g, b] = hexToRgb(bgHex);
    const lin = (c) => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); };
    return (0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)) > 0.36 ? "#0F172A" : "#FFFFFF";
  }

  function computeBounds(values, logScale, clipLow, clipHigh, symZero) {
    let clean = values.filter((v) => v != null && !Number.isNaN(Number(v))).map(Number);
    if (logScale) clean = clean.filter((v) => v > 0);
    if (!clean.length) return [null, null];
    clean.sort((a, b) => a - b);
    const loPct = Math.max(0, Math.min(49, Number(clipLow) || 0));
    const hiPct = Math.max(loPct + 1, Math.min(100, Number(clipHigh) || 100));
    let vmin = clean[0], vmax = clean[clean.length - 1];
    if ((loPct > 0 || hiPct < 100) && clean.length >= 4) {
      vmin = clean[Math.max(0, Math.round((loPct / 100) * (clean.length - 1)))];
      vmax = clean[Math.min(clean.length - 1, Math.round((hiPct / 100) * (clean.length - 1)))];
    }
    if (symZero && !logScale) { const m = Math.max(Math.abs(vmin), Math.abs(vmax)); vmin = -m; vmax = m; }
    if (vmin === vmax) {
      if (logScale && vmin > 0) { vmin *= 0.5; vmax *= 2.0; }
      else { const pad = vmin !== 0 ? Math.abs(vmin) * 0.1 : 1.0; vmin -= pad; vmax += pad; }
    }
    return [vmin, vmax];
  }

  function normalizeVal(val, vmin, vmax, logScale) {
    if (val == null || vmin == null || vmax == null) return null;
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
    if (val == null || val === "") return "—";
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

  const SERIES_LIST = [...new Set(ELEMENTS.map((e) => e.category).filter(Boolean))].sort();
  const SERIES_COLOR = Object.fromEntries(SERIES_LIST.map((s, i) => [s, CAT_PALETTE[i % CAT_PALETTE.length]]));
  const BLOCK_COLORS = { s: "#2563EB", p: "#10B981", d: "#F59E0B", f: "#A855F7" };
  const ANION_ZS = new Set([1, 6, 7, 8, 9, 15, 16, 17, 34, 35, 52, 53]);

  function getBaseColor(e) {
    if (state.baseColorMode === "block") return BLOCK_COLORS[e.block] || "#64748B";
    if (state.baseColorMode === "accent") {
      return getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#3B82F6";
    }
    if (state.baseColorMode === "custom") return state.baseColorCustom || "#3B82F6";
    return SERIES_COLOR[e.category] || "#3B82F6";
  }

  function getCategoryColors(prop) {
    if (prop.key === "phase_at_temp" || prop.key === "standard_phase") return { Solid: "#3B82F6", Liquid: "#F59E0B", Gas: "#EF4444" };
    if (prop.key === "pourbaix_diagram") return { Available: "#0D9488" };
    if (prop.key === "alloy_compatibility") return { Miedema: "#2563EB", "Hume-Rothery": "#0D9488" };
    if (prop.type === "space_group" || prop.key === "crystal_system") return CRYSTAL_SYSTEM_COLORS;
    const cats = [...new Set(ELEMENTS.map((e) => e[prop.key]).filter((v) => v != null && v !== "").map(String))].sort();
    return Object.fromEntries(cats.map((c, i) => [c, CAT_PALETTE[i % CAT_PALETTE.length]]));
  }

  function setStatus(msg) { $("status-text").textContent = msg; }

  // ---- Theme & Colormap Controls Sync (supports adding/removing defaults too) ----
  const CUSTOM_THEME_VARS = ["--bg", "--surface", "--surface-alt", "--border", "--border-strong", "--text", "--text-muted", "--accent", "--accent-soft", "--ball-bg"];

  function themeKeyToMode(name) {
    if (name === "Light") return "light";
    if (name === "Dark") return "dark";
    return `custom:${name}`;
  }

  function syncCustomPacksToControls() {
    for (const [k, v] of Object.entries(BUILTIN_CMAPS)) COLORMAPS[k] = v.stops;
    Object.assign(COLORMAPS, state.customColormaps);

    const enabledCmaps = state.enabledColormaps.filter((k) => COLORMAPS[k]);
    if (!enabledCmaps.length) enabledCmaps.push("viridis");
    state.enabledColormaps = enabledCmaps;
    if (!enabledCmaps.includes(state.colormap)) state.colormap = enabledCmaps[0];

    const cmapSel = $("cmap-select");
    if (cmapSel) {
      cmapSel.innerHTML = enabledCmaps.map((n) => `<option value="${esc(n)}">${esc(n)}</option>`).join("");
      cmapSel.value = state.colormap;
    }

    const enabledThemes = state.enabledThemes.filter((k) => BUILTIN_THEMES[k] || state.customThemes[k]);
    if (!enabledThemes.length) enabledThemes.push("Dark");
    state.enabledThemes = enabledThemes;

    const validModes = new Set(["auto", ...enabledThemes.map(themeKeyToMode)]);
    if (!validModes.has(state.themeMode)) state.themeMode = themeKeyToMode(enabledThemes[0]);

    const themeSel = $("theme-select");
    if (themeSel) {
      themeSel.innerHTML = `
        <option value="auto">Auto (OS)</option>
        ${enabledThemes.map((n) => `<option value="${esc(themeKeyToMode(n))}">${esc(n)}</option>`).join("")}
      `;
      themeSel.value = state.themeMode;
    }
  }

  const mqlDark = window.matchMedia("(prefers-color-scheme: dark)");
  let previewThemeObj = null;
  let previewCmap = null;

  function applyTheme() {
    const root = document.documentElement;
    CUSTOM_THEME_VARS.forEach((v) => root.style.removeProperty(v));
    let isDark = false;
    const tObj = previewThemeObj || (state.themeMode.startsWith("custom:") ? (BUILTIN_THEMES[state.themeMode.slice(7)] || state.customThemes[state.themeMode.slice(7)]) : null);
    if (tObj && !tObj.builtinCss) {
      isDark = Boolean(tObj.dark);
      root.setAttribute("data-theme", isDark ? "dark" : "light");
      for (const [k, v] of Object.entries(tObj.vars || {})) root.style.setProperty(k, v);
    } else if (tObj && tObj.builtinCss) {
      isDark = Boolean(tObj.dark);
      root.setAttribute("data-theme", isDark ? "dark" : "light");
    } else {
      isDark = state.themeMode === "dark" || (state.themeMode === "auto" && mqlDark.matches);
      root.setAttribute("data-theme", isDark ? "dark" : "light");
    }
    if (window.webkit?.messageHandlers?.litept) {
      window.webkit.messageHandlers.litept.postMessage(JSON.stringify({ action: "set_theme", dark: isDark }));
    }
  }
  mqlDark.addEventListener("change", () => { if (state.themeMode === "auto") applyTheme(); });

  // ---- Property & Parameter Resolution ----
  function currentProp() { return PROP_BY_KEY[state.property] || PROPERTIES[0]; }

  function getPropParams(prop) {
    const saved = state.propParams[prop.key] || {};
    const out = {};
    for (const pdef of prop.params || []) {
      const val = saved[pdef.id];
      const valid = !pdef.options?.length || pdef.options.some((o) => o.value === val);
      out[pdef.id] = (val != null && valid) ? val : pdef.default;
    }
    return out;
  }

  function resolveValue(elem, prop) {
    if (!prop.params || !prop.params.length) {
      if (prop.key === "std_reduction_potential") return { value: elem[prop.key], meta: elem.redox_couple || "" };
      if (prop.key === "nmr_active") return { value: elem[prop.key], meta: elem.nmr_isotope || "" };
      return { value: elem[prop.key], meta: "" };
    }
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      return { value: elem[pvals[prop.params[0].id]], meta: "" };
    }
    if (prop.param_kind === "temperature") {
      const T = Number(pvals.temp_k ?? 298);
      const tm = elem.melting_point, tb = elem.boiling_point;
      if (tb != null && T >= tb) return { value: "Gas", meta: `${T} K` };
      if (tm != null && T >= tm) return { value: "Liquid", meta: `${T} K` };
      if (tm != null || tb != null) return { value: "Solid", meta: `${T} K` };
      return { value: null, meta: "" };
    }
    if (prop.param_kind === "ionic") {
      const { kind, coord, charge, spin } = pvals;
      const valIdx = kind === "crystal" ? 4 : 3;
      if (kind === "ionic" && coord === "auto" && charge === "common" && spin === "HS") {
        return { value: elem.ionic_radius ?? null, meta: elem.ionic_radius_state || "" };
      }
      const rows = elem.ionic_radii;
      if (!Array.isArray(rows) || !rows.length) return { value: null, meta: "" };
      let cand = rows.filter((r) => r[valIdx] != null);
      if (charge !== "common") cand = cand.filter((r) => r[0] === Number(charge));
      if (coord !== "auto") cand = cand.filter((r) => r[1] === coord);
      if (!cand.length) return { value: null, meta: "" };
      const spinPref = cand.filter((r) => r[2] === spin || r[2] === "");
      if (spinPref.length) cand = spinPref;
      if (charge === "common" && ANION_ZS.has(elem.z)) {
        const anions = cand.filter((r) => r[0] < 0);
        if (anions.length) cand = anions;
      }
      const score = (r) => (r[1] === "VI" ? 0 : (["IV", "VIII"].includes(r[1]) ? 1 : 2)) * 10000 + (r[5] ? 0 : 1) * 1000 + (r[2] === spin ? 0 : (r[2] === "" ? 1 : 2)) * 100 + Math.abs(r[0]);
      let best = cand[0], bestScore = score(best);
      for (let i = 1; i < cand.length; i++) { const sc = score(cand[i]); if (sc < bestScore) { best = cand[i]; bestScore = sc; } }
      return { value: best[valIdx], meta: `${best[0] >= 0 ? "+" : ""}${best[0]} (${best[1]}${best[2] ? " " + best[2] : ""})` };
    }
    return { value: elem[prop.key], meta: "" };
  }

  function activeParamSubtitle(prop) {
    if (!prop.params || !prop.params.length) return "";
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      const opt = prop.params[0].options.find((o) => o.value === pvals[prop.params[0].id]);
      return opt ? ` · ${opt.label}` : "";
    }
    if (prop.param_kind === "temperature") return ` · ${Number(pvals.temp_k ?? 298)} K`;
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

  let autoColorMeta = { vmin: 0, vmax: 100, step: 1 };

  function activeBounds(prop) {
    if (prop.type !== "numeric") return [null, null];
    const sub = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const pool = sub ? state.selectedZs.map((z) => BY_Z[z]) : ELEMENTS;
    const vals = pool.map((e) => resolveValue(e, prop).value).filter((v) => v != null);
    let [vmin, vmax] = computeBounds(vals, state.logScale, 0, 100, Boolean(prop.signed) && (state.colormap === "bwr" || state.colormap === "coolwarm"));
    if (vmin != null && vmax != null) {
      autoColorMeta = { vmin, vmax, step: computeSmartStep(vmin, vmax) };
    }
    if (state.useColor) {
      const hasMin = state.colorMin !== "" && !Number.isNaN(Number(state.colorMin));
      const hasMax = state.colorMax !== "" && !Number.isNaN(Number(state.colorMax));
      if (hasMin) {
        const n = Number(state.colorMin);
        if (!state.logScale || n > 0) vmin = n;
      }
      if (hasMax) {
        const n = Number(state.colorMax);
        if (!state.logScale || n > 0) vmax = n;
      }
    }
    if (vmin != null && vmax != null && vmin >= vmax) {
      vmax = vmin + (Math.abs(vmin) * 0.1 || 1);
    }
    return [vmin, vmax];
  }

  // ---- Static Controls Init ----
  function populatePropertySelect() {
    const propSelect = $("prop-select");
    const list = state.category === "All"
      ? PROPERTIES
      : PROPERTIES.filter((p) => p.group === state.category);
    propSelect.innerHTML = "";
    for (const p of list) {
      const opt = document.createElement("option");
      opt.value = p.key;
      const suffix = p.unit ? ` (${p.unit})` : (p.type !== "numeric" ? " · Discrete" : "");
      opt.textContent = `${p.short}${suffix}`;
      opt.title = PROP_DESCRIPTIONS[p.key] || p.label;
      propSelect.appendChild(opt);
    }
    if (list.some((p) => p.key === state.property)) {
      propSelect.value = state.property;
    } else if (list.length) {
      state.property = list[0].key;
      propSelect.value = state.property;
    }
  }

  function updatePropInfoTooltip(prop) {
    const tip = $("prop-info-tip");
    if (!tip) return;
    const desc = PROP_DESCRIPTIONS[prop.key] || `${prop.short} (${prop.group} property).`;
    const unit = prop.unit ? ` (${prop.unit})` : "";
    tip.innerHTML = `<strong>${esc(prop.short)}${esc(unit)}</strong><br/>${esc(desc)}`;
  }

  function matchesValueFilter(e) {
    const prop = currentProp();
    if (prop.type === "numeric") {
      const hasMin = state.fltValMin !== "" && !Number.isNaN(Number(state.fltValMin));
      const hasMax = state.fltValMax !== "" && !Number.isNaN(Number(state.fltValMax));
      if (!hasMin && !hasMax) return true;
      const v = resolveValue(e, prop).value;
      if (v == null || Number.isNaN(Number(v))) return false;
      const nv = Number(v);
      if (hasMin && nv < Number(state.fltValMin)) return false;
      if (hasMax && nv > Number(state.fltValMax)) return false;
      return true;
    }
    if (!state.fltValCat) return true;
    const raw = prop.type === "space_group" ? e.crystal_system : resolveValue(e, prop).value;
    return String(raw ?? "") === state.fltValCat;
  }

  let valFilterMeta = { dataMin: 0, dataMax: 100, step: 1 };

  function computeSmartStep(minV, maxV) {
    const span = Math.abs(maxV - minV);
    if (!span || !Number.isFinite(span)) return 1;
    const raw = span / 40;
    const exp = Math.floor(Math.log10(raw));
    const mag = Math.pow(10, exp);
    const norm = raw / mag;
    const nice = norm < 1.5 ? 1 : (norm < 3.5 ? 2 : (norm < 7.5 ? 5 : 10));
    return Number((nice * mag).toPrecision(2));
  }

  function updateValueFilterUI() {
    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const btn = $("flt-val-btn");
    if (!btn) return;
    $("flt-val-num-wrap").classList.toggle("hidden", !isNum);
    $("flt-val-cat-wrap").classList.toggle("hidden", isNum);
    if (isNum) {
      $("flt-val-title").textContent = `${prop.short}${prop.unit ? ` (${prop.unit})` : ""}`;
      const vals = ELEMENTS.map((e) => resolveValue(e, prop).value).filter((v) => v != null && !Number.isNaN(Number(v))).map(Number);
      const dMin = vals.length ? Math.min(...vals) : 0;
      const dMax = vals.length ? Math.max(...vals) : 100;
      const step = computeSmartStep(dMin, dMax);
      valFilterMeta = { dataMin: dMin, dataMax: dMax, step };
      const minEl = $("flt-val-min"), maxEl = $("flt-val-max");
      minEl.step = String(step);
      maxEl.step = String(step);
      minEl.placeholder = vals.length ? fmtNum(dMin, prop.decimals) : "Min";
      maxEl.placeholder = vals.length ? fmtNum(dMax, prop.decimals) : "Max";
      const lo = state.fltValMin, hi = state.fltValMax;
      if (lo !== "" && hi !== "") btn.textContent = `Val: ${lo}–${hi} ▾`;
      else if (lo !== "") btn.textContent = `Val: ≥ ${lo} ▾`;
      else if (hi !== "") btn.textContent = `Val: ≤ ${hi} ▾`;
      else btn.textContent = "Value ▾";
      btn.classList.toggle("active-flt", lo !== "" || hi !== "");
    } else {
      const cats = Object.keys(getCategoryColors(prop));
      const sel = $("flt-val-cat");
      sel.innerHTML = `<option value="">Any Value</option>` + cats.map((c) => `<option value="${esc(c)}"${c === state.fltValCat ? " selected" : ""}>${esc(c)}</option>`).join("");
      btn.textContent = state.fltValCat ? `Val: ${state.fltValCat.slice(0, 10)} ▾` : "Value ▾";
      btn.classList.toggle("active-flt", Boolean(state.fltValCat));
    }
  }

  function updateFilterOptions() {
    const matchesExcept = (skipField) => ELEMENTS.filter((e) => {
      if (skipField !== "period" && state.fltPeriod && String(e.period) !== state.fltPeriod) return false;
      if (skipField !== "group" && state.fltGroup && String(e.group_id ?? "") !== state.fltGroup) return false;
      if (skipField !== "block" && state.fltBlock && String(e.block) !== state.fltBlock) return false;
      if (skipField !== "series" && state.fltSeries && String(e.category) !== state.fltSeries) return false;
      if (!matchesValueFilter(e)) return false;
      return true;
    });

    const syncSelect = (id, skipField, getVal, labelPrefix) => {
      const sel = $(id);
      const pool = matchesExcept(skipField);
      const counts = new Map();
      for (const e of pool) {
        const v = String(getVal(e) ?? "");
        if (v) counts.set(v, (counts.get(v) || 0) + 1);
      }
      for (const opt of sel.options) {
        if (!opt.value) continue;
        const c = counts.get(opt.value) || 0;
        opt.disabled = c === 0;
        const base = opt.dataset.base || opt.textContent;
        opt.dataset.base = base;
        opt.textContent = c > 0 ? `${base} (${c})` : `${base} (0)`;
      }
    };

    syncSelect("flt-period", "period", (e) => e.period, "Period");
    syncSelect("flt-group", "group", (e) => e.group_id, "Group");
    syncSelect("flt-block", "block", (e) => e.block, "Block");
    syncSelect("flt-series", "series", (e) => e.category, "Series");
  }

  function initControls() {
    const groups = [...new Set(PROPERTIES.map((p) => p.group))];
    const catSelect = $("cat-select");
    catSelect.innerHTML = `<option value="All">All Categories</option>` + groups.map((g) => `<option value="${esc(g)}">${esc(g.replace(/\s*&\s*/g, " / "))}</option>`).join("");
    catSelect.value = state.category;
    populatePropertySelect();

    syncCustomPacksToControls();
    $("use-color-chk").checked = state.useColor;
    $("use-size-chk").checked = state.useSize;
    $("size-shape-select").value = state.sizeShape;
    $("base-color-select").value = state.baseColorMode;
    $("base-color-custom").value = state.baseColorCustom;
    $("log-chk").checked = state.logScale;
    $("reverse-cmap-chk").checked = state.reverseCmap;

    // Populate Composable Filter dropdowns (Group 1..18 & Series)
    const fltGroup = $("flt-group");
    fltGroup.innerHTML = `<option value="">Group: All</option>` + Array.from({ length: 18 }, (_, i) => `<option value="${i + 1}">Group ${i + 1}</option>`).join("");
    const fltSeries = $("flt-series");
    fltSeries.innerHTML = `<option value="">Series: All</option>` + SERIES_LIST.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("");

    const applyFilters = () => {
      state.fltPeriod = $("flt-period").value;
      state.fltGroup = $("flt-group").value;
      state.fltBlock = $("flt-block").value;
      state.fltSeries = $("flt-series").value;
      for (const [id, val] of [["flt-period", state.fltPeriod], ["flt-group", state.fltGroup], ["flt-block", state.fltBlock], ["flt-series", state.fltSeries]]) {
        $(id).classList.toggle("active-flt", Boolean(val));
      }
      updateValueFilterUI();
      updateFilterOptions();
      const anyActive = Boolean(state.fltPeriod || state.fltGroup || state.fltBlock || state.fltSeries || state.fltValMin !== "" || state.fltValMax !== "" || state.fltValCat);
      if (!anyActive) {
        state.selectedZs = [];
        state.scopeMode = "bulk";
      } else {
        state.selectedZs = ELEMENTS.filter((e) => {
          if (state.fltPeriod && String(e.period) !== state.fltPeriod) return false;
          if (state.fltGroup && String(e.group_id ?? "") !== state.fltGroup) return false;
          if (state.fltBlock && String(e.block) !== state.fltBlock) return false;
          if (state.fltSeries && String(e.category) !== state.fltSeries) return false;
          if (!matchesValueFilter(e)) return false;
          return true;
        }).map((e) => e.z);
        if (state.selectedZs.length) {
          state.inspectedZ = state.selectedZs[0];
          state.scopeMode = "subset";
        }
      }
      renderAll();
      persistSettings();
    };
    ["flt-period", "flt-group", "flt-block", "flt-series"].forEach((id) => $(id).addEventListener("change", applyFilters));

    // Value Filter popover wiring
    const fltValPop = $("flt-val-popover");
    $("flt-val-btn").addEventListener("click", (ev) => {
      ev.stopPropagation();
      const wasHidden = fltValPop.classList.contains("hidden");
      document.querySelectorAll(".plot-pop").forEach((p) => p.classList.add("hidden"));
      $("visual-popover")?.classList.add("hidden");
      if (wasHidden) {
        updateValueFilterUI();
        const r = $("flt-val-btn").getBoundingClientRect();
        fltValPop.style.top = `${Math.round(r.bottom + 5)}px`;
        fltValPop.style.left = `${Math.max(8, Math.min(window.innerWidth - 268, Math.round(r.left)))}px`;
        fltValPop.style.right = "auto";
        fltValPop.classList.remove("hidden");
      }
    });
    fltValPop.addEventListener("click", (ev) => ev.stopPropagation());
    const wireSmartNumberInput = (el, stateKey, getBase) => {
      let prevRaw = "";
      el.addEventListener("focus", () => { prevRaw = el.value; });
      el.addEventListener("keydown", (ev) => {
        if ((ev.key === "ArrowUp" || ev.key === "ArrowDown") && el.value.trim() === "") {
          ev.preventDefault();
          const base = getBase();
          const next = ev.key === "ArrowUp" ? base + valFilterMeta.step : base - valFilterMeta.step;
          el.value = String(Number(next.toPrecision(4)));
          prevRaw = el.value;
          state[stateKey] = el.value;
          applyFilters();
        }
      });
      el.addEventListener("input", () => {
        const v = el.value.trim();
        // Handle native spinner click when input started empty (browsers jump to +step or -step from 0)
        if (prevRaw === "" && v !== "") {
          const n = Number(v);
          const s = valFilterMeta.step;
          if (Math.abs(n - s) < 1e-12 || Math.abs(n + s) < 1e-12) {
            const base = getBase();
            const dir = n > 0 ? 1 : -1;
            const seeded = Number((base + dir * s).toPrecision(4));
            el.value = String(seeded);
          }
        }
        prevRaw = el.value.trim();
        state[stateKey] = prevRaw;
        applyFilters();
      });
    };
    wireSmartNumberInput($("flt-val-min"), "fltValMin", () => valFilterMeta.dataMin);
    wireSmartNumberInput($("flt-val-max"), "fltValMax", () => valFilterMeta.dataMax);
    $("flt-val-cat").addEventListener("change", () => { state.fltValCat = $("flt-val-cat").value; applyFilters(); });
    $("flt-val-clear").addEventListener("click", () => {
      state.fltValMin = state.fltValMax = state.fltValCat = "";
      $("flt-val-min").value = "";
      $("flt-val-max").value = "";
      applyFilters();
    });
    $("flt-val-done").addEventListener("click", () => fltValPop.classList.add("hidden"));

    updateValueFilterUI();
    updateFilterOptions();

    // Periodic table tiles
    const ptableGrid = $("ptable-grid");
    const addPh = (r, c, txt, cls) => {
      const el = document.createElement("div");
      el.className = cls; el.style.gridRow = r; el.style.gridColumn = c; el.textContent = txt;
      ptableGrid.appendChild(el);
    };
    addPh(6, 3, "57–71", "tile placeholder");
    addPh(7, 3, "89–103", "tile placeholder");
    addPh(9, 3, "La–Lu", "fblock-label");
    addPh(10, 3, "Ac–Lr", "fblock-label");

    let isDraggingTiles = false;
    let dragAction = "add";
    const dragTouched = new Set();

    document.addEventListener("mouseup", () => {
      if (!isDraggingTiles) return;
      isDraggingTiles = false;
      dragTouched.clear();
      persistSettings();
    });

    const applyDragToZ = (z) => {
      if (dragTouched.has(z)) return;
      dragTouched.add(z);
      const idx = state.selectedZs.indexOf(z);
      if (dragAction === "add" && idx < 0) state.selectedZs.push(z);
      else if (dragAction === "remove" && idx >= 0) state.selectedZs.splice(idx, 1);
      state.inspectedZ = z;
      renderAll();
    };

    for (const e of ELEMENTS) {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.dataset.z = e.z;
      tile.style.gridRow = e.row + 1;
      tile.style.gridColumn = e.col + 1;
      tile.innerHTML = `<span class="tile-z">${e.z}</span><span class="tile-sym">${e.symbol}</span><span class="tile-val"></span>`;
      tile.addEventListener("mousedown", (ev) => {
        if (ev.button !== 0) return;
        ev.preventDefault();
        if (SINGLE_SELECT_PROPS.has(currentProp().key)) {
          toggleSelectElement(e.z);
          return;
        }
        isDraggingTiles = true;
        dragTouched.clear();
        dragAction = state.selectedZs.includes(e.z) ? "remove" : "add";
        applyDragToZ(e.z);
      });
      tile.addEventListener("mouseenter", () => {
        onHoverElement(e.z);
        if (isDraggingTiles) applyDragToZ(e.z);
      });
      tile.addEventListener("mouseleave", () => onHoverElement(null));
      ptableGrid.appendChild(tile);
    }

    $("status-meta").textContent = `LitePT v${BOOT.version} · ${ELEMENTS.length} elements · ${PROPERTIES.length} properties`;
  }

  // ---- Top Bar & Dock Layout Sync ----
  function renderParamControls(prop) {
    const host = $("param-controls");
    if (!prop.params || !prop.params.length) { host.classList.add("hidden"); host.innerHTML = ""; return; }
    const pvals = getPropParams(prop);
    host.classList.remove("hidden");
    host.innerHTML = "";
    if (prop.param_kind === "temperature") {
      const curT = Math.max(0, Math.min(6000, Number(pvals.temp_k ?? 298)));
      host.innerHTML = `
        <span class="param-label">T</span>
        <input id="temp-slider" class="temp-slider" type="range" min="0" max="6000" step="10" value="${curT}" />
        <input id="temp-num" class="input temp-num" type="number" min="0" max="6000" step="10" value="${curT}" />
        <span class="clip-sep">K</span>
        <button type="button" class="btn small reset-mini-btn" data-t="298" title="Reset to 298 K">↺</button>
        <button type="button" class="chip" data-t="77">77K</button>
        <button type="button" class="chip" data-t="1500">1500K</button>
        <button type="button" class="chip" data-t="3000">3000K</button>
      `;
      const setT = (val) => {
        const clamped = Math.max(0, Math.min(6000, Math.round(Number(val) || 0)));
        if (!state.propParams[prop.key]) state.propParams[prop.key] = {};
        state.propParams[prop.key].temp_k = String(clamped);
        renderAll();
        persistSettings();
      };
      $("temp-slider").addEventListener("input", (ev) => setT(ev.target.value));
      $("temp-num").addEventListener("change", (ev) => setT(ev.target.value));
      host.querySelectorAll("[data-t]").forEach((b) => b.addEventListener("click", () => setT(b.dataset.t)));
      return;
    }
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
        o.value = opt.value; o.textContent = opt.label;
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

  function syncLayout() {
    const ws = $("workspace");
    ws.classList.toggle("dock-bottom", state.dockPosition === "bottom");
    ws.classList.toggle("dock-right", state.dockPosition === "right");
    $("panel-area").style.flexBasis = `${state.panelSize}px`;
    $("pane-1").classList.toggle("hidden", !state.splitOpen);
    $("split-toggle-btn").textContent = state.splitOpen ? "⊟" : "⊞";
    $("dock-toggle-btn").textContent = state.dockPosition === "right" ? "⬓" : "◧";

    const hasExplore = Boolean(PROP_TO_EXPLORE[currentProp().key]);
    document.querySelectorAll(".diag-avail-dot").forEach((d) => d.classList.toggle("hidden", !hasExplore));

    document.querySelectorAll('.pane-tabs[data-pane="0"] .tab-btn').forEach((b) => b.classList.toggle("active", b.dataset.tab === state.activeTab));
    document.querySelectorAll('.pane-tabs[data-pane="1"] .tab-btn').forEach((b) => b.classList.toggle("active", b.dataset.tab === state.splitTab));
  }

  function syncControlStates(prop) {
    renderParamControls(prop);
    updatePropInfoTooltip(prop);
    const isNum = prop.type === "numeric";
    const useColor = isNum && state.useColor;
    const useSize = isNum && state.useSize;
    $("viz-mode-wrap").classList.toggle("disabled", !isNum);
    $("size-shape-wrap").classList.toggle("disabled", !useSize);
    $("cmap-wrap").classList.toggle("disabled", !useColor);
    $("base-color-wrap").classList.toggle("disabled", !isNum || useColor);
    $("base-color-custom").classList.toggle("hidden", state.baseColorMode !== "custom");
    $("log-wrap").classList.toggle("disabled", !isNum || (!useColor && !useSize));
    $("range-wrap").classList.toggle("disabled", !useColor);

    if (isNum) {
      activeBounds(prop);
      const cMin = $("color-min"), cMax = $("color-max");
      cMin.step = String(autoColorMeta.step);
      cMax.step = String(autoColorMeta.step);
      cMin.placeholder = fmtNum(autoColorMeta.vmin, prop.decimals);
      cMax.placeholder = fmtNum(autoColorMeta.vmax, prop.decimals);
    }

    const vSum = $("visual-summary");
    if (vSum) {
      if (!isNum) vSum.textContent = "Discrete";
      else {
        const modeLbl = useColor && useSize ? `${state.colormap} + Size`
          : (useColor ? state.colormap : (useSize ? `Size` : "Flat"));
        const extras = [];
        if (useColor && state.reverseCmap) extras.push("Rev");
        if ((useColor || useSize) && state.logScale) extras.push("Log");
        if (useColor && (state.colorMin !== "" || state.colorMax !== "")) extras.push("Range");
        vSum.textContent = extras.length ? `${modeLbl} · ${extras.join(" · ")}` : modeLbl;
      }
    }

    const isSingle = SINGLE_SELECT_PROPS.has(prop.key);
    $("scope-group")?.classList.toggle("disabled", isSingle);
    document.querySelector(".filter-group")?.classList.toggle("disabled", isSingle);
    const selAllBtn = $("select-all-btn");
    if (selAllBtn) selAllBtn.disabled = isSingle;
    if (isSingle && state.selectedZs.length > 1) {
      state.selectedZs = [state.selectedZs[state.selectedZs.length - 1]];
      state.scopeMode = "bulk";
    }

    $("use-color-chk").checked = state.useColor;
    $("use-size-chk").checked = state.useSize;
    $("size-shape-select").value = state.sizeShape;
    $("base-color-select").value = state.baseColorMode;
    document.querySelectorAll("#scope-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.scope === state.scopeMode));
    $("reverse-cmap-chk").checked = state.reverseCmap;
    syncLayout();
  }

  // ---- Periodic Table Render ----
  function renderPeriodicTable() {
    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";
    const subActive = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const selSet = new Set(state.selectedZs);
    const [vmin, vmax] = activeBounds(prop);
    const catColors = isNum ? {} : getCategoryColors(prop);
    const useBalls = isNum && state.useSize;
    const useColor = isNum && state.useColor;

    $("sel-badge").textContent = `Selected: ${state.selectedZs.length} (${subActive ? "Subset" : "Bulk"})`;

    $("ptable-grid").querySelectorAll(".tile[data-z]").forEach((tile) => {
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
      if (raw == null || raw === "") {
        tile.style.background = "var(--tile-empty)";
        tile.style.color = "var(--tile-empty-fg)";
        valEl.textContent = "—";
        return;
      }
      if (!isNum) {
        const bg = catColors[isSG ? e.crystal_system : String(raw)] || "#64748B";
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
        valEl.textContent = isSG ? e.space_group_hm : String(raw).slice(0, 7);
        return;
      }

      const t = normalizeVal(raw, vmin, vmax, state.logScale);
      valEl.textContent = fmtNum(raw, prop.decimals);
      if (t == null) { tile.style.background = "var(--tile-empty)"; tile.style.color = "var(--tile-empty-fg)"; return; }

      if (!useBalls) {
        const bg = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
      } else {
        tile.style.background = "var(--ball-bg)";
        tile.style.color = "var(--text)";
        const ballColor = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
        const shape = state.sizeShape;
        const ball = document.createElement("div");
        if (shape === "bar") {
          ball.className = "tile-ball shape-bar";
          ball.style.height = `${Math.round(14 + 86 * t)}%`;
          ball.style.background = ballColor;
          ball.style.opacity = "0.70";
        } else {
          const pct = Math.round(28 + 60 * Math.sqrt(t));
          const extraCls = shape === "sphere" ? "" : (shape === "circle" ? " flat-ball" : ` shape-${shape}`);
          ball.className = `tile-ball${extraCls}`;
          ball.style.height = `${pct}%`;
          ball.style.aspectRatio = "1 / 1";
          ball.style.background = shape === "sphere"
            ? `radial-gradient(circle at 32% 30%, rgba(255,255,255,0.58) 0%, ${ballColor} 45%, ${ballColor} 100%)`
            : ballColor;
          ball.style.opacity = shape === "sphere" ? "0.88" : "0.76";
        }
        tile.appendChild(ball);
      }
    });

    // Legend
    const availCount = ELEMENTS.filter((e) => { const v = resolveValue(e, prop).value; return v != null && v !== ""; }).length;
    const scope = subActive ? `Selected (${state.selectedZs.length})` : `All Elements (${availCount} with data)`;
    const unitTag = prop.unit ? ` (${prop.unit})` : "";
    const paramSub = activeParamSubtitle(prop);
    const scaleTag = (isNum && (useColor || useBalls) && state.logScale ? " · Log10" : "")
      + (useColor && (state.colorMin !== "" || state.colorMax !== "") ? " · Custom Range" : "");

    let pillHtml = "";
    if (isSG) pillHtml = `<span class="mode-pill discrete">Discrete · By Crystal System</span>`;
    else if (!isNum) pillHtml = `<span class="mode-pill discrete">Discrete</span>`;
    else if (useBalls && !useColor) pillHtml = `<span class="mode-pill">Size · ${esc(state.sizeShape)}</span>`;
    else if (useBalls && useColor) pillHtml = `<span class="mode-pill">Color + Size</span>`;

    let bodyHtml = "";
    if (!isNum) {
      bodyHtml = `<div class="cat-legend">${Object.entries(catColors).map(([cat, col]) =>
        `<span class="cat-swatch" data-cat="${esc(cat)}" title="Click to select all ${esc(cat)} elements"><span class="cat-dot" style="background:${col}"></span>${esc(cat)}</span>`
      ).join("")}</div>`;
    } else if (vmin == null || vmax == null) {
      bodyHtml = `<div style="color:var(--text-muted)">No numeric data available for current selection</div>`;
    } else if (useBalls && !useColor) {
      const shape = state.sizeShape;
      const sampleColor = state.baseColorMode === "custom" ? state.baseColorCustom : "#3B82F6";
      const sampleBg = shape === "sphere"
        ? `radial-gradient(circle at 32% 30%, rgba(255,255,255,0.6), ${sampleColor} 50%)`
        : sampleColor;
      const sampleCls = shape === "sphere" ? "ball-sample" : (shape === "circle" ? "ball-sample flat-ball" : `ball-sample shape-${shape}`);
      bodyHtml = `<div class="ball-legend">${[0, 0.25, 0.5, 0.75, 1].map((f) => {
        const val = state.logScale && vmin > 0 && vmax > 0 ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin))) : vmin + f * (vmax - vmin);
        const px = Math.round(10 + 22 * Math.sqrt(f));
        const wPx = shape === "bar" ? 16 : px;
        const hPx = shape === "bar" ? Math.round(6 + 24 * f) : px;
        return `<div class="ball-legend-item"><div class="${sampleCls}" style="width:${wPx}px;height:${hPx}px;background:${sampleBg}"></div><span>${fmtNum(val, prop.decimals)}</span></div>`;
      }).join("")}</div>`;
    } else if (!useColor && !useBalls) {
      const lbl = state.baseColorMode === "block" ? "Colored by Orbital Block" : (state.baseColorMode === "series" ? "Colored by Element Series" : "Uniform Base Color");
      bodyHtml = `<div style="color:var(--text-muted);font-size:11px">${lbl} (Colormap &amp; Size off)</div>`;
    } else {
      const grad = Array.from({ length: 16 }, (_, i) => `${interpolateCmap(state.colormap, i / 15)} ${(i / 15 * 100).toFixed(1)}%`).join(", ");
      const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => {
        const val = state.logScale && vmin > 0 && vmax > 0 ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin))) : vmin + f * (vmax - vmin);
        return `<span>${fmtNum(val, prop.decimals)}</span>`;
      }).join("");
      bodyHtml = `<div class="colorbar-wrap"><div class="colorbar" style="background:linear-gradient(90deg, ${grad})"></div><div class="colorbar-ticks">${ticks}</div></div>`;
    }

    const leg = $("ptable-legend");
    leg.innerHTML = `<div class="legend-header">${esc(prop.short)}${esc(unitTag)}${esc(paramSub)} — ${esc(scope)}${scaleTag} ${pillHtml}</div>${bodyHtml}`;
    leg.querySelectorAll(".cat-swatch").forEach((sw) => {
      sw.addEventListener("click", () => {
        const cat = sw.dataset.cat;
        state.selectedZs = ELEMENTS.filter((e) => {
          if (prop.type === "space_group") return String(e.crystal_system) === cat;
          return String(resolveValue(e, prop).value) === cat;
        }).map((e) => e.z);
        if (state.selectedZs.length) { state.inspectedZ = state.selectedZs[0]; state.scopeMode = "subset"; }
        renderAll();
        persistSettings();
      });
    });
  }

  // ---- Generic Multi-Pane Visualizer Renderer ----
  function renderPane(paneIdx, tab) {
    const tb = $(`pane-toolbar-${paneIdx}`);
    const body = $(`pane-body-${paneIdx}`);
    tb.innerHTML = "";
    body.innerHTML = "";

    if (tab === "inspector") renderInspectorPane(tb, body);
    else if (tab === "plots") renderPlotsPane(tb, body);
    else if (tab === "table") renderTablePane(tb, body);
    else if (tab === "explore") renderExplorePane(tb, body);
  }

  // 1. Inspector Pane (with Classic Element Hero Summary Tile)
  function renderInspectorPane(tb, body) {
    const z = state.hoveredZ || state.inspectedZ;
    const e = BY_Z[z] || BY_Z[26];
    tb.innerHTML = `
      <span class="card-title">${esc(e.name)} (${e.symbol}, Z = ${e.z})</span>
      <div class="spacer"></div>
      <input type="text" class="input small insp-filter-input" placeholder="Filter properties..." value="${esc(state.inspFilter)}" />
    `;
    tb.querySelector(".insp-filter-input").addEventListener("input", (ev) => {
      state.inspFilter = ev.target.value;
      renderAllPanes();
    });
    tb.appendChild(createExportButton(() => {
      const jsonStr = JSON.stringify(e, null, 2);
      const buildElemCsv = () => {
        const lines = ["Category,Property,Value,Unit"];
        for (const p of PROPERTIES) {
          const res = resolveValue(e, p);
          lines.push(`"${p.group}","${p.short}","${res.value ?? ""}","${p.unit || ""}"`);
        }
        return lines.join("\n") + "\n";
      };
      openExportModal({
        title: `Export Element: ${e.name} (${e.symbol})`,
        tabs: [
          {
            label: "JSON",
            kind: "data",
            subtitle: `litept_${e.symbol}.json`,
            infoHtml: `Export the complete structured record for <strong>${esc(e.name)} (${e.symbol}, Z = ${e.z})</strong> including all ${PROPERTIES.length} properties and metadata.`,
            copyLabel: "Copy JSON",
            onCopy: () => nativeCopy(jsonStr, `Copied ${e.symbol} JSON to clipboard.`),
            onConfirm: () => nativeExportFile(`litept_${e.symbol}.json`, jsonStr, "utf-8"),
          },
          {
            label: "CSV",
            kind: "data",
            subtitle: `litept_${e.symbol}.csv`,
            infoHtml: `Export a spreadsheet-ready table of all <strong>${PROPERTIES.length} properties</strong> for <strong>${esc(e.name)} (${e.symbol})</strong> with units.`,
            copyLabel: "Copy CSV",
            onCopy: () => nativeCopy(buildElemCsv(), `Copied ${e.symbol} CSV to clipboard.`),
            onConfirm: () => nativeExportFile(`litept_${e.symbol}.csv`, buildElemCsv(), "utf-8"),
          },
        ],
      });
    }, "Export element properties"));

    const heroBg = SERIES_COLOR[e.category] || "#7C2D12";
    const shells = Array.isArray(e.electron_shells) ? e.electron_shells : [];
    const massStr = e.atomic_weight != null ? Number(e.atomic_weight).toFixed(3).replace(/\.?0+$/, "") : "—";
    const filt = state.inspFilter.trim().toLowerCase();

    const rows = [];
    for (const p of PROPERTIES) {
      if (filt && !p.short.toLowerCase().includes(filt) && !p.group.toLowerCase().includes(filt) && !p.key.toLowerCase().includes(filt)) continue;
      const res = resolveValue(e, p);
      let vstr = fmtNum(res.value, p.decimals);
      if (p.unit && res.value != null && res.value !== "") vstr += ` ${p.unit}`;
      if (res.meta && res.value != null) vstr += ` [${res.meta}]`;
      const desc = PROP_DESCRIPTIONS[p.key] || p.label;
      rows.push(`<tr title="${esc(desc)}"><td>${esc(p.group)}</td><td>${esc(p.short + activeParamSubtitle(p))}</td><td class="num">${esc(vstr)}</td></tr>`);
    }

    body.innerHTML = `
      <div class="inspector-layout">
        <div class="elem-summary-col">
          <div class="elem-hero-tile" style="background:${heroBg}">
            <div class="elem-hero-inner" style="color:${contrastText(heroBg)}">
              <span class="hero-z">${e.z}</span>
              <div class="hero-shells">${shells.map((n) => `<span>${n}</span>`).join("")}</div>
              <span class="hero-sym">${e.symbol}</span>
              <span class="hero-name">${esc(e.name)}</span>
              <span class="hero-mass">${massStr}</span>
            </div>
          </div>
          <div class="elem-quick-meta">
            <div><strong>Series:</strong> ${esc(e.category || "—")}</div>
            <div><strong>Config:</strong> ${esc(e.electronic_configuration || "—")}</div>
            ${e.common_oxidation_states ? `<div><strong>Ox. States:</strong> ${esc(e.common_oxidation_states)}</div>` : ""}
            ${e.dominant_isotope ? `<div><strong>Isotope:</strong> ${esc(e.dominant_isotope)}</div>` : ""}
          </div>
        </div>
        <div class="table-scroll">
          <table class="data-table">
            <thead><tr><th>Category</th><th>Property</th><th class="num">Value</th></tr></thead>
            <tbody>${rows.join("")}</tbody>
          </table>
        </div>
      </div>`;
  }

  // 2. Consolidated Plots Pane (Dropdown: Bar, X vs Y, Periodic Trend, Histogram, Box Plot)
  function renderPlotsPane(tb, body) {
    const prop = currentProp();
    const isSingle = SINGLE_SELECT_PROPS.has(prop.key);
    const isNum = prop.type === "numeric";

    if (isSingle) {
      tb.innerHTML = `<span class="card-title">Plots</span>`;
      body.innerHTML = `<div class="empty-hint">Comparison plots aren't applicable for single-element <strong>${esc(prop.short)}</strong>.<br/>Select an element on the periodic table and open the <strong>Explore</strong> tab to view its diagram.</div>`;
      return;
    }

    const activeMode = (!isNum && state.plotMode !== "bar") ? "bar" : state.plotMode;
    const plotTypes = [
      ["bar", "Bar Chart", false],
      ["scatter", "X vs Y Scatter", !isNum],
      ["trend", "Periodic Trend (vs Z)", !isNum],
      ["hist", "Distribution (Histogram)", !isNum],
      ["box", "Group Box Plot", !isNum],
    ];
    const modeSwitch = `<select class="select param-select plot-type-sel" aria-label="Plot Type">${plotTypes.map(([val, lbl, dis]) => `<option value="${val}"${val === activeMode ? " selected" : ""}${dis ? " disabled" : ""}>${lbl}</option>`).join("")}</select>`;

    if (activeMode === "bar") renderBarChartPane(tb, body, modeSwitch);
    else if (activeMode === "scatter") renderScatterPane(tb, body, modeSwitch);
    else if (activeMode === "trend") renderTrendPane(tb, body, modeSwitch);
    else if (activeMode === "hist") renderHistPane(tb, body, modeSwitch);
    else if (activeMode === "box") renderBoxPane(tb, body, modeSwitch);

    tb.querySelector(".plot-type-sel")?.addEventListener("change", (ev) => {
      state.plotMode = ev.target.value;
      renderAllPanes();
      persistSettings();
    });
  }

  function renderBarChartPane(tb, body, prefixHtml = "") {
    const prop = currentProp();
    const unitStr = prop.unit ? ` (${prop.unit})` : "";
    const logTag = prop.type === "numeric" && state.logScale ? " · Log10" : "";
    tb.innerHTML = `
      ${prefixHtml}
      <span class="card-title">${esc(prop.short)}${esc(unitStr)}${esc(activeParamSubtitle(prop))}${logTag}</span>
      <div class="spacer"></div>
      <div class="segmented small">
        <button type="button" class="seg-btn${state.sortMode === "value" ? " active" : ""}" data-s="value">Value</button>
        <button type="button" class="seg-btn${state.sortMode === "z" ? " active" : ""}" data-s="z">Z</button>
      </div>
    `;
    tb.querySelectorAll("[data-s]").forEach((b) => b.addEventListener("click", () => {
      state.sortMode = b.dataset.s;
      renderAllPanes();
      persistSettings();
    }));

    if (!state.selectedZs.length) {
      body.innerHTML = `<div class="empty-hint">Click elements on the periodic table (or use the Filters) to compare them head-to-head here.</div>`;
      return;
    }

    const items = state.selectedZs.map((z) => ({ z, sym: BY_Z[z].symbol, elem: BY_Z[z], val: resolveValue(BY_Z[z], prop).value }));
    if (prop.type === "numeric" && state.sortMode === "value") {
      items.sort((a, b) => (a.val == null ? 1 : b.val == null ? -1 : Number(b.val) - Number(a.val)));
    } else {
      items.sort((a, b) => a.z - b.z);
    }

    const wrap = document.createElement("div");
    wrap.className = "bar-chart";
    if (prop.type !== "numeric") {
      const catColors = getCategoryColors(prop);
      wrap.innerHTML = items.map((it) => {
        const vstr = it.val || "Unknown";
        const bg = catColors[prop.type === "space_group" ? it.elem.crystal_system : String(vstr)] || "#64748B";
        return `<div class="bar-row"><div class="bar-lbl">${it.sym} (${it.z})</div><div><span class="cat-pill-bar" style="background:${bg};color:${contrastText(bg)}">${esc(vstr)}</span></div><div class="bar-num"></div></div>`;
      }).join("");
    } else {
      const valid = items.filter((it) => it.val != null);
      if (!valid.length) { body.innerHTML = `<div class="empty-hint">No numeric data for selected elements.</div>`; return; }
      // Use the EXACT same bounds, log scale, clip, and colormap as the main Periodic Table!
      const [cmin, cmax] = activeBounds(prop);
      const [bmin, bmax] = computeBounds(valid.map((x) => x.val), state.logScale, 0, 100, false);
      const barMin = state.logScale ? (cmin ?? bmin) : (bmin != null && bmin > 0 && !prop.signed ? 0 : (bmin ?? 0));
      const barMax = state.logScale ? (cmax ?? bmax) : (bmax === barMin ? barMin + 1 : bmax);
      wrap.innerHTML = valid.map((it) => {
        const v = Number(it.val);
        let pct = 0;
        let col = "var(--tile-empty)";
        if (state.logScale) {
          const tBar = normalizeVal(v, barMin, barMax, true);
          const tCol = normalizeVal(v, cmin, cmax, true);
          pct = tBar != null ? Math.max(3, Math.min(100, tBar * 100)) : 0;
          col = tCol != null
            ? (!state.useColor ? getBaseColor(it.elem) : interpolateCmap(state.colormap, tCol))
            : "var(--tile-empty)";
        } else {
          pct = barMax !== barMin ? Math.max(2, Math.min(100, ((v - barMin) / (barMax - barMin)) * 100)) : 50;
          const tCol = normalizeVal(v, cmin, cmax, false);
          col = !state.useColor ? getBaseColor(it.elem) : interpolateCmap(state.colormap, tCol ?? 0.5);
        }
        return `<div class="bar-row"><div class="bar-lbl">${it.sym} (${it.z})</div><div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${col}"></div></div><div class="bar-num">${fmtNum(v, prop.decimals)}</div></div>`;
      }).join("");
    }
    body.appendChild(wrap);
  }

  // 3. Comparison Table Pane (Active property by default; add extra columns as needed)
  function renderTablePane(tb, body) {
    const prop = currentProp();
    const colKeys = [prop.key, ...state.tableCols.filter((k) => PROP_BY_KEY[k] && k !== prop.key)];

    tb.innerHTML = `
      <button type="button" class="btn small cols-open-btn">Columns (${colKeys.length}) ▾</button>
      <div class="spacer"></div>
    `;
    tb.querySelector(".cols-open-btn").addEventListener("click", openColsModal);
    tb.appendChild(createExportButton(() => {
      const nEl = state.selectedZs.length;
      openExportModal({
        title: "Export Comparison Table",
        tabs: [
          {
            label: "CSV",
            kind: "data",
            subtitle: "litept_comparison.csv",
            infoHtml: nEl
              ? `Export <strong>${nEl} selected element${nEl > 1 ? "s" : ""}</strong> × <strong>${colKeys.length} propert${colKeys.length > 1 ? "ies" : "y"}</strong> as a comma-separated file.`
              : `No elements selected yet. Click elements on the periodic table first to export rows.`,
            copyLabel: "Copy CSV",
            onCopy: () => {
              if (!state.selectedZs.length) { setStatus("Select at least one element to copy CSV."); return; }
              nativeCopy(buildCsv(), `Copied CSV (${state.selectedZs.length} elements) to clipboard.`);
            },
            onConfirm: () => {
              if (!state.selectedZs.length) { setStatus("Select at least one element to export CSV."); return; }
              nativeExportCsv("litept_comparison.csv", buildCsv());
            },
          },
          {
            label: "Print / PDF",
            kind: "data",
            subtitle: "System print dialog (Save as PDF)",
            infoHtml: `Opens your OS print dialog formatted cleanly for the Comparison Table so you can print directly or <strong>Save as PDF</strong>.`,
            confirmLabel: "Print / Save PDF",
            onConfirm: () => setTimeout(() => window.print(), 80),
          },
        ],
      });
    }, "Export comparison table"));
    const headers = [
      { key: "symbol", label: "El", cls: "ctr" },
      { key: "z", label: "Z", cls: "num" },
      ...colKeys.map((k) => ({ key: k, label: PROP_BY_KEY[k].short + (PROP_BY_KEY[k].unit ? ` (${PROP_BY_KEY[k].unit})` : ""), cls: PROP_BY_KEY[k].type === "numeric" ? "num" : "" })),
    ];

    const getCell = (e, k) => (PROP_BY_KEY[k] ? resolveValue(e, PROP_BY_KEY[k]).value : e[k]);
    const rows = state.selectedZs.map((z) => BY_Z[z]);
    const asc = state.tableSortAsc ? 1 : -1;
    rows.sort((a, b) => {
      const va = getCell(a, state.tableSortCol), vb = getCell(b, state.tableSortCol);
      if (va == null && vb == null) return 0;
      if (va == null) return 1;
      if (vb == null) return -1;
      return (typeof va === "number" && typeof vb === "number") ? (va - vb) * asc : String(va).localeCompare(String(vb)) * asc;
    });

    const scroll = document.createElement("div");
    scroll.className = "table-scroll";
    scroll.innerHTML = `<table class="data-table">
      <thead><tr>${headers.map((h) => `<th class="${h.cls}" data-col="${h.key}">${esc(h.label)}${state.tableSortCol === h.key ? (state.tableSortAsc ? " ▲" : " ▼") : ""}</th>`).join("")}</tr></thead>
      <tbody>${rows.map((e) => `<tr>${headers.map((h) => `<td class="${h.cls}">${esc(h.key === "symbol" || h.key === "z" ? String(e[h.key]) : fmtNum(getCell(e, h.key), PROP_BY_KEY[h.key]?.decimals ?? 2))}</td>`).join("")}</tr>`).join("")}</tbody>
    </table>`;
    scroll.querySelectorAll("th").forEach((th) => th.addEventListener("click", () => {
      const k = th.dataset.col;
      if (state.tableSortCol === k) state.tableSortAsc = !state.tableSortAsc;
      else { state.tableSortCol = k; state.tableSortAsc = true; }
      renderAllPanes();
    }));
    body.appendChild(scroll);
  }

  // 4. Dedicated X vs Y Scatter Pane (+ Trend, Histogram, Box Plot Panes)
  function getScatterColor(e, mode) {
    if (mode === "family") return SERIES_COLOR[e.category] || "#3B82F6";
    if (mode === "block") return BLOCK_COLORS[e.block] || "#64748B";
    if (mode === "period") return CAT_PALETTE[((e.period || 1) - 1) % CAT_PALETTE.length];
    if (mode === "property") {
      const p = currentProp();
      if (p.type === "numeric") {
        const [vmin, vmax] = activeBounds(p);
        const t = normalizeVal(resolveValue(e, p).value, vmin, vmax, state.logScale);
        return t != null ? interpolateCmap(state.colormap, t) : "#64748B";
      }
    }
    return "#3B82F6";
  }

  function renderScatterPane(tb, body, prefixHtml = "") {
    const D = window.LitePTDiagrams;
    const px = currentProp();
    if (px.type !== "numeric") {
      tb.innerHTML = prefixHtml;
      body.innerHTML = `<div class="empty-hint">X vs Y scatter plots require a continuous numeric property on X.</div>`;
      return;
    }
    const numProps = PROPERTIES.filter((p) => p.type === "numeric");
    const numGroups = [...new Set(numProps.map((p) => p.group))];
    if (state.scatterYCat !== "All" && !numGroups.includes(state.scatterYCat)) {
      state.scatterYCat = "All";
    }
    const yList = state.scatterYCat === "All" ? numProps : numProps.filter((p) => p.group === state.scatterYCat);
    if (!yList.some((p) => p.key === state.scatterY)) {
      state.scatterY = (yList.find((p) => p.key !== px.key) || yList[0]).key;
    }
    const catOpts = `<option value="All"${state.scatterYCat === "All" ? " selected" : ""}>All Categories</option>` +
      numGroups.map((g) => `<option value="${esc(g)}"${g === state.scatterYCat ? " selected" : ""}>${esc(g.replace(/\s*&\s*/g, " / "))}</option>`).join("");
    const propOpts = yList.map((p) => `<option value="${p.key}"${p.key === state.scatterY ? " selected" : ""}>${esc(p.short)}</option>`).join("");

    tb.innerHTML = `
      ${prefixHtml}
      <span class="param-label">Y</span>
      <select class="select param-select sc-y-cat" aria-label="Y Category">${catOpts}</select>
      <select class="select param-select sc-y" aria-label="Y Property">${propOpts}</select>
      <div class="spacer"></div>
      <div class="popover-anchor">
        <button type="button" class="btn small sc-opts-btn" title="Plot settings">⚙</button>
        <div class="plot-pop hidden" style="width:285px">
          <div class="pop-row"><span class="pop-label">Axes</span>
            <div class="ctrl-group"><label class="chk-label"><input type="checkbox" class="sc-lx"${state.scatterLogX ? " checked" : ""}/>LogX</label><label class="chk-label"><input type="checkbox" class="sc-ly"${state.scatterLogY ? " checked" : ""}/>LogY</label></div>
          </div>
          <div class="pop-row"><span class="pop-label">Scope</span>
            <select class="select param-select sc-scope"><option value="selected"${state.scatterScope === "selected" ? " selected" : ""}>Selected (or All)</option><option value="all"${state.scatterScope === "all" ? " selected" : ""}>Always All</option></select>
          </div>
          <div class="pop-row"><span class="pop-label">Regression</span>
            <select class="select param-select sc-fitm"><option value="linear"${state.scatterFitMode === "linear" ? " selected" : ""}>Linear</option><option value="quad"${state.scatterFitMode === "quad" ? " selected" : ""}>Quadratic</option><option value="none"${state.scatterFitMode === "none" ? " selected" : ""}>None</option></select>
          </div>
          <div class="pop-row"><span class="pop-label">Color By</span>
            <select class="select param-select sc-col">
              <option value="family"${state.scatterColor === "family" ? " selected" : ""}>Series / Family</option>
              <option value="property"${state.scatterColor === "property" ? " selected" : ""}>Active Prop</option>
              <option value="block"${state.scatterColor === "block" ? " selected" : ""}>Orbital Block</option>
              <option value="period"${state.scatterColor === "period" ? " selected" : ""}>Period (1–7)</option>
              <option value="uniform"${state.scatterColor === "uniform" ? " selected" : ""}>Uniform</option>
            </select>
          </div>
          <div class="pop-row"><span class="pop-label">Labels</span>
            <select class="select param-select sc-lbl">
              <option value="selected"${state.scatterLabels === "selected" ? " selected" : ""}>Selected</option>
              <option value="extremes"${state.scatterLabels === "extremes" ? " selected" : ""}>Extremes</option>
              <option value="all"${state.scatterLabels === "all" ? " selected" : ""}>All</option>
              <option value="none"${state.scatterLabels === "none" ? " selected" : ""}>None</option>
            </select>
          </div>
          <div class="pop-row"><span class="pop-label">Point Size</span>
            <div class="ctrl-group"><input type="range" class="temp-slider sc-rad" style="width:95px" min="2.0" max="7.0" step="0.5" value="${state.scatterRadius}" /><button type="button" class="btn small reset-mini-btn sc-rad-rst" title="Reset point size">↺</button></div>
          </div>
          <div class="pop-row"><span class="pop-label">Opacity</span>
            <div class="ctrl-group"><input type="range" class="temp-slider sc-op" style="width:95px" min="0.3" max="1.0" step="0.05" value="${state.scatterOpacity}" /><button type="button" class="btn small reset-mini-btn sc-op-rst" title="Reset opacity">↺</button></div>
          </div>
          <div class="pop-row"><span class="pop-label">Overlays</span>
            <div class="ctrl-group">
              <label class="chk-label"><input type="checkbox" class="sc-grid"${state.scatterGrid ? " checked" : ""}/>Grid</label>
              <label class="chk-label"><input type="checkbox" class="sc-xh"${state.scatterCrosshair ? " checked" : ""}/>Crosshair</label>
              <label class="chk-label"><input type="checkbox" class="sc-id"${state.scatterIdentity ? " checked" : ""}/>y=x</label>
            </div>
          </div>
          <div class="pop-divider"></div>
          <div class="pop-row">
            <span class="pop-label">Defaults</span>
            <button type="button" class="btn small sc-rst-all">↺ Reset Plot Settings</button>
          </div>
        </div>
      </div>
      <button type="button" class="btn small sc-exp" title="Expand plot">⤢</button>
    `;

    const plotPop = tb.querySelector(".plot-pop");
    tb.querySelector(".sc-opts-btn").addEventListener("click", (ev) => { ev.stopPropagation(); plotPop.classList.toggle("hidden"); });
    plotPop.addEventListener("click", (ev) => ev.stopPropagation());

    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.querySelector(".sc-y-cat").addEventListener("change", (ev) => {
      state.scatterYCat = ev.target.value;
      const nextList = state.scatterYCat === "All" ? numProps : numProps.filter((p) => p.group === state.scatterYCat);
      if (nextList.length && !nextList.some((p) => p.key === state.scatterY)) state.scatterY = nextList[0].key;
      rerender();
    });
    tb.querySelector(".sc-y").addEventListener("change", (ev) => { state.scatterY = ev.target.value; rerender(); });
    tb.querySelector(".sc-lx").addEventListener("change", (ev) => { state.scatterLogX = ev.target.checked; rerender(); });
    tb.querySelector(".sc-ly").addEventListener("change", (ev) => { state.scatterLogY = ev.target.checked; rerender(); });
    tb.querySelector(".sc-scope").addEventListener("change", (ev) => { state.scatterScope = ev.target.value; rerender(); });
    tb.querySelector(".sc-fitm").addEventListener("change", (ev) => { state.scatterFitMode = ev.target.value; rerender(); });
    tb.querySelector(".sc-col").addEventListener("change", (ev) => { state.scatterColor = ev.target.value; rerender(); });
    tb.querySelector(".sc-lbl").addEventListener("change", (ev) => { state.scatterLabels = ev.target.value; rerender(); });
    tb.querySelector(".sc-grid").addEventListener("change", (ev) => { state.scatterGrid = ev.target.checked; rerender(); });
    tb.querySelector(".sc-xh").addEventListener("change", (ev) => { state.scatterCrosshair = ev.target.checked; rerender(); });
    tb.querySelector(".sc-id").addEventListener("change", (ev) => { state.scatterIdentity = ev.target.checked; rerender(); });
    tb.querySelector(".sc-rad").addEventListener("change", (ev) => { state.scatterRadius = Number(ev.target.value); rerender(); });
    tb.querySelector(".sc-op").addEventListener("change", (ev) => { state.scatterOpacity = Number(ev.target.value); rerender(); });
    tb.querySelector(".sc-rad-rst").addEventListener("click", () => { state.scatterRadius = 3.8; rerender(); });
    tb.querySelector(".sc-op-rst").addEventListener("click", () => { state.scatterOpacity = 0.82; rerender(); });
    tb.querySelector(".sc-rst-all").addEventListener("click", () => {
      state.scatterLogX = false; state.scatterLogY = false; state.scatterScope = "selected";
      state.scatterFitMode = "linear"; state.scatterColor = "family"; state.scatterLabels = "selected";
      state.scatterGrid = true; state.scatterCrosshair = true; state.scatterIdentity = false;
      state.scatterRadius = 3.8; state.scatterOpacity = 0.82;
      rerender();
    });

    const py = PROP_BY_KEY[state.scatterY] || numProps[0];
    const scOpts = {
      logX: state.scatterLogX,
      logY: state.scatterLogY,
      colorMode: state.scatterColor,
      labelMode: state.scatterLabels,
      fitMode: state.scatterFitMode,
      scope: state.scatterScope,
      showGrid: state.scatterGrid,
      showIdentity: state.scatterIdentity,
      showCrosshair: state.scatterCrosshair,
      pointRadius: state.scatterRadius,
      pointOpacity: state.scatterOpacity,
      getColor: getScatterColor,
    };

    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    wrap.innerHTML = D.renderScatter(ELEMENTS, new Set(state.selectedZs), px, py, resolveValue, scOpts, 580, 235);
    D.attachInteractivity(wrap, toggleSelectElement);
    body.appendChild(wrap);

    const scExpBtn = tb.querySelector(".sc-exp");
    scExpBtn.before(createExportButton(() => openImageExportModal({
      title: `Export Plot: ${px.short} vs ${py.short}`,
      baseName: `litept_${px.key}_vs_${py.key}`,
      buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
      baseW: 700,
      baseH: 340,
    }), "Export scatter plot"));
    scExpBtn.addEventListener("click", () => {
      openDiagModal(`X vs Y: ${px.short} vs ${py.short}`, D.renderScatter(ELEMENTS, new Set(state.selectedZs), px, py, resolveValue, scOpts, 900, 520));
    });
  }

  function renderTrendPane(tb, body, prefixHtml = "") {
    const D = window.LitePTDiagrams;
    const prop = currentProp();
    tb.innerHTML = `
      ${prefixHtml}
      <div class="spacer"></div>
      <div class="popover-anchor">
        <button type="button" class="btn small tr-opts-btn" title="Trend settings">⚙</button>
        <div class="plot-pop hidden" style="width:215px">
          <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="tr-ly"${state.trendLogY ? " checked" : ""}/>LogY</label></div>
          <div class="pop-row"><span class="pop-label">Lines</span><label class="chk-label"><input type="checkbox" class="tr-ln"${state.trendLines ? " checked" : ""}/>Connect Periods</label></div>
          <div class="pop-row"><span class="pop-label">Guides</span><label class="chk-label"><input type="checkbox" class="tr-pb"${state.trendPeriods ? " checked" : ""}/>Period Breaks</label></div>
        </div>
      </div>
      <button type="button" class="btn small tr-exp" title="Expand plot">⤢</button>
    `;
    const pop = tb.querySelector(".plot-pop");
    tb.querySelector(".tr-opts-btn").addEventListener("click", (ev) => { ev.stopPropagation(); pop.classList.toggle("hidden"); });
    pop.addEventListener("click", (ev) => ev.stopPropagation());
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.querySelector(".tr-ly").addEventListener("change", (ev) => { state.trendLogY = ev.target.checked; rerender(); });
    tb.querySelector(".tr-ln").addEventListener("change", (ev) => { state.trendLines = ev.target.checked; rerender(); });
    tb.querySelector(".tr-pb").addEventListener("change", (ev) => { state.trendPeriods = ev.target.checked; rerender(); });

    const opts = { logY: state.trendLogY, showLines: state.trendLines, showPeriods: state.trendPeriods, getColor: (e) => getScatterColor(e, "property") };
    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    wrap.innerHTML = D.renderPeriodicTrend(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 580, 235);
    D.attachInteractivity(wrap, toggleSelectElement);
    body.appendChild(wrap);

    const expBtn = tb.querySelector(".tr-exp");
    expBtn.before(createExportButton(() => openImageExportModal({
      title: `Export Periodic Trend: ${prop.short}`,
      baseName: `litept_trend_${prop.key}`,
      buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
      baseW: 700,
      baseH: 340,
    }), "Export periodic trend"));
    expBtn.addEventListener("click", () => openDiagModal(`Periodic Trend: ${prop.short} vs Z`, D.renderPeriodicTrend(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 900, 520)));
  }

  function renderHistPane(tb, body, prefixHtml = "") {
    const D = window.LitePTDiagrams;
    const prop = currentProp();
    tb.innerHTML = `
      ${prefixHtml}
      <div class="spacer"></div>
      <div class="popover-anchor">
        <button type="button" class="btn small hi-opts-btn" title="Histogram settings">⚙</button>
        <div class="plot-pop hidden" style="width:240px">
          <div class="pop-row"><span class="pop-label">Bins (${state.histBins})</span><div class="ctrl-group"><input type="range" class="temp-slider hi-bins" style="width:92px" min="6" max="30" step="2" value="${state.histBins}" /><button type="button" class="btn small reset-mini-btn hi-bins-rst" title="Reset bins to 16">↺</button></div></div>
          <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="hi-lx"${state.histLogX ? " checked" : ""}/>LogX</label></div>
        </div>
      </div>
      <button type="button" class="btn small hi-exp" title="Expand plot">⤢</button>
    `;
    const pop = tb.querySelector(".plot-pop");
    tb.querySelector(".hi-opts-btn").addEventListener("click", (ev) => { ev.stopPropagation(); pop.classList.toggle("hidden"); });
    pop.addEventListener("click", (ev) => ev.stopPropagation());
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.querySelector(".hi-bins").addEventListener("change", (ev) => { state.histBins = Number(ev.target.value); rerender(); });
    tb.querySelector(".hi-bins-rst").addEventListener("click", () => { state.histBins = 16; rerender(); });
    tb.querySelector(".hi-lx").addEventListener("change", (ev) => { state.histLogX = ev.target.checked; rerender(); });

    const opts = { bins: state.histBins, logX: state.histLogX };
    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    wrap.innerHTML = D.renderHistogram(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 580, 235);
    D.attachInteractivity(wrap, toggleSelectElement);
    body.appendChild(wrap);

    const expBtn = tb.querySelector(".hi-exp");
    expBtn.before(createExportButton(() => openImageExportModal({
      title: `Export Histogram: ${prop.short}`,
      baseName: `litept_hist_${prop.key}`,
      buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
      baseW: 700,
      baseH: 340,
    }), "Export histogram"));
    expBtn.addEventListener("click", () => openDiagModal(`Distribution: ${prop.short}`, D.renderHistogram(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 900, 520)));
  }

  function renderBoxPane(tb, body, prefixHtml = "") {
    const D = window.LitePTDiagrams;
    const prop = currentProp();
    tb.innerHTML = `
      ${prefixHtml}
      <span class="param-label">By</span>
      <select class="select param-select bx-grp">
        <option value="series"${state.boxGroupBy === "series" ? " selected" : ""}>Element Series</option>
        <option value="block"${state.boxGroupBy === "block" ? " selected" : ""}>Orbital Block</option>
        <option value="period"${state.boxGroupBy === "period" ? " selected" : ""}>Period (1–7)</option>
      </select>
      <div class="spacer"></div>
      <div class="popover-anchor">
        <button type="button" class="btn small bx-opts-btn" title="Box plot settings">⚙</button>
        <div class="plot-pop hidden" style="width:205px">
          <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="bx-ly"${state.boxLogY ? " checked" : ""}/>LogY</label></div>
          <div class="pop-row"><span class="pop-label">Overlay</span><label class="chk-label"><input type="checkbox" class="bx-pts"${state.boxShowPoints ? " checked" : ""}/>Show Points</label></div>
        </div>
      </div>
      <button type="button" class="btn small bx-exp" title="Expand plot">⤢</button>
    `;
    const pop = tb.querySelector(".plot-pop");
    tb.querySelector(".bx-opts-btn").addEventListener("click", (ev) => { ev.stopPropagation(); pop.classList.toggle("hidden"); });
    pop.addEventListener("click", (ev) => ev.stopPropagation());
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.querySelector(".bx-grp").addEventListener("change", (ev) => { state.boxGroupBy = ev.target.value; rerender(); });
    tb.querySelector(".bx-ly").addEventListener("change", (ev) => { state.boxLogY = ev.target.checked; rerender(); });
    tb.querySelector(".bx-pts").addEventListener("change", (ev) => { state.boxShowPoints = ev.target.checked; rerender(); });

    const opts = { groupBy: state.boxGroupBy, logY: state.boxLogY, showPoints: state.boxShowPoints };
    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    wrap.innerHTML = D.renderGroupBoxPlot(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 580, 235);
    D.attachInteractivity(wrap, toggleSelectElement);
    body.appendChild(wrap);

    const expBtn = tb.querySelector(".bx-exp");
    expBtn.before(createExportButton(() => openImageExportModal({
      title: `Export Box Plot: ${prop.short}`,
      baseName: `litept_box_${prop.key}`,
      buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
      baseW: 700,
      baseH: 340,
    }), "Export box plot"));
    expBtn.addEventListener("click", () => openDiagModal(`Box Plot: ${prop.short}`, D.renderGroupBoxPlot(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, opts, 900, 520)));
  }

  // 5. Contextual Explore Pane (driven directly by the main Property dropdown!)
  function renderExplorePane(tb, body) {
    const D = window.LitePTDiagrams;
    const prop = currentProp();
    const etype = PROP_TO_EXPLORE[prop.key];

    if (!etype) {
      body.innerHTML = `
        <div class="empty-hint">
          <strong>${esc(prop.short)}</strong> has no specialized model view.<br/>
          Select a supported property in the top bar (or jump directly):
          <div style="margin-top:8px;display:flex;gap:5px;justify-content:center;flex-wrap:wrap">
            <button type="button" class="chip" data-jump="alloy_compatibility">Alloy / Binary Phase</button>
            <button type="button" class="chip" data-jump="pourbaix_diagram">Pourbaix (E–pH)</button>
            <button type="button" class="chip" data-jump="phase_temp">P–T Phase / Vapor P</button>
            <button type="button" class="chip" data-jump="debye_temperature">Debye Cv(T)</button>
            <button type="button" class="chip" data-jump="ionization_energy">IE Shell-Jump</button>
          </div>
        </div>`;
      body.querySelectorAll("[data-jump]").forEach((b) => b.addEventListener("click", () => {
        state.category = "All";
        $("cat-select").value = "All";
        state.property = b.dataset.jump;
        populatePropertySelect();
        applyPropertyDefaults(currentProp());
        renderAll();
        persistSettings();
      }));
      return;
    }

    if (etype === "alloy") {
      renderAlloyExplore(tb, body);
      return;
    }

    const selElems = state.selectedZs.length ? state.selectedZs.map((z) => BY_Z[z]) : [BY_Z[state.inspectedZ] || BY_Z[26]];
    let html = "";
    let title = prop.short;

    if (etype === "pt" || etype === "vapor") {
      const mode = etype === "vapor" ? "vapor" : state.ptSubMode;
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${mode === "pt" ? " active" : ""}" data-pt="pt">P–T Phase</button>
          <button type="button" class="seg-btn${mode === "vapor" ? " active" : ""}" data-pt="vapor">Vapor P</button>
        </div>
        <div class="spacer"></div>
        <button type="button" class="btn small dg-exp">⤢</button>
      `;
      tb.querySelectorAll("[data-pt]").forEach((b) => b.addEventListener("click", () => { state.ptSubMode = b.dataset.pt; renderAllPanes(); }));
      title = mode === "vapor" ? "Vapor Pressure (Clausius–Clapeyron)" : "P–T Phase Diagram";
      html = mode === "vapor" ? D.renderVaporPressure(selElems, 580, 235) : D.renderPTPhase(selElems, 580, 235);
      tb.querySelector(".dg-exp").addEventListener("click", () => openDiagModal(title, mode === "vapor" ? D.renderVaporPressure(selElems, 900, 520) : D.renderPTPhase(selElems, 900, 520)));
    } else if (etype === "pourbaix") {
      const pElem = BY_Z[state.selectedZs[0] || state.inspectedZ] || BY_Z[26];
      title = `Pourbaix Diagram: ${pElem.symbol}–H₂O (298 K)`;
      tb.innerHTML = `<span class="card-title">${esc(title)}</span><div class="spacer"></div><button type="button" class="btn small dg-exp">⤢</button>`;
      html = D.renderPourbaix(pElem, 580, 235);
      tb.querySelector(".dg-exp").addEventListener("click", () => openDiagModal(title, D.renderPourbaix(pElem, 900, 520)));
    } else if (etype === "debye") {
      tb.innerHTML = `<span class="card-title">Debye Heat Capacity Cv(T)</span><div class="spacer"></div><button type="button" class="btn small dg-exp">⤢</button>`;
      title = "Debye Molar Heat Capacity Cv(T)";
      html = D.renderDebye(selElems, 580, 235);
      tb.querySelector(".dg-exp").addEventListener("click", () => openDiagModal(title, D.renderDebye(selElems, 900, 520)));
    } else if (etype === "ie") {
      tb.innerHTML = `<span class="card-title">Ionization Energies (1st–6th)</span><div class="spacer"></div><button type="button" class="btn small dg-exp">⤢</button>`;
      title = "Successive Ionization Energies (1st–6th)";
      html = D.renderIESteps(selElems, 580, 235);
      tb.querySelector(".dg-exp").addEventListener("click", () => openDiagModal(title, D.renderIESteps(selElems, 900, 520)));
    }

    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    wrap.innerHTML = html;
    D.attachInteractivity(wrap, toggleSelectElement);
    body.appendChild(wrap);
    // Add unified Export button to Explore toolbar
    const expBtn = tb.querySelector(".dg-exp");
    if (expBtn) {
      expBtn.before(createExportButton(() => openImageExportModal({
        title: `Export Diagram: ${title}`,
        baseName: `litept_${etype}`,
        buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
        baseW: 700,
        baseH: 340,
      }), "Export diagram"));
    }
  }

  function renderAlloyExplore(tb, body) {
    const D = window.LitePTDiagrams;
    const selElems = state.selectedZs.map((z) => BY_Z[z]);
    if (selElems.length >= 1 && (!state.alloyHostZ || !state.selectedZs.includes(state.alloyHostZ))) {
      state.alloyHostZ = selElems[0].z;
    }
    const solutes = selElems.filter((e) => e.z !== state.alloyHostZ);
    if (solutes.length >= 1 && (!state.alloySoluteZ || !solutes.some((s) => s.z === state.alloySoluteZ))) {
      state.alloySoluteZ = solutes[0].z;
    }

    const hostOpts = selElems.map((e) => `<option value="${e.z}"${e.z === state.alloyHostZ ? " selected" : ""}>${e.symbol}</option>`).join("") || `<option value="">—</option>`;
    const solOpts = solutes.map((e) => `<option value="${e.z}"${e.z === state.alloySoluteZ ? " selected" : ""}>${e.symbol}</option>`).join("") || `<option value="">—</option>`;

    tb.innerHTML = `
      <div class="segmented small">
        <button type="button" class="seg-btn${state.alloyView === "rules" ? " active" : ""}" data-av="rules">Hume–Rothery</button>
        <button type="button" class="seg-btn${state.alloyView === "phase" ? " active" : ""}" data-av="phase">Binary Phase</button>
      </div>
      <span class="param-label">A</span><select class="select param-select al-host">${hostOpts}</select>
      ${state.alloyView === "phase" ? `<span class="param-label">B</span><select class="select param-select al-sol">${solOpts}</select>` : ""}
      <div class="spacer"></div>
      ${state.alloyView === "phase" ? `<button type="button" class="btn small al-exp">⤢</button>` : ""}
    `;

    tb.querySelectorAll("[data-av]").forEach((b) => b.addEventListener("click", () => { state.alloyView = b.dataset.av; renderAllPanes(); persistSettings(); }));
    tb.querySelector(".al-host")?.addEventListener("change", (ev) => { state.alloyHostZ = Number(ev.target.value) || null; renderAllPanes(); persistSettings(); });
    tb.querySelector(".al-sol")?.addEventListener("change", (ev) => { state.alloySoluteZ = Number(ev.target.value) || null; renderAllPanes(); persistSettings(); });

    const host = BY_Z[state.alloyHostZ];
    const sol = BY_Z[state.alloySoluteZ];

    if (state.alloyView === "rules") {
      const scroll = document.createElement("div");
      scroll.className = "table-scroll";
      scroll.innerHTML = D.renderAlloyTable(host, solutes);
      body.appendChild(scroll);
    } else {
      const wrap = document.createElement("div");
      wrap.className = "diag-canvas";
      wrap.innerHTML = D.renderBinaryPhaseDiagram(host, sol, 580, 235);
      D.attachInteractivity(wrap, toggleSelectElement);
      body.appendChild(wrap);
      const expBtn = tb.querySelector(".al-exp");
      if (expBtn) {
        expBtn.before(createExportButton(() => openImageExportModal({
          title: `Export Binary Phase: ${host?.symbol || "A"}–${sol?.symbol || "B"}`,
          baseName: `litept_${host?.symbol || "A"}_${sol?.symbol || "B"}_phase`,
          buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
          baseW: 700,
          baseH: 340,
        }), "Export binary phase diagram"));
        expBtn.addEventListener("click", () => openDiagModal(`${host?.symbol}–${sol?.symbol} Binary Phase Diagram`, D.renderBinaryPhaseDiagram(host, sol, 900, 520)));
      }
    }
  }

  function renderAllPanes() {
    renderPane(0, state.activeTab);
    if (state.splitOpen) renderPane(1, state.splitTab);
  }

  function renderAll() {
    applyTheme();
    syncControlStates(currentProp());
    renderPeriodicTable();
    renderAllPanes();
  }

  // ---- Modals (Expanded Diagram, Table Columns, Context-Aware Sources) ----
  function openDiagModal(title, svgHtml) {
    $("diag-modal-title").textContent = title;
    const modalBody = $("diag-modal-body");
    modalBody.innerHTML = svgHtml;
    window.LitePTDiagrams?.attachInteractivity(modalBody, toggleSelectElement);
    $("diag-modal").classList.remove("hidden");
  }

  function openColsModal() {
    const body = $("cols-modal-body");
    const activeKey = currentProp().key;
    const selSet = new Set(state.tableCols);
    body.innerHTML = PROPERTIES.map((p) => {
      const isAct = p.key === activeKey;
      return `
      <label class="col-chk-item"${isAct ? ' style="border-color:var(--accent);background:var(--accent-soft)"' : ""}>
        <input type="checkbox" value="${p.key}"${isAct || selSet.has(p.key) ? " checked" : ""}${isAct ? " disabled" : ""} />
        <span>${esc(p.short)}${p.unit ? ` (${esc(p.unit)})` : ""}${isAct ? " <em>(Active)</em>" : ""}</span>
      </label>
    `;
    }).join("");
    body.querySelectorAll("input[type=checkbox]:not(:disabled)").forEach((cb) => cb.addEventListener("change", () => {
      state.tableCols = [...body.querySelectorAll("input:checked:not(:disabled)")].map((x) => x.value);
      renderAllPanes();
      persistSettings();
    }));
    $("cols-modal").classList.remove("hidden");
  }

  function getContextAwareRefs() {
    const prop = currentProp();
    let lookupKey = prop.key;
    if (prop.param_kind === "variant" && prop.params?.length) {
      const vkey = getPropParams(prop)[prop.params[0].id];
      if (PROP_SOURCES[vkey]) lookupKey = vkey;
    }
    const ids = new Set(PROP_SOURCES[lookupKey] || PROP_SOURCES[prop.key] || ["mendeleev"]);
    const contextTags = [`${prop.short}${activeParamSubtitle(prop)}`];

    // Include active Explore citations (but NOT Table/Inspector to avoid clutter)
    const openTabs = state.splitOpen ? [state.activeTab, state.splitTab] : [state.activeTab];
    if (openTabs.includes("explore")) {
      const etype = PROP_TO_EXPLORE[prop.key];
      if (etype === "pourbaix") { ids.add("pourbaix"); contextTags.push("Pourbaix Diagram"); }
      else if (etype === "debye") { ids.add("kittel"); contextTags.push("Debye Cv(T)"); }
      else if (etype === "pt" || etype === "vapor") { ids.add("crc"); contextTags.push("P–T / Vapor Pressure"); }
      else if (etype === "ie") { ids.add("nist_asd"); contextTags.push("IE Shell-Jump"); }
      else if (etype === "alloy") { ids.add("hume_rothery"); ids.add("miedema"); contextTags.push("Alloy / Binary Model"); }
    }

    return {
      label: contextTags.join(" + "),
      refs: [...ids].map((id) => REF_BY_ID[id]).filter(Boolean),
    };
  }

  function renderSourcesModal() {
    const { label, refs: activeRefs } = getContextAwareRefs();
    const activeIds = new Set(activeRefs.map((r) => r.id));
    const otherRefs = REFERENCES.filter((r) => !activeIds.has(r.id));

    const renderCard = (r, isActive) => `
      <div class="ref-item${isActive ? " active-ref" : ""}">
        <div class="ref-cat">${esc(r.category)}</div>
        <div class="ref-title">${esc(r.title)}</div>
        <div class="ref-cite">${esc(r.citation)}</div>
        <div class="ref-cov"><strong>Covers:</strong> ${esc(r.coverage)}</div>
        <a class="ref-link" href="#" data-url="${esc(r.url)}">${esc(r.url)} ↗</a>
      </div>`;

    const body = $("sources-body");
    body.innerHTML = `
      <div class="ref-section-hdr primary">
        <span>Active Context: ${esc(label)}</span>
        <button type="button" id="copy-active-cite-btn" class="btn small">Copy Active Citation</button>
      </div>
      ${activeRefs.map((r) => renderCard(r, true)).join("")}
      <div class="ref-section-hdr">All Dataset References (${REFERENCES.length})</div>
      ${otherRefs.map((r) => renderCard(r, false)).join("")}
    `;
    body.querySelectorAll(".ref-link").forEach((a) => a.addEventListener("click", (ev) => { ev.preventDefault(); nativeOpenUrl(a.dataset.url); }));
    $("copy-active-cite-btn")?.addEventListener("click", () => {
      nativeCopy(activeRefs.map((r) => `${r.citation} (${r.url})`).join("\n"), `Copied citation for ${label}.`);
    });
  }

  // ---- Interactions & Events ----
  function onHoverElement(z) {
    state.hoveredZ = z;
    if (z == null) {
      if (state.activeTab === "inspector" || (state.splitOpen && state.splitTab === "inspector")) renderAllPanes();
      return;
    }
    const e = BY_Z[z];
    const prop = currentProp();
    const res = resolveValue(e, prop);
    const vstr = fmtNum(res.value, prop.decimals) + (prop.unit && res.value != null ? ` ${prop.unit}` : "") + (res.meta && res.value != null ? ` [${res.meta}]` : "");
    setStatus(`Z=${z} ${e.symbol} (${e.name}) · ${e.category || ""} · ${prop.short}: ${vstr}${e.space_group ? ` · ${e.space_group}` : ""}`);
    if (state.activeTab === "inspector" || (state.splitOpen && state.splitTab === "inspector")) renderAllPanes();
  }

  function toggleSelectElement(z) {
    if (SINGLE_SELECT_PROPS.has(currentProp().key)) {
      state.selectedZs = [z];
    } else {
      const idx = state.selectedZs.indexOf(z);
      if (idx >= 0) state.selectedZs.splice(idx, 1);
      else state.selectedZs.push(z);
    }
    state.inspectedZ = z;
    renderAll();
    persistSettings();
  }

  function buildCsv() {
    const prop = currentProp();
    const colKeys = [prop.key, ...state.tableCols.filter((k) => PROP_BY_KEY[k] && k !== prop.key)];
    const cols = ["z", "symbol", "name", "category"];
    for (const k of colKeys) {
      const p = PROP_BY_KEY[k];
      if (!p) continue;
      if (p.param_kind === "variant" && p.params?.length) {
        const vkey = getPropParams(p)[p.params[0].id];
        if (!cols.includes(vkey)) cols.push(vkey);
      } else if (!cols.includes(k)) cols.push(k);
    }
    const csvEsc = (v) => (v == null ? "" : /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
    const lines = [cols.join(",")];
    for (const z of [...state.selectedZs].sort((a, b) => a - b)) {
      const e = BY_Z[z];
      lines.push(cols.map((c) => csvEsc(e[c])).join(","));
    }
    return lines.join("\n") + "\n";
  }

  // Draggable Dock Splitter
  const splitter = $("dock-splitter");
  let dragging = false;
  splitter.addEventListener("mousedown", (ev) => { dragging = true; splitter.classList.add("dragging"); ev.preventDefault(); });
  document.addEventListener("mousemove", (ev) => {
    if (!dragging) return;
    const wsRect = $("workspace").getBoundingClientRect();
    if (state.dockPosition === "bottom") {
      state.panelSize = Math.max(180, Math.min(wsRect.height - 220, Math.round(wsRect.bottom - ev.clientY)));
    } else {
      state.panelSize = Math.max(280, Math.min(wsRect.width - 360, Math.round(wsRect.right - ev.clientX)));
    }
    $("panel-area").style.flexBasis = `${state.panelSize}px`;
  });
  document.addEventListener("mouseup", () => {
    if (!dragging) return;
    dragging = false;
    splitter.classList.remove("dragging");
    persistSettings();
  });

  function applyPropertyDefaults(p) {
    state.logScale = Boolean(p.default_log);
    $("log-chk").checked = state.logScale;
    state.colorMin = state.colorMax = "";
    if ($("color-min")) $("color-min").value = "";
    if ($("color-max")) $("color-max").value = "";
    state.fltValMin = state.fltValMax = state.fltValCat = "";
    if ($("flt-val-min")) $("flt-val-min").value = "";
    if ($("flt-val-max")) $("flt-val-max").value = "";
    updateValueFilterUI();
    if (SINGLE_SELECT_PROPS.has(p.key) && state.selectedZs.length > 1) {
      state.selectedZs = [state.selectedZs[state.selectedZs.length - 1]];
      state.scopeMode = "bulk";
    }
    if (p.signed && COLORMAPS.bwr && state.enabledColormaps.includes("bwr")) { state.colormap = "bwr"; $("cmap-select").value = "bwr"; }
    else if (state.colormap === "bwr") {
      const fb = state.enabledColormaps.includes(p.default_cmap || "viridis") ? (p.default_cmap || "viridis") : state.enabledColormaps[0];
      state.colormap = fb; $("cmap-select").value = state.colormap;
    }
  }

  // Top Controls Wiring
  $("cat-select").addEventListener("change", () => {
    state.category = $("cat-select").value;
    populatePropertySelect();
    applyPropertyDefaults(currentProp());
    renderAll();
    persistSettings();
  });

  $("prop-select").addEventListener("change", () => {
    state.property = $("prop-select").value;
    applyPropertyDefaults(currentProp());
    renderAll();
    persistSettings();
  });

  $("cmap-select").addEventListener("change", () => { state.colormap = $("cmap-select").value; renderAll(); persistSettings(); });
  $("reverse-cmap-chk").addEventListener("change", () => { state.reverseCmap = $("reverse-cmap-chk").checked; renderAll(); persistSettings(); });
  $("log-chk").addEventListener("change", () => { state.logScale = $("log-chk").checked; renderAll(); persistSettings(); });

  const wireColorRangeInput = (el, stateKey, getBase) => {
    let prevRaw = "";
    el.addEventListener("focus", () => { prevRaw = el.value; });
    el.addEventListener("keydown", (ev) => {
      if ((ev.key === "ArrowUp" || ev.key === "ArrowDown") && el.value.trim() === "") {
        ev.preventDefault();
        const next = ev.key === "ArrowUp" ? getBase() + autoColorMeta.step : getBase() - autoColorMeta.step;
        el.value = String(Number(next.toPrecision(4)));
        prevRaw = el.value;
        state[stateKey] = el.value;
        renderAll();
      }
    });
    el.addEventListener("input", () => {
      const v = el.value.trim();
      if (prevRaw === "" && v !== "") {
        const n = Number(v), s = autoColorMeta.step;
        if (Math.abs(n - s) < 1e-12 || Math.abs(n + s) < 1e-12) {
          el.value = String(Number((getBase() + (n > 0 ? s : -s)).toPrecision(4)));
        }
      }
      prevRaw = el.value.trim();
      state[stateKey] = prevRaw;
      renderAll();
    });
  };
  wireColorRangeInput($("color-min"), "colorMin", () => autoColorMeta.vmin);
  wireColorRangeInput($("color-max"), "colorMax", () => autoColorMeta.vmax);
  $("color-range-reset-btn").addEventListener("click", () => {
    state.colorMin = state.colorMax = "";
    $("color-min").value = ""; $("color-max").value = "";
    renderAll();
  });

  $("theme-select").addEventListener("change", () => { state.themeMode = $("theme-select").value; applyTheme(); persistSettings(); });

  $("use-color-chk").addEventListener("change", () => { state.useColor = $("use-color-chk").checked; renderAll(); persistSettings(); });
  $("use-size-chk").addEventListener("change", () => { state.useSize = $("use-size-chk").checked; renderAll(); persistSettings(); });
  $("size-shape-select").addEventListener("change", () => { state.sizeShape = $("size-shape-select").value; renderAll(); persistSettings(); });
  $("base-color-select").addEventListener("change", () => { state.baseColorMode = $("base-color-select").value; renderAll(); persistSettings(); });
  $("base-color-custom").addEventListener("input", () => { state.baseColorCustom = $("base-color-custom").value; renderAll(); persistSettings(); });
  document.querySelectorAll("#scope-group .seg-btn").forEach((b) => b.addEventListener("click", () => { state.scopeMode = b.dataset.scope; renderAll(); persistSettings(); }));

  $("select-all-btn").addEventListener("click", () => {
    const prop = currentProp();
    if (SINGLE_SELECT_PROPS.has(prop.key)) return;
    state.selectedZs = ELEMENTS.filter((e) => {
      const v = resolveValue(e, prop).value;
      return v != null && v !== "";
    }).map((e) => e.z);
    if (state.selectedZs.length) state.inspectedZ = state.selectedZs[0];
    renderAll();
    persistSettings();
    setStatus(`Selected all ${state.selectedZs.length} elements with available ${prop.short} data.`);
  });

  $("clear-btn").addEventListener("click", () => {
    state.selectedZs = [];
    state.scopeMode = "bulk";
    state.fltPeriod = state.fltGroup = state.fltBlock = state.fltSeries = "";
    state.fltValMin = state.fltValMax = state.fltValCat = "";
    if ($("flt-val-min")) $("flt-val-min").value = "";
    if ($("flt-val-max")) $("flt-val-max").value = "";
    ["flt-period", "flt-group", "flt-block", "flt-series"].forEach((id) => {
      $(id).value = "";
      $(id).classList.remove("active-flt");
    });
    updateValueFilterUI();
    updateFilterOptions();
    renderAll();
    persistSettings();
  });

  // Per-Panel Independent Zoom (Ctrl + Wheel / Pinch zooms ONLY the hovered panel!)
  const panelZoom = { ptable: 1, pane0: 1, pane1: 1 };
  let lastHoveredPanel = "ptable";

  const applyPanelZoom = (key, z) => {
    const clamped = Math.max(0.7, Math.min(2.2, Math.round(z * 10) / 10));
    panelZoom[key] = clamped;
    const target = key === "ptable" ? $("ptable-grid") : (key === "pane0" ? $("pane-body-0") : $("pane-body-1"));
    if (target) target.style.zoom = String(clamped);
    const label = key === "ptable" ? "Periodic Table" : (key === "pane0" ? "Panel 1" : "Panel 2");
    setStatus(`${label} zoom: ${Math.round(clamped * 100)}% (Ctrl+0 to reset)`);
  };

  for (const [elId, key] of [["ptable-pane", "ptable"], ["pane-0", "pane0"], ["pane-1", "pane1"]]) {
    const el = $(elId);
    if (!el) continue;
    el.addEventListener("mouseenter", () => { lastHoveredPanel = key; });
    el.addEventListener("wheel", (ev) => {
      if (!ev.ctrlKey) return;
      ev.preventDefault();
      ev.stopPropagation();
      const delta = ev.deltaY < 0 ? 0.1 : -0.1;
      applyPanelZoom(key, panelZoom[key] + delta);
    }, { passive: false });
  }

  document.addEventListener("keydown", (ev) => {
    if (ev.ctrlKey && ev.key === "0") {
      ev.preventDefault();
      applyPanelZoom(lastHoveredPanel, 1.0);
    }
  });
  $("search-input").addEventListener("keydown", (ev) => {
    if (ev.key !== "Enter") return;
    const q = ev.target.value.trim().toLowerCase();
    if (!q) return;
    const m = /^\d+$/.test(q) ? BY_Z[Number(q)] : (ELEMENTS.find((e) => e.symbol.toLowerCase() === q || e.name.toLowerCase() === q) || ELEMENTS.find((e) => e.name.toLowerCase().startsWith(q)));
    if (m) { toggleSelectElement(m.z); ev.target.value = ""; }
    else setStatus(`No element matching "${q}"`);
  });

  // Pane Tabs, Split & Dock Toggle
  document.querySelectorAll(".pane-tabs").forEach((bar) => {
    const pIdx = Number(bar.dataset.pane);
    bar.querySelectorAll(".tab-btn").forEach((b) => b.addEventListener("click", () => {
      if (pIdx === 0) state.activeTab = b.dataset.tab;
      else state.splitTab = b.dataset.tab;
      syncLayout();
      renderAllPanes();
      persistSettings();
    }));
  });

  $("split-toggle-btn").addEventListener("click", () => { state.splitOpen = !state.splitOpen; syncLayout(); renderAllPanes(); persistSettings(); });
  $("close-split-btn").addEventListener("click", () => { state.splitOpen = false; syncLayout(); persistSettings(); });
  $("dock-toggle-btn").addEventListener("click", () => {
    state.dockPosition = state.dockPosition === "bottom" ? "right" : "bottom";
    state.panelSize = state.dockPosition === "bottom" ? 310 : 440;
    syncLayout();
    persistSettings();
  });

  // Popovers & Modals
  const visualPop = $("visual-popover");
  $("visual-btn").addEventListener("click", (ev) => { ev.stopPropagation(); visualPop.classList.toggle("hidden"); });
  visualPop.addEventListener("click", (ev) => ev.stopPropagation());
  // Standardized PT Export Button -> Unified Tabbed Export Modal
  $("pt-export-btn").addEventListener("click", () => {
    visualPop.classList.add("hidden");
    const prop = currentProp();
    openImageExportModal({
      title: `Export Periodic Table: ${prop.short}`,
      baseName: `litept_table_${prop.key}`,
      buildSvg: (bgOpt) => buildStandardizedPeriodicTableSvg(bgOpt),
      baseW: 1200,
      baseH: 680,
    });
  });

  // Unified Export Modal Controls
  document.querySelectorAll("#exp-scale-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    expState.scale = Number(b.dataset.scale);
    updateExportModalUI();
  }));
  $("exp-bg-select").addEventListener("change", () => { expState.bgMode = $("exp-bg-select").value; updateExportModalUI(); });
  $("exp-bg-custom").addEventListener("input", () => { expState.customColor = $("exp-bg-custom").value; });
  $("exp-copy-btn").addEventListener("click", () => {
    const tab = expState.tabs[expState.activeIdx];
    if (tab?.onCopy) {
      $("export-img-modal").classList.add("hidden");
      tab.onCopy();
    }
  });
  $("exp-confirm-btn").addEventListener("click", () => {
    const tab = expState.tabs[expState.activeIdx];
    $("export-img-modal").classList.add("hidden");
    if (tab?.onConfirm) tab.onConfirm();
  });
  const closeExpModal = () => $("export-img-modal").classList.add("hidden");
  $("exp-close-btn").addEventListener("click", closeExpModal);
  $("exp-cancel-btn").addEventListener("click", closeExpModal);
  $("export-img-modal").addEventListener("click", (ev) => { if (ev.target === $("export-img-modal")) closeExpModal(); });

  // ---- Built-in Compact Themes & Colormaps Gallery (generated from tiny hex palettes!) ----
  function mixHex(h1, h2, t) {
    const [r1, g1, b1] = hexToRgb(h1), [r2, g2, b2] = hexToRgb(h2);
    return rgbToHex(Math.round(r1 + (r2 - r1) * t), Math.round(g1 + (g2 - g1) * t), Math.round(b1 + (b2 - b1) * t));
  }

  function makeTheme(dark, bg, surface, text, accent) {
    const [ar, ag, ab] = hexToRgb(accent);
    return {
      dark: Boolean(dark),
      vars: {
        "--bg": bg,
        "--surface": surface,
        "--surface-alt": mixHex(bg, surface, 0.45),
        "--border": mixHex(surface, text, dark ? 0.14 : 0.16),
        "--border-strong": mixHex(surface, text, dark ? 0.28 : 0.30),
        "--text": text,
        "--text-muted": mixHex(text, surface, 0.36),
        "--accent": accent,
        "--accent-soft": `rgba(${ar},${ag},${ab},${dark ? 0.17 : 0.13})`,
        "--ball-bg": mixHex(bg, surface, 0.35),
      },
    };
  }

  function makeCmap(type, hexes) {
    return {
      type,
      stops: hexes.map((h, i) => [i / (hexes.length - 1), hexToRgb(h)]),
    };
  }

  const BUILTIN_THEMES = {
    "Light": { builtinCss: true, dark: false, vars: { "--bg": "#F8FAFC", "--surface": "#FFFFFF", "--text": "#0F172A", "--accent": "#2563EB", "--text-muted": "#64748B" } },
    "Dark": { builtinCss: true, dark: true, vars: { "--bg": "#0B1220", "--surface": "#131D31", "--text": "#F1F5F9", "--accent": "#3B82F6", "--text-muted": "#94A3B8" } },
    "Nord": makeTheme(1, "#242933", "#2E3440", "#ECEFF4", "#88C0D0"),
    "Catppuccin Mocha": makeTheme(1, "#11111B", "#1E1E2E", "#CDD6F4", "#89B4FA"),
    "Catppuccin Macchiato": makeTheme(1, "#181926", "#24273A", "#CAD3F5", "#8AADF4"),
    "Catppuccin Latte": makeTheme(0, "#EFF1F5", "#FFFFFF", "#4C4F69", "#1E66F5"),
    "Dracula": makeTheme(1, "#1E1F29", "#282A36", "#F8F8F2", "#FF79C6"),
    "Tokyo Night": makeTheme(1, "#16161E", "#1A1B26", "#C0CAF5", "#7AA2F7"),
    "Tokyo Night Storm": makeTheme(1, "#1F2335", "#24283B", "#C0CAF5", "#7DCFFF"),
    "Gruvbox Dark": makeTheme(1, "#1D2021", "#282828", "#EBDBB2", "#FE8019"),
    "Gruvbox Light": makeTheme(0, "#FBF1C7", "#F9F5D7", "#3C3836", "#D65D0E"),
    "Solarized Dark": makeTheme(1, "#002B36", "#073642", "#EEE8D5", "#268BD2"),
    "Solarized Light": makeTheme(0, "#FDF6E3", "#FFFDF5", "#073642", "#268BD2"),
    "One Dark": makeTheme(1, "#21252B", "#282C34", "#ABB2BF", "#61AFEF"),
    "One Light": makeTheme(0, "#FAFAFA", "#FFFFFF", "#383A42", "#4078F2"),
    "Rosé Pine": makeTheme(1, "#191724", "#1F1D2E", "#E0DEF4", "#EBBCBA"),
    "Rosé Pine Dawn": makeTheme(0, "#FAF4ED", "#FFFAF3", "#575279", "#D7827E"),
    "Everforest Dark": makeTheme(1, "#272E33", "#2E383C", "#D3C6AA", "#A7C080"),
    "Everforest Light": makeTheme(0, "#FDF6E3", "#FFFBEF", "#5C6A72", "#8DA101"),
    "Kanagawa": makeTheme(1, "#16161D", "#1F1F28", "#DCD7BA", "#7E9CD8"),
    "Ayu Dark": makeTheme(1, "#0B0E14", "#0F1419", "#BFBDB6", "#FFB454"),
    "Monokai Pro": makeTheme(1, "#221F22", "#2D2A2E", "#FCFCFA", "#FFD866"),
    "GitHub Dark": makeTheme(1, "#0D1117", "#161B22", "#E6EDF3", "#58A6FF"),
    "Night Owl": makeTheme(1, "#011627", "#0B2942", "#D6DEEB", "#82AAFF"),
    "Material Ocean": makeTheme(1, "#0F111A", "#1A1C25", "#A6ACCD", "#89DDFF"),
    "Synthwave 84": makeTheme(1, "#241B2F", "#262335", "#FFFFFF", "#FF7EDB"),
  };

  const BUILTIN_CMAPS = {
    viridis: { type: "Default", stops: COLORMAPS.viridis },
    plasma: { type: "Default", stops: COLORMAPS.plasma },
    cividis: { type: "Default", stops: COLORMAPS.cividis },
    inferno: { type: "Default", stops: COLORMAPS.inferno },
    YlGnBu: { type: "Default", stops: COLORMAPS.YlGnBu },
    bwr: { type: "Default · Diverging", stops: COLORMAPS.bwr },
    coolwarm: { type: "Default · Diverging", stops: COLORMAPS.coolwarm },
    turbo: makeCmap("Perceptual", ["#30123B", "#28BCEB", "#A4FC3C", "#FB7E21", "#7A0403"]),
    magma: makeCmap("Perceptual", ["#000004", "#51127C", "#B73779", "#FC8961", "#FCFDBF"]),
    mako: makeCmap("Perceptual", ["#0B0405", "#382A54", "#357BA3", "#60CEAC", "#DEF5E5"]),
    rocket: makeCmap("Perceptual", ["#03051A", "#611F53", "#CB1B4F", "#F58860", "#FAEBDD"]),
    crest: makeCmap("Sequential", ["#A5CC9F", "#60A698", "#2C7C8E", "#255184", "#2C3172"]),
    flare: makeCmap("Sequential", ["#EDB181", "#E77362", "#C44167", "#842969", "#4B1D52"]),
    thermal: makeCmap("cmocean", ["#042333", "#483B82", "#A84875", "#EE8A45", "#E8FA5B"]),
    haline: makeCmap("cmocean", ["#2A186C", "#21628A", "#489C7A", "#9ACB5F", "#FDEE99"]),
    deep: makeCmap("cmocean", ["#FDFDCC", "#91D2A4", "#3E9B9F", "#3B588F", "#281A2C"]),
    algae: makeCmap("cmocean", ["#D6F9CF", "#7ECE86", "#379A60", "#19654A", "#122414"]),
    matter: makeCmap("cmocean", ["#FDEDB0", "#F29A68", "#CA4B5C", "#7F2462", "#2F0F3D"]),
    solar: makeCmap("cmocean", ["#331418", "#752D16", "#B36210", "#D9A721", "#E1FD4B"]),
    ice: makeCmap("cmocean", ["#040613", "#30397C", "#3E7DB0", "#7FC3D6", "#EAFCFD"]),
    spectral: makeCmap("Diverging", ["#9E0142", "#F46D43", "#FFFFBF", "#66C2A5", "#5E4FA2"]),
    RdYlBu: makeCmap("Diverging", ["#A50026", "#F46D43", "#FFFFBF", "#74ADD1", "#313695"]),
    RdBu: makeCmap("Diverging", ["#67001F", "#D6604D", "#F7F7F7", "#4393C3", "#053061"]),
    PiYG: makeCmap("Diverging", ["#8E0152", "#DE77AE", "#F7F7F7", "#7FBC41", "#276419"]),
    PRGn: makeCmap("Diverging", ["#40004B", "#9970AB", "#F7F7F7", "#5AAE61", "#00441B"]),
    BrBG: makeCmap("Diverging", ["#543005", "#BF812D", "#F5F5F5", "#35978F", "#003C30"]),
    PuOr: makeCmap("Diverging", ["#7F3B08", "#E08214", "#F7F7F7", "#8073AC", "#2D004B"]),
    ocean: makeCmap("Sequential", ["#001833", "#004A7C", "#0091AD", "#66D2D6", "#E8F9FD"]),
    terrain: makeCmap("Sequential", ["#33339A", "#009966", "#CCD666", "#996633", "#F5F5F5"]),
    cubehelix: makeCmap("Sequential", ["#000000", "#184739", "#777934", "#C797BD", "#FFFFFF"]),
    twilight: makeCmap("Cyclic", ["#E2D9E2", "#5E76AD", "#2F1436", "#A65658", "#E2D9E2"]),
  };

  let galleryTab = "themes";
  let savedCmapBeforePreview = null;

  function clearGalleryPreview() {
    let changed = false;
    if (previewThemeObj) { previewThemeObj = null; changed = true; }
    if (previewCmap) {
      previewCmap = null;
      if (savedCmapBeforePreview) { state.colormap = savedCmapBeforePreview; savedCmapBeforePreview = null; }
      changed = true;
    }
    if (changed) renderAll();
  }

  function renderGalleryGrid() {
    const grid = $("gallery-grid");
    const q = $("gallery-search").value.trim().toLowerCase();

    if (galleryTab === "themes") {
      const entries = Object.entries(BUILTIN_THEMES).filter(([name]) => !q || name.toLowerCase().includes(q));
      const onlyOne = state.enabledThemes.length <= 1;
      grid.innerHTML = entries.map(([name, tObj]) => {
        const installed = state.enabledThemes.includes(name);
        const isPrev = previewThemeObj === tObj;
        const lockLast = installed && onlyOne;
        const v = tObj.vars || {};
        const swatches = [v["--bg"], v["--surface"], v["--text"], v["--accent"], v["--text-muted"]].filter(Boolean);
        return `<div class="gal-card${isPrev ? " previewing" : ""}">
          <div class="gal-head">
            <span class="gal-title">${esc(name)}</span>
            <span class="gal-tag">${tObj.builtinCss ? "Default · " : ""}${tObj.dark ? "Dark" : "Light"}</span>
          </div>
          <div class="gal-swatches">${swatches.map((c) => `<span class="gal-swatch" style="background:${c}" title="${c}"></span>`).join("")}</div>
          <div class="gal-actions">
            <button type="button" class="btn small gal-prev-th" data-name="${esc(name)}">${isPrev ? "Previewing" : "Preview"}</button>
            <button type="button" class="btn small gal-dl-th" data-name="${esc(name)}"${lockLast ? ' disabled title="At least one theme must remain in your dropdown"' : ""} style="${installed ? "border-color:#10B981;color:#10B981" : ""}">${installed ? "✓ Added" : "+ Add"}</button>
          </div>
        </div>`;
      }).join("") || `<div class="empty-hint">No themes matching "${esc(q)}".</div>`;

      grid.querySelectorAll(".gal-prev-th").forEach((b) => b.addEventListener("click", () => {
        const name = b.dataset.name;
        previewThemeObj = BUILTIN_THEMES[name];
        applyTheme();
        $("packs-status").textContent = `Previewing theme "${name}" — click + Add to keep it in your Theme dropdown, or Close to revert.`;
        renderGalleryGrid();
      }));
      grid.querySelectorAll(".gal-dl-th").forEach((b) => b.addEventListener("click", () => {
        const name = b.dataset.name;
        const idx = state.enabledThemes.indexOf(name);
        if (idx >= 0) {
          if (state.enabledThemes.length <= 1) {
            $("packs-status").textContent = "At least one theme must remain enabled.";
            return;
          }
          state.enabledThemes.splice(idx, 1);
          delete state.customThemes[name];
          $("packs-status").textContent = `Removed "${name}" from your Theme dropdown.`;
        } else {
          state.enabledThemes.push(name);
          if (!BUILTIN_THEMES[name].builtinCss) state.customThemes[name] = BUILTIN_THEMES[name];
          state.themeMode = themeKeyToMode(name);
          previewThemeObj = null;
          $("packs-status").textContent = `Added & applied "${name}"!`;
        }
        syncCustomPacksToControls();
        applyTheme();
        persistSettings();
        renderGalleryGrid();
      }));
    } else {
      const entries = Object.entries(BUILTIN_CMAPS).filter(([name]) => !q || name.toLowerCase().includes(q));
      const onlyOne = state.enabledColormaps.length <= 1;
      grid.innerHTML = entries.map(([name, raw]) => {
        const stops = raw.stops;
        const ctype = raw.type;
        const installed = state.enabledColormaps.includes(name);
        const lockLast = installed && onlyOne;
        const isPrev = previewCmap && previewCmap.name === name;
        const grad = stops.map(([t, rgb]) => `rgb(${rgb[0]},${rgb[1]},${rgb[2]}) ${(t * 100).toFixed(0)}%`).join(", ");
        return `<div class="gal-card${isPrev ? " previewing" : ""}">
          <div class="gal-head">
            <span class="gal-title">${esc(name)}</span>
            <span class="gal-tag">${esc(ctype)}</span>
          </div>
          <div class="gal-grad" style="background:linear-gradient(90deg, ${grad})"></div>
          <div class="gal-actions">
            <button type="button" class="btn small gal-prev-cm" data-name="${esc(name)}">${isPrev ? "Previewing" : "Preview"}</button>
            <button type="button" class="btn small gal-dl-cm" data-name="${esc(name)}"${lockLast ? ' disabled title="At least one colormap must remain in your dropdown"' : ""} style="${installed ? "border-color:#10B981;color:#10B981" : ""}">${installed ? "✓ Added" : "+ Add"}</button>
          </div>
        </div>`;
      }).join("") || `<div class="empty-hint">No colormaps matching "${esc(q)}".</div>`;

      grid.querySelectorAll(".gal-prev-cm").forEach((b) => b.addEventListener("click", () => {
        const name = b.dataset.name;
        const stops = BUILTIN_CMAPS[name].stops;
        if (!savedCmapBeforePreview) savedCmapBeforePreview = state.colormap;
        previewCmap = { name, stops };
        state.colormap = name;
        renderPeriodicTable();
        renderAllPanes();
        $("packs-status").textContent = `Previewing colormap "${name}" — click + Add to keep it in your Colormap dropdown, or Close to revert.`;
        renderGalleryGrid();
      }));
      grid.querySelectorAll(".gal-dl-cm").forEach((b) => b.addEventListener("click", () => {
        const name = b.dataset.name;
        const stops = BUILTIN_CMAPS[name].stops;
        const idx = state.enabledColormaps.indexOf(name);
        if (idx >= 0) {
          if (state.enabledColormaps.length <= 1) {
            $("packs-status").textContent = "At least one colormap must remain enabled.";
            return;
          }
          state.enabledColormaps.splice(idx, 1);
          delete state.customColormaps[name];
          $("packs-status").textContent = `Removed "${name}" from your Colormap dropdown.`;
        } else {
          state.enabledColormaps.push(name);
          if (!DEFAULT_CMAP_KEYS.includes(name)) state.customColormaps[name] = stops;
          COLORMAPS[name] = stops;
          state.colormap = name;
          previewCmap = null;
          savedCmapBeforePreview = null;
          $("packs-status").textContent = `Added & applied "${name}"!`;
        }
        syncCustomPacksToControls();
        renderAll();
        persistSettings();
        renderGalleryGrid();
      }));
    }
  }

  const closePacksModal = () => {
    clearGalleryPreview();
    $("packs-modal").classList.add("hidden");
  };

  $("online-packs-btn").addEventListener("click", () => {
    visualPop.classList.add("hidden");
    $("packs-modal").classList.remove("hidden");
    $("packs-status").textContent = `${Object.keys(BUILTIN_THEMES).length} themes & ${Object.keys(BUILTIN_CMAPS).length} scientific colormaps ready offline. Click Preview to test live, or + Add to include in your dropdowns.`;
    renderGalleryGrid();
  });
  $("packs-close-btn").addEventListener("click", closePacksModal);
  $("packs-modal").addEventListener("click", (ev) => { if (ev.target === $("packs-modal")) closePacksModal(); });
  $("gallery-search").addEventListener("input", renderGalleryGrid);
  document.querySelectorAll("#gallery-tab-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    galleryTab = b.dataset.gtab;
    document.querySelectorAll("#gallery-tab-group .seg-btn").forEach((x) => x.classList.toggle("active", x.dataset.gtab === galleryTab));
    renderGalleryGrid();
  }));

  document.addEventListener("click", () => {
    visualPop.classList.add("hidden");
    document.querySelectorAll(".plot-pop").forEach((p) => p.classList.add("hidden"));
  });

  $("cols-close-btn").addEventListener("click", () => $("cols-modal").classList.add("hidden"));
  $("cols-default-btn").addEventListener("click", () => { state.tableCols = DEFAULT_TABLE_COLS.filter((k) => PROP_BY_KEY[k]); openColsModal(); renderAllPanes(); persistSettings(); });
  $("cols-modal").addEventListener("click", (ev) => { if (ev.target === $("cols-modal")) $("cols-modal").classList.add("hidden"); });

  $("close-diag-modal-btn").addEventListener("click", () => $("diag-modal").classList.add("hidden"));
  $("diag-modal").addEventListener("click", (ev) => { if (ev.target === $("diag-modal")) $("diag-modal").classList.add("hidden"); });

  $("sources-btn").addEventListener("click", () => { visualPop.classList.add("hidden"); renderSourcesModal(); $("sources-modal").classList.remove("hidden"); });
  $("close-sources-btn").addEventListener("click", () => $("sources-modal").classList.add("hidden"));
  $("sources-modal").addEventListener("click", (ev) => { if (ev.target === $("sources-modal")) $("sources-modal").classList.add("hidden"); });
  $("copy-citations-btn").addEventListener("click", () => nativeCopy(REFERENCES.map((r) => `[${r.category}] ${r.citation} (${r.url})`).join("\n"), "Copied all data citations to clipboard."));
  $("request-dataset-btn").addEventListener("click", () => nativeOpenUrl("https://github.com/SWeav02/litept/issues/new?template=dataset-request.yml"));

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      visualPop.classList.add("hidden");
      document.querySelectorAll(".plot-pop").forEach((p) => p.classList.add("hidden"));
      $("sources-modal").classList.add("hidden");
      $("diag-modal").classList.add("hidden");
      $("cols-modal").classList.add("hidden");
      $("export-img-modal").classList.add("hidden");
      closePacksModal();
    }
  });

  // Boot!
  if (!IS_NATIVE_SHELL) $("repo-btn")?.classList.remove("hidden");
  initControls();
  renderAll();
})();
