(() => {
  "use strict";

  const BOOT = window.__PERILENS_BOOTSTRAP__;
  const ELEMENTS = Array.isArray(BOOT.elements)
    ? BOOT.elements
    : BOOT.elements.r.map((row) => {
        const obj = {};
        for (let i = 0; i < BOOT.elements.c.length; i++) {
          if (row[i] !== null) obj[BOOT.elements.c[i]] = row[i];
        }
        return obj;
      });
  const PROPERTIES = BOOT.properties;
  const REFERENCES = BOOT.references;
  const PROP_SOURCES = BOOT.propertySources || {};
  const REF_BY_ID = Object.fromEntries(REFERENCES.map((r) => [r.id, r]));

  const BY_Z = Object.fromEntries(ELEMENTS.map((e) => [e.z, e]));
  const BY_SYM = Object.fromEntries(ELEMENTS.map((e) => [e.symbol, e]));
  const PROP_BY_KEY = Object.fromEntries(PROPERTIES.map((p) => [p.key, p]));

  const COLORMAPS = Object.fromEntries(
    Object.entries(BOOT.colormaps || {}).map(([k, stops]) => [k, stops.map(([t, rgb]) => [t, [...rgb]])])
  );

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

  const PROP_DESCRIPTIONS = {
    ionic_radius: "Effective radius of an ion in a crystal lattice (Shannon 1976), varying with oxidation state, coordination number, and spin state.",
    atomic_radius_group: "Characteristic size of a neutral atom, either empirical in crystals (Slater) or quantum-mechanical non-bonded isosurface (Rahm).",
    covalent_radius: "Half the equilibrium distance between two covalently bonded identical atoms (single, double, or triple bond).",
    metallic_radius_group: "Half the interatomic distance between nearest-neighbor atoms in a pure metallic crystal.",
    vdw_radius_group: "Effective distance of closest non-bonded approach between two atoms governed by van der Waals forces.",
    electronegativity: "Tendency of an atom to attract shared electrons in a chemical bond, selectable across Pauling, Allen, Allred-Rochow, Mulliken (eV), and other scales.",
    chemical_hardness: "Conceptual DFT reactivity indices derived from IE1 and EA (Pearson 1988; Parr 1999): absolute hardness η, global softness S, and electrophilicity index ω.",
    oxide_character: "Acid-base character (Basic, Amphoteric, Acidic) of the element's primary or highest-oxidation-state oxide, with representative formula shown in metadata.",
    hydration_enthalpy: "Standard aqueous hydration enthalpy ΔH°hyd (kJ/mol) of the reference common ion (Marcus 1991; Smith 1977).",
    galvanic_potential: "Open-circuit corrosion potential (V vs. SCE) in flowing ambient seawater at 25 °C (ASTM G82 / MIL-STD-889D); opens the Galvanic Ladder & Compatibility Matrix in Explore.",
    ionization_energy: "Minimum energy (eV) required to remove the nth electron from an isolated gaseous atom or ion.",
    electron_affinity: "Energy released when an electron is added to a neutral gaseous atom to form a negative ion.",
    electronic_configuration: "Ground-state electron configuration formatted with noble-gas core notation, colored by orbital block (s, p, d, f).",
    unpaired_electrons: "Number of unpaired electrons in the ground-state atom according to Hund's rule.",
    valence_electrons: "Number of outer-shell electrons available to participate in chemical bonding.",
    z_eff: "Effective nuclear charge experienced by a valence electron after accounting for inner-shell electron shielding (Clementi–Raimondi).",
    oxidation_state_metric: "Textbook oxidation states: view all common states at once (colored by most common state), or switch to Most Common (Greenwood & Earnshaw), Max, Min, or Count.",
    std_reduction_potential: "Standard electrode potential E° (V vs. SHE at 298 K) or the reference redox couple (e.g., Fe²⁺/Fe) colored by E°.",
    pourbaix_diagram: "Aqueous electrochemical stability (E vs. pH at 298 K) showing Immunity, Passivation, and Corrosion domains in the Explore tab.",
    dipole_polarizability: "Ease with which an atom's electron cloud is distorted by an external electric field (atomic units).",
    dispersion_c6: "London dispersion van der Waals C6 coefficient (a.u.) describing long-range induced-dipole attraction: Gould–Bučko TDDFT or Standard.",
    gas_basicity_group: "Gas-phase protonation thermodynamics (kJ/mol): Proton Affinity (−ΔH°) or Gas Basicity (−ΔG° at 298 K).",
    phase_temp: "Standard phase-transition temperature (K) at 1 atm: Melting Point, Boiling Point, Critical Temperature, or Triple Point.",
    phase_at_temp: "Physical state (Solid, Liquid, or Gas) at 1 atm for any user-selected temperature T (0–6000 K), including equilibrium solid allotrope labels.",
    cohesive_energy: "Energy required to disassemble a solid crystal into isolated neutral atoms at 0 K (eV/atom).",
    elastic_modulus: "Mechanical stiffness of the elemental solid: Bulk (compression), Young's (tension), or Shear modulus (GPa); opens Ashby Selection Maps in Explore.",
    mech_performance: "Zero-byte derived engineering indices: Pugh ductility ratio (B/G > 1.75 ductile), Ashby stiffness indices (E/ρ, E½/ρ, E⅓/ρ), and acoustic impedance Z = ρ·v.",
    thermal_transport: "Zero-byte derived thermal indices for condensed phases: thermal diffusivity α = κ/(ρ·cp), effusivity e, volumetric heat capacity ρ·cp, and distortion resistance κ/αL.",
    temp_coeff_resistance: "Temperature coefficient of electrical resistance αR at 293 K (10⁻³ K⁻¹): positive for metals, negative for semiconductors and graphite.",
    band_gap: "Electronic band gap Eg (eV) separating valence and conduction bands in elemental semiconductors and molecular insulators.",
    poissons_ratio: "Ratio of transverse contraction strain to longitudinal extension strain under uniaxial tension.",
    hardness: "Mechanical hardness of the elemental solid across Mohs (1–10), Vickers (MPa), and Brinell (MPa) indentation scales.",
    molar_volume: "Volume occupied by 1 mole of the elemental solid or liquid at STP (atomic weight / density, cm³/mol).",
    speed_of_sound: "Longitudinal acoustic wave velocity through the elemental solid, liquid, or gas at standard conditions.",
    superconducting_tc: "Critical temperature (K) below which the element exhibits zero electrical resistance at ambient pressure.",
    density: "Mass per unit volume (g/cm³) of the element in its standard state near room temperature.",
    thermal_conductivity: "Ability of the material to conduct heat (W/(m·K)) at room temperature.",
    electrical_transport: "Room-temperature electrical transport: Conductivity (MS/m), Resistivity (nΩ·m), Specific Conductivity (σ/ρ), and Wiedemann–Franz Lorenz number L.",
    heat_capacity: "Heat energy required to raise the temperature of the element by 1 K at constant pressure: Specific (J/(g·K)) or Molar (J/(mol·K)).",
    debye_temperature: "Characteristic temperature ΘD marking the highest phonon vibration frequency in a crystal; opens Debye Cv(T) in Explore.",
    enthalpy: "Standard molar enthalpies (kJ/mol): Heat of Fusion (melting), Heat of Vaporization (boiling), or monatomic Heat of Formation.",
    work_function: "Minimum energy (eV) needed to remove an electron from the Fermi level of a solid surface into vacuum.",
    thermal_expansion: "Fractional change in linear length per kelvin of temperature increase (10⁻⁶ K⁻¹).",
    lattice_constant: "Conventional unit-cell parameter a (Å) and axial ratio c/a for non-cubic structures; opens simulated Powder XRD in Explore.",
    lattice_structure: "Bravais lattice / structure type (e.g., FCC, BCC, HCP, DHCP, Diamond) at ambient conditions; opens simulated Powder XRD in Explore.",
    allotropic_transitions: "1 atm equilibrium solid-state allotropic polymorphs and transition temperatures (Massalski 1990; Young 1991).",
    space_group: "Hermann–Mauguin symmetry symbol and ITA number (1–230) of the ambient crystal structure, colored by parent Crystal System; opens simulated Powder XRD in Explore.",
    crystal_system: "One of the 7 crystallographic symmetry families (Cubic, Hexagonal, Trigonal, Tetragonal, Orthorhombic, Monoclinic, Triclinic).",
    magnetic_ordering: "Bulk magnetic behavior at room temperature (~298 K): Ferromagnetic, Antiferromagnetic, Paramagnetic, or Diamagnetic.",
    magnetic_transition_temp: "Curie temperature (TC) for ferromagnets or Néel temperature (TN) for antiferromagnets (K).",
    magnetic_susceptibility: "Molar magnetic susceptibility χm (10⁻⁶ cm³/mol at 298 K): negative values indicate diamagnetism, positive values indicate paramagnetism.",
    standard_molar_entropy: "Standard molar entropy S° at 298.15 K and 1 bar (J/(mol·K)), per mole of atoms for reference elements.",
    fermi_energy: "Highest occupied electron energy level in a metal at 0 K (eV), governing electronic heat capacity and conductivity.",
    refractive_index: "Optical refractive index n = c/v (at 589 nm for gases at STP and standard optical wavelengths for transparent/semiconductor solids).",
    xray_energy: "Characteristic X-ray emission lines (Kα1, Kβ1, Lα1) and absorption edges (K, L3) in keV; opens X-ray Spectrum & Moseley's Law in Explore.",
    atomic_emission: "Persistent optical/UV atomic emission lines from NIST ASD (strongest visible & primary analytical wavelengths, nm); opens Emission/Absorption Strip in Explore.",
    nuclear_binding_energy: "AME2020 nuclear binding energy per nucleon B/A (MeV/nucleon) and derived N/Z ratio for dominant/longest-lived isotopes; opens Binding Curve in Explore.",
    nmr_parameters: "Quantitative NMR constants (IUPAC / Pyykkö 2018): gyromagnetic ratio γ/2π (MHz/T), Larmor frequency at 11.74 T (500 MHz ¹H), receptivity Dc vs ¹³C, and quadrupole moment Q (fm²).",
    stable_isotopes: "Naturally occurring stable isotopes (NUBASE/IUPAC): view mass numbers, relative abundances (%), total count, or dominant isotope abundance (%).",
    longest_half_life_s: "Half-life of the longest-lived radioisotope for radioactive elements (NUBASE2020), spanning from sub-millisecond superheavy elements to billions of years.",
    nmr_active: "Whether the element has naturally abundant spin-1/2 or quadrupolar nuclei suitable for NMR spectroscopy; opens NMR Frequency & Receptivity in Explore.",
    neutron_cross_section: "Thermal neutron (2200 m/s) absorption cross-section σabs (b), coherent scattering length bc (fm), and coherent/incoherent scattering cross-sections (Sears 1992).",
    radioactivity: "Whether all known isotopes of the element are radioactive or at least one stable isotope exists.",
    alloy_compatibility: "Evaluates binary Hume–Rothery solid-solution rules and Miedema / regular-solution binary phase diagrams in the Explore tab.",
    miedema_molar_volume: "Molar volume (cm³/mol) parameterized for Miedema's semi-empirical alloy cohesion model.",
    miedema_electron_density: "Electron density at the Wigner–Seitz cell boundary (density units) used in Miedema alloy enthalpy calculations.",
    abundance: "Elemental mass abundance (mg/kg) across 12 reservoirs: Earth's crust, world soil, bulk silicate Earth, core, whole Earth, CI chondrites, oceans, rivers, dry air, human body, Sun photosphere, and universe.",
    goldschmidt_class: "Goldschmidt geochemical partitioning class (Lithophile, Siderophile, Chalcophile, Atmophile) governing element distribution between core, mantle, crust, and atmosphere.",
    ocean_residence_time: "Mean oceanic residence time (yr) and water-column vertical profile (Conservative, Nutrient-Type, Scavenged, Redox-Sensitive) in seawater (Bruland & Lohan 2003).",
    price_per_kg: "Approximate reference market price per kilogram of the pure element (USD/kg).",
    supply_risk: "British Geological Survey (BGS) supply-chain & geopolitical metrics: Risk Index (1–10), Top Producer/Reserve Share (%), and World Bank Political Stability (0–100).",
    recycling_rate: "Estimated end-of-life functional recycling rate (%) globally.",
    substitutability: "Qualitative BGS rating (Low, Medium, High) of how easily the element can be replaced by alternative materials in industrial applications.",
    is_monoisotopic: "Marks elements that occur naturally as a single stable isotope (e.g., Be, F, Na, Al, P, Mn, Co, Au).",
    pettifor_number: "Pettifor's 1D chemical scale (1–103) ordering elements by bonding similarity so binary compounds with the same crystal structure cluster together in structure maps.",
    toxicity_class: "Qualitative elemental/acute chemical hazard rating (Low, Moderate, High, Severe, or Radiotoxic) based on NIOSH/GHS toxicological and radiological hazard profiles.",
    exposure_limit_mg_m3: "Occupational 8-hour Time-Weighted Average (TWA) airborne exposure limit (mg/m³) from NIOSH REL / OSHA PEL; lower values indicate stricter limits and higher toxicity.",
    dietary_intake: "Adult male (19–50 yr) Dietary Reference Intake (NASEM/IOM 1997–2019): RDA/AI (mg/day), total-food Tolerable Upper Limit (UL), and derived safety margin (UL/RDA).",
    medical_use: "Clinical and nuclear-medicine uses (Diagnostic Imaging, Radiotherapy, Contrast Agent, Therapeutic Drug, Biomaterial / Implant) and key clinical isotopes or agents.",
    biological_role: "Biological role of the element in human physiology: Bulk Essential, Trace Essential, Beneficial, Non-Essential, or Toxic (Emsley; Fraústo da Silva & Williams; EFSA).",
    atomic_weight: "IUPAC standard atomic weight (unified atomic mass units, u) weighted by natural terrestrial isotopic abundance.",
    standard_phase: "Physical state of the element (Solid, Liquid, or Gas) at standard temperature and pressure (298 K, 1 atm).",
    discovery_year: "Historical year of the element's discovery or first isolation.",
  };

  // Properties where only a single element of focus is meaningful (no multi-select comparison)
  const SINGLE_SELECT_PROPS = new Set(["pourbaix_diagram"]);

  // Map main Property key -> contextual Explore view
  const PROP_TO_EXPLORE = {
    pourbaix_diagram: "pourbaix",
    phase_temp: "pt",
    phase_at_temp: "pt",
    enthalpy: "vapor",
    debye_temperature: "debye",
    heat_capacity: "debye",
    ionization_energy: "ie",
    alloy_compatibility: "alloy",
    miedema_molar_volume: "alloy",
    miedema_electron_density: "alloy",
    space_group: "xrd",
    crystal_system: "xrd",
    lattice_constant: "xrd",
    lattice_structure: "xrd",
    xray_energy: "xray",
    atomic_emission: "emission",
    nmr_active: "nmr",
    nmr_parameters: "nmr",
    nuclear_binding_energy: "nuclear",
    stable_isotopes: "nuclear",
    longest_half_life_s: "nuclear",
    radioactivity: "nuclear",
    elastic_modulus: "ashby",
    mech_performance: "ashby",
    thermal_transport: "ashby",
    thermal_conductivity: "ashby",
    thermal_expansion: "ashby",
    electrical_transport: "ashby",
    poissons_ratio: "ashby",
    galvanic_potential: "galvanic",
    abundance: "abundance_profile",
    goldschmidt_class: "abundance_profile",
    ocean_residence_time: "abundance_profile",
    dietary_intake: "dosage",
    biological_role: "dosage",
    exposure_limit_mg_m3: "dosage",
    toxicity_class: "dosage",
  };

  const VALID_TABS = ["inspector", "plots", "table", "explore"];
  const IS_NATIVE_SHELL = Boolean(window.webkit?.messageHandlers?.perilens || window.pywebview?.api);
  let INIT = { ...BOOT.settings };
  if (!IS_NATIVE_SHELL) {
    try {
      const saved = JSON.parse(localStorage.getItem("perilens_settings") || "null");
      if (saved && typeof saved === "object") INIT = { ...INIT, ...saved };
    } catch (_) {}
  }

  const defaultPlotAxes = () => ({ xMin: "", xMax: "", yMin: "", yMax: "", xTicks: 4, yTicks: 4 });
  const interpScale = (vmin, vmax, f, isLog) =>
    isLog && vmin > 0 && vmax > 0
      ? Math.pow(10, Math.log10(vmin) + f * (Math.log10(vmax) - Math.log10(vmin)))
      : vmin + f * (vmax - vmin);
  const DEFAULT_CMAP_KEYS = Object.keys(COLORMAPS);
  const DEFAULT_THEME_KEYS = ["Light", "Dark"];

  const initEnabledCmaps = Array.isArray(INIT.enabledColormaps) && INIT.enabledColormaps.length
    ? INIT.enabledColormaps
    : [...DEFAULT_CMAP_KEYS, ...Object.keys(INIT.customColormaps || {}).filter((k) => !DEFAULT_CMAP_KEYS.includes(k))];
  const initEnabledThemes = Array.isArray(INIT.enabledThemes) && INIT.enabledThemes.length
    ? INIT.enabledThemes
    : [...DEFAULT_THEME_KEYS, ...Object.keys(INIT.customThemes || {}).filter((k) => !DEFAULT_THEME_KEYS.includes(k))];

  const DEFAULT_SHORTCUTS = {
    search: "/",
    togglePanel: "Ctrl+J",
    toggleLog: "L",
    cycleViz: "V",
    openShortcuts: "?",
  };
  const SHORTCUT_DEFS = [
    { id: "search", label: "Focus Search Omnibox", note: "Also Ctrl+K / Ctrl+F" },
    { id: "togglePanel", label: "Toggle Inspector & Plots Panel", note: "VS Code style" },
    { id: "cycleViz", label: "Cycle Display Mode", note: "Heatmap → Balls → Both" },
    { id: "toggleLog", label: "Toggle Log10 Scale", note: "Numeric properties" },
    { id: "openShortcuts", label: "Show Keyboard Shortcuts", note: "Opens this dialog" },
  ];
  const STATIC_GESTURES = [
    ["Arrow Keys", "Navigate elements on the periodic table grid"],
    ["Space / Enter", "Select or deselect the focused element"],
    ["Esc", "Close open modal/popover, or clear selection"],
    ["Click / Drag", "Select single or paint-select multiple elements"],
    ["Shift + Click", "Range-select elements, or add/remove Group, Period, or Legend category"],
    ["Double-Click Tile", "Open the Element Inspector directly"],
    ["Drag on Plot", "Box-zoom plot (or Pan when ✋ Pan mode is active)"],
    ["Middle-Drag / Shift+Drag on Plot", "Pan zoomed plot"],
    ["Wheel / Double-Click on Plot", "Zoom at cursor / Reset plot axes"],
    ["Ctrl + Wheel / Ctrl + 0", "Zoom hovered panel / Reset panel zoom"],
  ];

  const initShortcuts = {
    ...DEFAULT_SHORTCUTS,
    ...(INIT.shortcuts && typeof INIT.shortcuts === "object" ? INIT.shortcuts : {}),
  };

  const state = {
    property: PROP_BY_KEY[INIT.property] ? INIT.property : "electronegativity",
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
    tempUnit: ["K", "C", "F"].includes(INIT.tempUnit) ? INIT.tempUnit : "K",
    pressUnit: ["GPa", "MPa", "kbar", "Mpsi"].includes(INIT.pressUnit) ? INIT.pressUnit : "GPa",
    energyUnit: ["auto", "eV", "kJ/mol", "kcal/mol"].includes(INIT.energyUnit) ? INIT.energyUnit : "auto",
    distUnit: ["auto", "pm", "A", "nm"].includes(INIT.distUnit) ? INIT.distUnit : "auto",
    activeTab: VALID_TABS.includes(INIT.activeTab) ? INIT.activeTab : "inspector",
    panelOpen: INIT.panelOpen !== undefined ? Boolean(INIT.panelOpen) : false,
    splitOpen: INIT.splitOpen !== undefined ? Boolean(INIT.splitOpen) : false,
    splitTab: VALID_TABS.includes(INIT.splitTab) ? INIT.splitTab : "plots",
    splitRatio: Number(INIT.splitRatio) >= 0.2 && Number(INIT.splitRatio) <= 0.8 ? Number(INIT.splitRatio) : 0.5,
    dockPosition: ["bottom", "right", "left"].includes(INIT.dockPosition) ? INIT.dockPosition : "bottom",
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
    xrdAnode: "Cu",
    xrdFwhm: 0.35,
    xrayMode: "spectrum",
    xrayLogX: false,
    emMode: "emission",
    emRange: "vis",
    nmrFieldT: 11.7433,
    nucMode: "binding",
    ashbyPreset: "stiffness",
    ashbyWfScope: "metals",
    galvMode: "series",
    abundMode: "abs",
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
    plotAxes: defaultPlotAxes(),
    plotPanMode: false,
    enabledColormaps: initEnabledCmaps,
    enabledThemes: initEnabledThemes,
    customColormaps: (INIT.customColormaps && typeof INIT.customColormaps === "object") ? { ...INIT.customColormaps } : {},
    customThemes: (INIT.customThemes && typeof INIT.customThemes === "object") ? { ...INIT.customThemes } : {},
    alloyView: INIT.alloyView === "phase" ? "phase" : "rules",
    alloyHostZ: BY_Z[INIT.alloyHostZ] ? INIT.alloyHostZ : null,
    alloySoluteZ: BY_Z[INIT.alloySoluteZ] ? INIT.alloySoluteZ : null,
    shortcuts: initShortcuts,
    tableSortCol: "z",
    tableSortAsc: true,
    autoCheckUpdates: INIT.autoCheckUpdates !== false,
    lastUpdateCheck: Number(INIT.lastUpdateCheck) || 0,
    skippedVersion: String(INIT.skippedVersion || ""),
    fontFamily: ["system", "sans", "serif", "mono"].includes(INIT.fontFamily) ? INIT.fontFamily : "system",
    fontScale: ["compact", "normal", "large", "xlarge"].includes(INIT.fontScale) ? INIT.fontScale : "normal",
    numPrecision: ["auto", "2", "3", "4"].includes(String(INIT.numPrecision)) ? String(INIT.numPrecision) : "auto",
    highContrast: Boolean(INIT.highContrast),
    reducedMotion: Boolean(INIT.reducedMotion),
    hoveredZ: null,
  };

  // ---- Persistence & Native Bridge ----
  const PERSIST_KEYS = [
    "property", "propParams", "colormap", "reverseCmap", "useColor", "useSize", "sizeShape",
    "baseColorMode", "baseColorCustom", "logScale", "scopeMode", "selectedZs", "inspectedZ",
    "sortMode", "themeMode", "tempUnit", "pressUnit", "energyUnit", "distUnit", "activeTab", "panelOpen", "splitOpen", "splitTab", "splitRatio", "dockPosition", "panelSize",
    "tableCols", "plotMode", "scatterY", "scatterLogX", "scatterLogY", "scatterColor",
    "scatterLabels", "scatterFitMode", "scatterScope", "scatterGrid", "scatterIdentity",
    "scatterCrosshair", "scatterRadius", "scatterOpacity", "trendLogY", "trendLines",
    "trendPeriods", "histBins", "histLogX", "boxGroupBy", "boxLogY", "boxShowPoints",
    "enabledColormaps", "enabledThemes", "customColormaps", "customThemes", "shortcuts",
    "alloyView", "alloyHostZ", "alloySoluteZ",
    "autoCheckUpdates", "lastUpdateCheck", "skippedVersion",
    "fontFamily", "fontScale", "numPrecision", "highContrast", "reducedMotion",
  ];

  function postNative(action, webkitMsg, pyFn, webFallback) {
    if (window.webkit?.messageHandlers?.perilens) {
      window.webkit.messageHandlers.perilens.postMessage(JSON.stringify({ action, ...webkitMsg }));
      return true;
    }
    if (window.pywebview?.api?.[action]) {
      pyFn?.(window.pywebview.api[action]);
      return true;
    }
    webFallback?.();
    return false;
  }

  let saveTimer = null;
  function persistSettings() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      const payload = Object.fromEntries(PERSIST_KEYS.map((k) => [k, state[k]]));
      if (!IS_NATIVE_SHELL) {
        try { localStorage.setItem("perilens_settings", JSON.stringify(payload)); } catch (_) {}
      }
      postNative("save_settings", { data: payload }, (fn) => fn(payload));
    }, 180);
  }

  function nativeCopy(text, okMsg) {
    postNative(
      "copy_text",
      { text },
      (fn) => fn(text),
      () => navigator.clipboard?.writeText(text).catch(() => {}),
    );
    setStatus(okMsg);
  }

  function nativeExportFile(filename, content, encoding = "utf-8") {
    const handled = postNative(
      "export_file",
      { filename, content, encoding },
      (fn) => fn(filename, content, encoding).then((ok) => { if (ok) setStatus(`Exported ${filename}`); }),
      () => {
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
        const url = URL.createObjectURL(blob);
        a.href = url;
        a.download = filename;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        setStatus(`Exported ${filename}`);
      },
    );
    if (handled && window.webkit?.messageHandlers?.perilens) setStatus(`Exporting ${filename}…`);
  }

  function resolveExportPalette(bgOpt) {
    const cs = getComputedStyle(document.documentElement);
    const v = (name, fb) => cs.getPropertyValue(name).trim() || fb;
    const mode = bgOpt?.bgMode || "theme";
    const accent = v("--accent", "#3B82F6");
    if (mode === "white") {
      return { bg: "#FFFFFF", surface: "#FFFFFF", text: "#0F172A", muted: "#475569", border: "#CBD5E1", accent, emptyBg: "#E2E8F0", emptyFg: "#64748B", dimBg: "#F1F5F9", dimFg: "#94A3B8", ballBg: "#F8FAFC" };
    }
    if (mode === "dark") {
      return { bg: "#0B1220", surface: "#131D31", text: "#F1F5F9", muted: "#94A3B8", border: "#3B4E6E", accent, emptyBg: "#1E293B", emptyFg: "#64748B", dimBg: "#11192B", dimFg: "#475569", ballBg: "#0F172A" };
    }
    if (mode === "custom") {
      const c = bgOpt.customColor || "#FFFFFF";
      const isLight = contrastText(c) === "#0F172A";
      return { bg: c, surface: c, text: isLight ? "#0F172A" : "#F1F5F9", muted: isLight ? "#475569" : "#CBD5E1", border: isLight ? "#CBD5E1" : "#475569", accent, emptyBg: isLight ? "#E2E8F0" : "#1E293B", emptyFg: isLight ? "#64748B" : "#94A3B8", dimBg: isLight ? "#F1F5F9" : "#11192B", dimFg: isLight ? "#94A3B8" : "#475569", ballBg: c };
    }
    return {
      bg: mode === "transparent" ? null : v("--bg", "#0B1220"),
      surface: mode === "transparent" ? null : v("--surface", "#131D31"),
      text: v("--text", "#F1F5F9"),
      muted: v("--text-muted", "#94A3B8"),
      border: v("--border-strong", "#3B4E6E"),
      accent,
      emptyBg: v("--tile-empty", "#1E293B"),
      emptyFg: v("--tile-empty-fg", "#64748B"),
      dimBg: v("--tile-dim", "#11192B"),
      dimFg: v("--tile-dim-fg", "#475569"),
      ballBg: v("--ball-bg", "#0F172A"),
    };
  }

  function serializeSvgForExport(container, bgOpt = { bgMode: "theme" }) {
    const svg = container.querySelector("svg.diag-svg");
    if (!svg) return null;
    const cs = getComputedStyle(document.documentElement);
    const pal = resolveExportPalette(bgOpt);
    const clone = svg.cloneNode(true);
    clone.querySelector(".diag-xhair")?.remove();
    clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    let raw = new XMLSerializer().serializeToString(clone);
    const varMap = { "--text": pal.text, "--text-muted": pal.muted, "--border": pal.border, "--border-strong": pal.border, "--surface": pal.surface || "#FFFFFF", "--bg": pal.bg || "#FFFFFF", "--accent": pal.accent };
    raw = raw.replace(/var\((--[a-zA-Z0-9-]+)\)/g, (_, name) => varMap[name] || cs.getPropertyValue(name).trim() || "#94A3B8");
    if (pal.surface) {
      raw = raw.replace(/(<svg[^>]*>)/, `$1<rect width="100%" height="100%" fill="${pal.surface}"/>`);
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

  function closeAllPopovers() {
    $("visual-popover")?.classList.add("hidden");
    document.querySelectorAll(".plot-pop").forEach((p) => p.classList.add("hidden"));
  }

  function positionFloatingPopover(anchorEl, popEl, widthPx = 265, alignRight = false) {
    popEl.style.position = "fixed";
    popEl.style.width = `${widthPx}px`;
    popEl.style.zIndex = "115";
    popEl.style.right = "auto";
    popEl.classList.remove("hidden");
    const r = anchorEl.getBoundingClientRect();
    const popH = popEl.offsetHeight || 220;
    const rawLeft = alignRight ? (r.right - widthPx) : r.left;
    const left = Math.max(8, Math.min(window.innerWidth - widthPx - 8, Math.round(rawLeft)));
    const fitsBelow = r.bottom + 6 + popH <= window.innerHeight - 8;
    const top = fitsBelow ? Math.round(r.bottom + 5) : Math.max(8, Math.round(r.top - popH - 5));
    popEl.style.left = `${left}px`;
    popEl.style.top = `${top}px`;
  }

  function createSettingsPopover({ title = "Settings", width = 250, bodyHtml, onInit }) {
    const anchor = document.createElement("div");
    anchor.className = "popover-anchor";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn small icon-only-btn";
    btn.title = title;
    btn.textContent = "⚙";
    const pop = document.createElement("div");
    pop.className = "plot-pop hidden";
    pop.innerHTML = bodyHtml;
    pop.addEventListener("click", (ev) => ev.stopPropagation());
    btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      const wasHidden = pop.classList.contains("hidden");
      closeAllPopovers();
      if (wasHidden) positionFloatingPopover(btn, pop, width, true);
    });
    anchor.appendChild(btn);
    anchor.appendChild(pop);
    if (onInit) onInit(pop);
    return anchor;
  }

  function computeDiagramSize(container, fallbackW = 580, fallbackH = 260) {
    const rawW = (container?.clientWidth || 0) - 20;
    const rawH = (container?.clientHeight || 0) - 16;
    if (rawW < 120 || rawH < 100) return [fallbackW, fallbackH];
    // Clamp aspect ratio to [0.78, 2.35] so plots fill the panel generously without becoming extremely oblong
    const minAR = 0.78;
    const maxAR = 2.35;
    let w = rawW;
    let h = rawH;
    const ar = w / h;
    if (ar > maxAR) w = h * maxAR;
    else if (ar < minAR) h = w / minAR;
    // Keep coordinate space legible in compact panes
    if (w < 360) {
      const s = 360 / w;
      w *= s;
      h *= s;
    }
    return [Math.round(w), Math.round(h)];
  }

  function mountDiagramCanvas(tb, body, { renderSvg, title, expandTitle, baseName, baseW = 700, baseH = 340, exportTip = "Export plot", zoomable = null }) {
    if (body._diagRO) {
      body._diagRO.disconnect();
      body._diagRO = null;
    }
    const wrap = document.createElement("div");
    wrap.className = "diag-canvas";
    body.appendChild(wrap);

    let lastW = 0, lastH = 0, rafId = 0;
    const zoomCfg = zoomable ? {
      hasX: zoomable.hasX !== false,
      hasY: zoomable.hasY !== false,
      getPanMode: () => state.plotPanMode,
      onLivePan: (next) => {
        state.plotAxes = { ...state.plotAxes, ...next };
        wrap.innerHTML = renderSvg(lastW || 580, lastH || 260);
      },
      onAxesChange: (next) => {
        state.plotAxes = { ...state.plotAxes, ...next };
        renderAllPanes();
      },
      onReset: () => {
        const ax = state.plotAxes;
        if (ax.xMin === "" && ax.xMax === "" && ax.yMin === "" && ax.yMax === "") return;
        state.plotAxes = defaultPlotAxes();
        renderAllPanes();
        setStatus("Plot view reset");
      },
    } : null;

    const draw = () => {
      const [w, h] = computeDiagramSize(wrap, 580, 260);
      if (Math.abs(w - lastW) < 8 && Math.abs(h - lastH) < 8 && lastW > 0) return;
      lastW = w;
      lastH = h;
      wrap.innerHTML = renderSvg(w, h);
      window.PeriLensDiagrams.attachInteractivity(wrap, toggleSelectElement, brushTileZ, zoomCfg);
    };
    draw();

    if (typeof ResizeObserver !== "undefined") {
      let pendingDraw = false;
      const scheduleDraw = () => {
        if (document.body.classList.contains("is-resizing")) {
          pendingDraw = true;
          return;
        }
        pendingDraw = false;
        if (rafId) cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(() => { rafId = 0; draw(); });
      };
      const ro = new ResizeObserver(scheduleDraw);
      ro.observe(wrap);
      const onResizeEnd = () => { if (pendingDraw) scheduleDraw(); };
      window.addEventListener("perilens:resize-end", onResizeEnd);
      const origDisconnect = ro.disconnect.bind(ro);
      ro.disconnect = () => {
        window.removeEventListener("perilens:resize-end", onResizeEnd);
        if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
        origDisconnect();
      };
      body._diagRO = ro;
    }

    if (zoomCfg) {
      const ax = state.plotAxes;
      const isZoomed = ax.xMin !== "" || ax.xMax !== "" || ax.yMin !== "" || ax.yMax !== "";
      if (isZoomed) {
        const rstBtn = document.createElement("button");
        rstBtn.type = "button";
        rstBtn.className = "btn small active-flt";
        rstBtn.title = "Reset plot zoom & pan (or double-click plot)";
        rstBtn.textContent = "↺ Reset";
        rstBtn.addEventListener("click", () => zoomCfg.onReset());
        tb.appendChild(rstBtn);
      }
      const panBtn = document.createElement("button");
      panBtn.type = "button";
      panBtn.className = `btn small icon-only-btn${state.plotPanMode ? " active-flt" : ""}`;
      panBtn.title = state.plotPanMode
        ? "Pan mode (Left-drag pans; click for Box-Zoom mode)"
        : "Box-Zoom mode (Left-drag zooms, Middle/Shift-drag pans; click for Pan mode)";
      panBtn.textContent = state.plotPanMode ? "✋" : "⬚";
      panBtn.addEventListener("click", () => {
        state.plotPanMode = !state.plotPanMode;
        renderAllPanes();
      });
      tb.appendChild(panBtn);
    }

    tb.appendChild(createExportButton(() => openImageExportModal({
      title,
      baseName,
      buildSvg: (bgOpt) => serializeSvgForExport(wrap, bgOpt),
      baseW: lastW || baseW,
      baseH: lastH || baseH,
    }), exportTip));

    if (body.id !== "diag-modal-body") {
      const expBtn = document.createElement("button");
      expBtn.type = "button";
      expBtn.className = "btn small icon-only-btn";
      expBtn.title = "Expand plot";
      expBtn.textContent = "⤢";
      const srcTab = tb.id === "pane-toolbar-0" ? state.activeTab : (tb.id === "pane-toolbar-1" ? state.splitTab : "plots");
      expBtn.addEventListener("click", () => openDiagModal(expandTitle || title, srcTab));
      tb.appendChild(expBtn);
    }
    return wrap;
  }

  function wireSmartNumberInput(el, stateKey, getBase, getStep, onChange) {
    let prevRaw = "";
    el.addEventListener("focus", () => { prevRaw = el.value; });
    el.addEventListener("keydown", (ev) => {
      if ((ev.key === "ArrowUp" || ev.key === "ArrowDown") && el.value.trim() === "") {
        ev.preventDefault();
        const step = getStep();
        const next = ev.key === "ArrowUp" ? getBase() + step : getBase() - step;
        el.value = String(Number(next.toPrecision(4)));
        prevRaw = el.value;
        state[stateKey] = el.value;
        onChange();
      }
    });
    el.addEventListener("input", () => {
      const v = el.value.trim();
      if (prevRaw === "" && v !== "") {
        const n = Number(v), s = getStep();
        if (Math.abs(n - s) < 1e-12 || Math.abs(n + s) < 1e-12) {
          el.value = String(Number((getBase() + (n > 0 ? s : -s)).toPrecision(4)));
        }
      }
      prevRaw = el.value.trim();
      state[stateKey] = prevRaw;
      onChange();
    });
  }

  function tempUnitLabel() {
    return state.tempUnit === "C" ? "°C" : (state.tempUnit === "F" ? "°F" : "K");
  }

  function tempFromK(tk) {
    if (state.tempUnit === "C") return tk - 273.15;
    if (state.tempUnit === "F") return (tk - 273.15) * 9 / 5 + 32;
    return tk;
  }

  function tempToK(disp) {
    if (state.tempUnit === "C") return disp + 273.15;
    if (state.tempUnit === "F") return (disp - 32) * 5 / 9 + 273.15;
    return disp;
  }

  function activeVariantOpt(prop) {
    if (prop?.param_kind !== "variant" || !prop.params?.length) return null;
    const v = getPropParams(prop)[prop.params[0].id];
    return prop.params[0].options.find((o) => o.value === v) || null;
  }

  function propBaseUnit(prop) {
    const vOpt = activeVariantOpt(prop);
    return (vOpt && vOpt.unit !== undefined) ? vOpt.unit : (prop?.unit || "");
  }

  function propUnit(prop) {
    const u = propBaseUnit(prop);
    if (!u) return "";
    if (u === "K") return tempUnitLabel();
    if (u === "GPa") return state.pressUnit;
    if (u === "eV" || u === "eV/atom" || u === "kJ/mol") {
      if (state.energyUnit === "auto") return u;
      if (state.energyUnit === "eV" && u === "eV/atom") return "eV/atom";
      return state.energyUnit;
    }
    if (u === "pm" || u === "Å") {
      if (state.distUnit === "auto") return u;
      return state.distUnit === "A" ? "Å" : state.distUnit;
    }
    return u;
  }

  function computeStatsSummary(nums, decimals = 2) {
    const clean = nums.filter((v) => v != null && !Number.isNaN(Number(v))).map(Number).sort((a, b) => a - b);
    if (clean.length < 2) return "";
    const min = clean[0], max = clean[clean.length - 1];
    const mid = Math.floor(clean.length / 2);
    const med = clean.length % 2 ? clean[mid] : (clean[mid - 1] + clean[mid]) / 2;
    const mean = clean.reduce((a, b) => a + b, 0) / clean.length;
    return `Min ${fmtNum(min, decimals)} · Med ${fmtNum(med, decimals)} · Mean ${fmtNum(mean, decimals)} · Max ${fmtNum(max, decimals)}`;
  }

  const TICK_CHOICES = [3, 4, 5, 6, 8, 10];
  function axisControlsHtml({ hasX = true, hasY = true } = {}) {
    const ax = state.plotAxes;
    const tickOpts = (cur) => TICK_CHOICES.map((n) => `<option value="${n}"${Number(cur) === n ? " selected" : ""}>${n + 1}</option>`).join("");
    return `
      <div class="pop-divider"></div>
      ${hasX ? `<div class="pop-row"><span class="pop-label">X Range</span>
        <div class="ctrl-group clip-group">
          <input type="number" step="any" class="input range-input ax-xmin" placeholder="Auto" value="${esc(ax.xMin)}" aria-label="X min" />
          <span class="clip-sep">–</span>
          <input type="number" step="any" class="input range-input ax-xmax" placeholder="Auto" value="${esc(ax.xMax)}" aria-label="X max" />
        </div>
      </div>` : ""}
      ${hasY ? `<div class="pop-row"><span class="pop-label">Y Range</span>
        <div class="ctrl-group clip-group">
          <input type="number" step="any" class="input range-input ax-ymin" placeholder="Auto" value="${esc(ax.yMin)}" aria-label="Y min" />
          <span class="clip-sep">–</span>
          <input type="number" step="any" class="input range-input ax-ymax" placeholder="Auto" value="${esc(ax.yMax)}" aria-label="Y max" />
        </div>
      </div>` : ""}
      <div class="pop-row"><span class="pop-label">Ticks</span>
        <div class="ctrl-group">
          ${hasX ? `<span class="clip-sep">X</span><select class="select param-select ax-xt" style="min-width:48px">${tickOpts(ax.xTicks)}</select>` : ""}
          ${hasY ? `<span class="clip-sep">Y</span><select class="select param-select ax-yt" style="min-width:48px">${tickOpts(ax.yTicks)}</select>` : ""}
          <button type="button" class="btn small reset-mini-btn ax-rst" title="Reset axis ranges & ticks">↺</button>
        </div>
      </div>`;
  }

  function wireAxisControls(pop, rerender) {
    const bindNum = (cls, key) => pop.querySelector(cls)?.addEventListener("change", (ev) => { state.plotAxes[key] = ev.target.value.trim(); rerender(); });
    bindNum(".ax-xmin", "xMin");
    bindNum(".ax-xmax", "xMax");
    bindNum(".ax-ymin", "yMin");
    bindNum(".ax-ymax", "yMax");
    pop.querySelector(".ax-xt")?.addEventListener("change", (ev) => { state.plotAxes.xTicks = Number(ev.target.value); rerender(); });
    pop.querySelector(".ax-yt")?.addEventListener("change", (ev) => { state.plotAxes.yTicks = Number(ev.target.value); rerender(); });
    pop.querySelector(".ax-rst")?.addEventListener("click", () => {
      state.plotAxes = defaultPlotAxes();
      rerender();
    });
  }

  // ---- Standardized 18x10 Publication-Grade Periodic Table SVG/PNG Exporter ----
  function buildStandardizedPeriodicTableSvg(bgOpt = { bgMode: "theme" }) {
    const mode = bgOpt?.bgMode || "theme";
    const { bg: bgPage, surface: bgCard, text: fgText, muted: fgMuted, border: borderCol, accent, emptyBg, emptyFg, dimBg, dimFg, ballBg } = resolveExportPalette(bgOpt);

    const W = 1800, H = 1020;
    const padX = 36, padY = 36, gap = 8, fGap = 24;
    const tileW = (W - 2 * padX - 17 * gap) / 18;
    const tileH = (H - 2 * padY - 9 * gap - fGap) / 10;

    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";
    const isEconf = prop.type === "econf";
    const isOxAll = isOxAllMode(prop);
    const isSignedOx = isSignedOxMode(prop);
    const isHalfLife = prop.key === "longest_half_life_s";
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
    const u = propUnit(prop);
    const title = `${prop.short}${u ? ` (${u})` : ""}${activeParamSubtitle(prop)} — ${scope}${isNum && state.logScale ? " · Log10" : ""}`;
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
        const val = interpScale(vmin, vmax, f, state.logScale);
        parts.push(`<text x="${(bx + f * bw).toFixed(1)}" y="${(by + bh + 22).toFixed(1)}" text-anchor="middle" fill="${fgMuted}" font-size="15">${esc(fmtNum(val, prop.decimals))}</text>`);
      }
    }

    // Element tiles
    for (const e of ELEMENTS) {
      const [x, y] = cellXY(e.row, e.col);
      const isSel = selSet.has(e.z);
      const raw = resolveValue(e, prop).value;
      let fill = emptyBg, fg = emptyFg, ballHtml = "";
      const vtxt = raw == null || raw === "" ? "—" : (isSG ? e.space_group_hm : (isEconf ? fmtEconf(raw, true) : (isOxAll ? String(raw) : (isSignedOx ? fmtSignedOx(raw) : (isHalfLife ? fmtHalfLife(raw) : (isNum ? fmtNum(raw, prop.decimals) : String(raw).slice(0, 7)))))));

      if (subActive && !isSel) { fill = dimBg; fg = dimFg; }
      else if (raw != null && raw !== "") {
        if (!isNum) {
          fill = catColors[isSG ? e.crystal_system : (isEconf ? e.block : String(raw))] || "#64748B";
          fg = contrastText(fill);
        } else {
          const numForColor = isOxAll ? textVariantColorVal(e, prop) : raw;
          const t = normalizeVal(numForColor, vmin, vmax, state.logScale);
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

    parts.push(`<text x="${W - 28}" y="${H - 22}" text-anchor="end" fill="${fgMuted}" font-size="13">Generated by PeriLens v${BOOT.version}</text>`);
    parts.push(`</svg>`);
    return parts.join("");
  }

  function nativeOpenUrl(url) {
    postNative("open_url", { url }, (fn) => fn(url), () => window.open(url, "_blank", "noopener"));
  }

  // ---- Color & Math Helpers ----
  const $ = (id) => document.getElementById(id);
  const esc = window.PeriLensDiagrams.esc;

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

  function computeBounds(values, logScale, symZero = false) {
    let clean = values.filter((v) => v != null && !Number.isNaN(Number(v))).map(Number);
    if (logScale) clean = clean.filter((v) => v > 0);
    if (!clean.length) return [null, null];
    let vmin = clean[0], vmax = clean[0];
    for (let i = 1; i < clean.length; i++) {
      if (clean[i] < vmin) vmin = clean[i];
      if (clean[i] > vmax) vmax = clean[i];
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
    if (state.numPrecision !== "auto" && !(decimals === 0 && Number.isInteger(f))) {
      const sig = Math.max(2, Math.min(4, Number(state.numPrecision) || 3));
      if (av >= 1e5 || (av > 0 && av < 1e-3)) return f.toExponential(sig - 1);
      return Number(f.toPrecision(sig)).toString();
    }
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

  let cachedAccent = "#2563EB";
  function getBaseColor(e) {
    if (state.baseColorMode === "block") return BLOCK_COLORS[e.block] || "#64748B";
    if (state.baseColorMode === "accent") return cachedAccent;
    if (state.baseColorMode === "custom") return state.baseColorCustom || "#3B82F6";
    return SERIES_COLOR[e.category] || "#3B82F6";
  }

  const SUP_DIGITS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
  function fmtEconf(raw, compact = false) {
    if (!raw) return "—";
    let s = String(raw).trim();
    if (compact) {
      s = s.replace(/^\[[A-Za-z]+\]\s*/, "");
      const parts = s.split(/\s+/);
      if (parts.length >= 3 && /^(4f(14|¹⁴)|5f(14|¹⁴))$/.test(parts[0])) parts.shift();
      if (parts.length >= 3 && /^(3d(10|¹⁰)|4d(10|¹⁰)|5d(10|¹⁰)|6d(10|¹⁰))$/.test(parts[0])) parts.shift();
      s = parts.join(" ");
    }
    return s.replace(/(\d+)([spdfg])([⁰¹²³⁴⁵⁶⁷⁸⁹]+|\d*)/g, (_, n, sub, cnt) => {
      if (cnt && /^[⁰¹²³⁴⁵⁶⁷⁸⁹]+$/.test(cnt)) return `${n}${sub}${cnt}`;
      const num = cnt || "1";
      const sup = num.split("").map((ch) => SUP_DIGITS[Number(ch)] ?? ch).join("");
      return `${n}${sub}${sup}`;
    });
  }

  function textVariantColorVal(elem, prop) {
    if (prop.key === "oxidation_state_metric" && getPropParams(prop).metric === "common_oxidation_states") {
      return elem.ox_most_common ?? elem.ox_max;
    }
    if (prop.key === "std_reduction_potential" && getPropParams(prop).view === "redox_couple") {
      return elem.std_reduction_potential;
    }
    if (prop.key === "stable_isotopes") {
      const v = getPropParams(prop).view;
      if (v === "stable_isotopes_list") return elem.stable_isotopes_count;
      if (v === "stable_isotopes_abundances") return elem.dominant_isotope_abundance;
    }
    if (prop.key === "allotropic_transitions" && getPropParams(prop).view === "allotrope_sequence") {
      return Array.isArray(elem.allotropes) ? elem.allotropes.length : null;
    }
    if (prop.key === "ocean_residence_time" && getPropParams(prop).view === "ocean_profile") {
      return elem.ocean_residence_time;
    }
    return undefined;
  }

  function isOxAllMode(prop) {
    if (prop.key === "oxidation_state_metric" && getPropParams(prop).metric === "common_oxidation_states") return true;
    if (prop.key === "std_reduction_potential" && getPropParams(prop).view === "redox_couple") return true;
    if (prop.key === "allotropic_transitions" && getPropParams(prop).view === "allotrope_sequence") return true;
    if (prop.key === "ocean_residence_time" && getPropParams(prop).view === "ocean_profile") return true;
    if (prop.key === "stable_isotopes") {
      const v = getPropParams(prop).view;
      return v === "stable_isotopes_list" || v === "stable_isotopes_abundances";
    }
    return false;
  }

  function isNmrIsoMode(prop) {
    return (prop.key === "nmr_active" && getPropParams(prop).view === "nmr_isotope")
      || (prop.key === "medical_use" && getPropParams(prop).view === "medical_agent");
  }

  function isSignedOxMode(prop) {
    if (prop.key !== "oxidation_state_metric") return false;
    const m = getPropParams(prop).metric;
    return m === "ox_most_common" || m === "ox_max" || m === "ox_min";
  }

  function fmtSignedOx(v) {
    if (v == null || v === "") return "—";
    const n = Number(v);
    if (Number.isNaN(n)) return String(v);
    return n > 0 ? `+${n}` : String(n);
  }

  function fmtHalfLife(sec) {
    if (sec == null || sec === "") return "—";
    const s = Number(sec);
    if (Number.isNaN(s) || s <= 0) return "—";
    if (s < 1e-3) return `${Number((s * 1e6).toPrecision(2))} µs`;
    if (s < 1) return `${Number((s * 1e3).toPrecision(2))} ms`;
    if (s < 60) return `${Number(s.toPrecision(2))} s`;
    if (s < 3600) return `${Number((s / 60).toPrecision(2))} m`;
    if (s < 86400) return `${Number((s / 3600).toPrecision(2))} h`;
    if (s < 31557600) return `${Number((s / 86400).toPrecision(3))} d`;
    const yr = s / 31557600;
    if (yr < 1e3) return `${Number(yr.toPrecision(3))} yr`;
    if (yr < 1e6) return `${Number((yr / 1e3).toPrecision(3))} kyr`;
    if (yr < 1e9) return `${Number((yr / 1e6).toPrecision(3))} Myr`;
    if (yr < 1e12) return `${Number((yr / 1e9).toPrecision(3))} Gyr`;
    return `${yr.toExponential(1)} yr`;
  }

  function getCategoryColors(prop) {
    if (prop.key === "phase_at_temp" || prop.key === "standard_phase") return { Solid: "#3B82F6", Liquid: "#F59E0B", Gas: "#EF4444" };
    if (prop.key === "pourbaix_diagram") return { Available: "#0D9488" };
    if (prop.key === "nmr_active") return { "Spin-1/2": "#2563EB", Quadrupolar: "#D97706", None: "#64748B" };
    if (prop.key === "is_monoisotopic") return { Monoisotopic: "#0D9488" };
    if (prop.key === "toxicity_class") return { Low: "#10B981", Moderate: "#F59E0B", High: "#EA580C", Severe: "#DC2626", Radiotoxic: "#9333EA" };
    if (prop.key === "biological_role") return { "Bulk Essential": "#2563EB", "Trace Essential": "#0D9488", Beneficial: "#65A30D", "Non-Essential": "#64748B", Toxic: "#DC2626" };
    if (prop.key === "alloy_compatibility") return { Miedema: "#2563EB", "Hume-Rothery": "#0D9488" };
    if (prop.key === "oxide_character") return { Basic: "#2563EB", Amphoteric: "#D97706", Acidic: "#DC2626" };
    if (prop.key === "goldschmidt_class") return { Lithophile: "#16A34A", Siderophile: "#2563EB", Chalcophile: "#D97706", Atmophile: "#0891B2" };
    if (prop.key === "medical_use") return { "Diagnostic Imaging": "#2563EB", Radiotherapy: "#DC2626", "Contrast Agent": "#7C3AED", "Therapeutic Drug": "#0D9488", "Biomaterial / Implant": "#D97706" };
    if (prop.type === "space_group" || prop.key === "crystal_system") return CRYSTAL_SYSTEM_COLORS;
    if (prop.type === "econf" || prop.key === "block") return BLOCK_COLORS;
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
    root.style.removeProperty("background");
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
    const prevAccent = cachedAccent;
    cachedAccent = getComputedStyle(root).getPropertyValue("--accent").trim() || "#2563EB";
    const qtBtn = $("quick-theme-btn");
    if (qtBtn) {
      qtBtn.textContent = isDark ? "☀" : "☾";
      qtBtn.title = isDark ? "Switch to Light theme" : "Switch to Dark theme";
    }
    postNative("set_theme", { dark: isDark });
    if (prevAccent !== cachedAccent && !state.useColor && state.baseColorMode === "accent" && TILE_REFS.length) {
      renderPeriodicTable();
      renderAllPanes();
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

  function computeDerivedValue(elem, vkey) {
    const isCond = elem.standard_phase !== "Gas" && elem.density > 0.05;
    switch (vkey) {
      case "en_mulliken": {
        if (elem.ie_1 == null) return null;
        return Number(((elem.ie_1 + (elem.electron_affinity ?? 0)) / 2).toFixed(3));
      }
      case "chemical_hardness": {
        if (elem.ie_1 == null) return null;
        return Number(((elem.ie_1 - (elem.electron_affinity ?? 0)) / 2).toFixed(3));
      }
      case "chemical_softness": {
        if (elem.ie_1 == null) return null;
        const eta = (elem.ie_1 - (elem.electron_affinity ?? 0)) / 2;
        return eta > 0 ? Number((1 / (2 * eta)).toFixed(4)) : null;
      }
      case "electrophilicity": {
        if (elem.ie_1 == null) return null;
        const ea = elem.electron_affinity ?? 0;
        const eta = (elem.ie_1 - ea) / 2;
        const chi = (elem.ie_1 + ea) / 2;
        return eta > 0 ? Number(((chi * chi) / (2 * eta)).toFixed(3)) : null;
      }
      case "thermal_diffusivity":
        return (isCond && elem.thermal_conductivity > 0 && elem.specific_heat_capacity > 0)
          ? Number((elem.thermal_conductivity / (elem.density * elem.specific_heat_capacity)).toFixed(3)) : null;
      case "thermal_effusivity":
        return (isCond && elem.thermal_conductivity > 0 && elem.specific_heat_capacity > 0)
          ? Number(Math.sqrt(elem.thermal_conductivity * elem.density * elem.specific_heat_capacity).toFixed(2)) : null;
      case "volumetric_heat_capacity":
        return (isCond && elem.specific_heat_capacity > 0)
          ? Number((elem.density * elem.specific_heat_capacity).toFixed(3)) : null;
      case "thermal_distortion_index":
        return (elem.thermal_conductivity > 0 && elem.thermal_expansion > 0)
          ? Number((elem.thermal_conductivity / elem.thermal_expansion).toFixed(2)) : null;
      case "pugh_ratio":
        return (elem.bulk_modulus > 0 && elem.shear_modulus > 0)
          ? Number((elem.bulk_modulus / elem.shear_modulus).toFixed(3)) : null;
      case "specific_stiffness":
        return (isCond && elem.youngs_modulus > 0)
          ? Number((elem.youngs_modulus / elem.density).toFixed(2)) : null;
      case "beam_stiffness_index":
        return (isCond && elem.youngs_modulus > 0)
          ? Number((Math.sqrt(elem.youngs_modulus) / elem.density).toFixed(3)) : null;
      case "plate_stiffness_index":
        return (isCond && elem.youngs_modulus > 0)
          ? Number((Math.cbrt(elem.youngs_modulus) / elem.density).toFixed(3)) : null;
      case "acoustic_impedance":
        return (isCond && elem.speed_of_sound > 0)
          ? Number(((elem.density * elem.speed_of_sound) / 1000).toFixed(2)) : null;
      case "specific_conductivity":
        return (isCond && elem.electrical_conductivity > 0)
          ? Number((elem.electrical_conductivity / elem.density).toFixed(2)) : null;
      case "lorenz_number":
        return (elem.electrical_conductivity >= 0.5 && elem.thermal_conductivity > 0)
          ? Number((elem.thermal_conductivity / (elem.electrical_conductivity * 3.0)).toFixed(3)) : null;
      case "neutron_xs_coh":
        return elem.neutron_b_coh != null
          ? Number(((4 * Math.PI * elem.neutron_b_coh * elem.neutron_b_coh) / 100).toFixed(3)) : null;
      case "nmr_larmor":
        return elem.nmr_gamma != null
          ? Number((Math.abs(elem.nmr_gamma) * 11.7433).toFixed(2)) : null;
      case "emission_vis_nm": {
        if (!Array.isArray(elem.emission_lines)) return null;
        let best = null;
        for (const code of elem.emission_lines) {
          const nm = Math.floor(code / 10) / 10;
          const rel = code % 10;
          if (nm >= 380 && nm <= 780 && (!best || rel > best.rel)) best = { nm, rel };
        }
        return best ? best.nm : null;
      }
      case "emission_persistent_nm": {
        if (!Array.isArray(elem.emission_lines)) return null;
        let best = null;
        for (const code of elem.emission_lines) {
          const nm = Math.floor(code / 10) / 10;
          const rel = code % 10;
          if (!best || rel > best.rel) best = { nm, rel };
        }
        return best ? best.nm : null;
      }
      case "neutron_proton_ratio": {
        const A = parseInt(elem.dominant_isotope, 10) || Math.round(elem.atomic_weight);
        return (A > 0 && elem.z > 0) ? Number(((A - elem.z) / elem.z).toFixed(3)) : null;
      }
      case "dietary_safety_margin":
        return (elem.dietary_ul != null && elem.dietary_rda > 0)
          ? Number((elem.dietary_ul / elem.dietary_rda).toFixed(2)) : null;
      case "allotrope_count":
        return Array.isArray(elem.allotropes) ? elem.allotropes.length : (elem.standard_phase === "Solid" ? 1 : null);
      case "allotrope_sequence": {
        if (!Array.isArray(elem.allotropes) || !elem.allotropes.length) return null;
        const u = tempUnitLabel();
        return elem.allotropes.map(([t, lbl], i) => (i === 0 ? lbl : `→${Math.round(tempFromK(t))}${u} ${lbl}`)).join(" ");
      }
      default:
        return undefined;
    }
  }

  function resolveRawValue(elem, prop) {
    if (!prop.params || !prop.params.length) {
      if (prop.key === "std_reduction_potential") return { value: elem[prop.key], meta: elem.redox_couple || "" };
      if (prop.key === "hydration_enthalpy") return { value: elem[prop.key], meta: elem.hydration_ion || "" };
      if (prop.key === "nmr_active") return { value: elem[prop.key], meta: elem.nmr_isotope || "" };
      if (prop.key === "dominant_isotope_abundance") return { value: elem[prop.key], meta: elem.dominant_isotope || "" };
      return { value: elem[prop.key], meta: "" };
    }
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      const vkey = pvals[prop.params[0].id];
      const rawVal = elem[vkey] !== undefined ? elem[vkey] : computeDerivedValue(elem, vkey);
      let meta = "";
      if (vkey === "dominant_isotope_abundance") meta = elem.dominant_isotope || "";
      else if (vkey === "std_reduction_potential") meta = elem.redox_couple || "";
      else if (vkey === "nmr_active" || prop.key === "nmr_parameters") meta = elem.nmr_isotope || "";
      else if (prop.key === "oxide_character") meta = elem.oxide_formula || "";
      else if (prop.key === "atomic_emission") meta = elem.flame_color || "";
      else if (vkey === "ocean_residence_time") meta = elem.ocean_profile || "";
      else if (vkey === "medical_role") meta = elem.medical_agent || "";
      return { value: rawVal === undefined ? null : rawVal, meta };
    }
    if (prop.param_kind === "temperature") {
      const T = Number(pvals.temp_k ?? 298);
      const tLbl = `${Math.round(tempFromK(T))} ${tempUnitLabel()}`;
      const tm = elem.melting_point, tb = elem.boiling_point;
      if (tb != null && T >= tb) return { value: "Gas", meta: tLbl };
      if (tm != null && T >= tm) return { value: "Liquid", meta: tLbl };
      if (tm != null || tb != null) {
        if (Array.isArray(elem.allotropes) && elem.allotropes.length) {
          let ph = elem.allotropes[0][1];
          for (const [t0, lbl] of elem.allotropes) { if (T >= t0) ph = lbl; }
          return { value: "Solid", meta: `${ph} · ${tLbl}` };
        }
        return { value: "Solid", meta: tLbl };
      }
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

  function convertUnitValue(val, baseUnit) {
    const n = Number(val);
    if (val == null || val === "" || Number.isNaN(n)) return val;
    if (baseUnit === "K" && state.tempUnit !== "K") {
      return Number(tempFromK(n).toFixed(2));
    }
    if (baseUnit === "GPa" && state.pressUnit !== "GPa") {
      const mult = state.pressUnit === "MPa" ? 1000 : (state.pressUnit === "kbar" ? 10 : 0.1450377377);
      return Number((n * mult).toPrecision(5));
    }
    if ((baseUnit === "eV" || baseUnit === "eV/atom" || baseUnit === "kJ/mol") && state.energyUnit !== "auto") {
      const isEv = baseUnit === "eV" || baseUnit === "eV/atom";
      let out = n;
      if (state.energyUnit === "eV" && !isEv) out = n * 0.010364269;
      else if (state.energyUnit === "kJ/mol" && isEv) out = n * 96.485332;
      else if (state.energyUnit === "kcal/mol") out = isEv ? n * 23.060548 : n / 4.184;
      return Number(out.toPrecision(5));
    }
    if ((baseUnit === "pm" || baseUnit === "Å") && state.distUnit !== "auto") {
      const pm = baseUnit === "Å" ? n * 100 : n;
      const out = state.distUnit === "pm" ? pm : (state.distUnit === "A" ? pm / 100 : pm / 1000);
      return Number(out.toPrecision(5));
    }
    return val;
  }

  function resolveValue(elem, prop) {
    const res = resolveRawValue(elem, prop);
    if (prop.type === "econf" && res.value && getPropParams(prop).view !== "electron_shells_str") {
      return { value: fmtEconf(res.value, false), meta: res.meta };
    }
    const u = propBaseUnit(prop);
    if (u && res.value != null && !Number.isNaN(Number(res.value))) {
      const conv = convertUnitValue(res.value, u);
      if (conv !== res.value) return { value: conv, meta: res.meta };
    }
    return res;
  }

  function activeParamSubtitle(prop) {
    if (!prop.params || !prop.params.length) return "";
    const pvals = getPropParams(prop);
    if (prop.param_kind === "variant") {
      const opt = prop.params[0].options.find((o) => o.value === pvals[prop.params[0].id]);
      return opt ? ` · ${opt.label}` : "";
    }
    if (prop.param_kind === "temperature") {
      const tk = Number(pvals.temp_k ?? 298);
      return ` · ${Math.round(tempFromK(tk))} ${tempUnitLabel()}`;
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

  let autoColorMeta = { vmin: 0, vmax: 100, step: 1 };

  function activeBounds(prop) {
    if (prop.type !== "numeric") return [null, null];
    const sub = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const pool = sub ? state.selectedZs.map((z) => BY_Z[z]) : ELEMENTS;
    const oxAll = isOxAllMode(prop);
    const vals = pool
      .map((e) => (oxAll ? textVariantColorVal(e, prop) : resolveValue(e, prop).value))
      .filter((v) => v != null && typeof v === "number" && Number.isFinite(v));
    const vOpt = activeVariantOpt(prop);
    const isSigned = vOpt && vOpt.signed !== undefined ? Boolean(vOpt.signed) : Boolean(prop.signed);
    let [vmin, vmax] = computeBounds(vals, state.logScale, isSigned && (state.colormap === "bwr" || state.colormap === "coolwarm"));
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

  // ---- Shared Grouped Property Selector Builder ----
  function buildGroupedPropOptionsHtml(propList, selectedKey) {
    const byGroup = new Map();
    for (const p of propList) {
      if (!byGroup.has(p.group)) byGroup.set(p.group, []);
      byGroup.get(p.group).push(p);
    }
    let html = "";
    for (const [grp, list] of byGroup.entries()) {
      // WebKitGTK passes <optgroup label> through GTK Pango markup where unescaped '&' breaks rendering
      const safeGrp = String(grp).replace(/\s*&\s*/g, " / ");
      html += `<optgroup label="${esc(safeGrp)}">`;
      for (const p of list) {
        const suffix = p.type !== "numeric" ? " · Discrete" : "";
        const title = PROP_DESCRIPTIONS[p.key] || p.label;
        html += `<option value="${esc(p.key)}" title="${esc(title)}"${p.key === selectedKey ? " selected" : ""}>${esc(p.short + suffix)}</option>`;
      }
      html += `</optgroup>`;
    }
    return html;
  }

  function populatePropertySelect() {
    const propSelect = $("prop-select");
    if (!PROP_BY_KEY[state.property] && PROPERTIES.length) state.property = PROPERTIES[0].key;
    propSelect.innerHTML = buildGroupedPropOptionsHtml(PROPERTIES, state.property);
    propSelect.value = state.property;
  }

  function updatePropInfoTooltip(prop) {
    const tip = $("prop-info-tip");
    if (!tip) return;
    const desc = PROP_DESCRIPTIONS[prop.key] || `${prop.short} (${prop.group} property).`;
    const u = propUnit(prop);
    const unit = u ? ` (${u})` : "";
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
    const raw = prop.type === "space_group" ? e.crystal_system : (prop.type === "econf" ? e.block : resolveValue(e, prop).value);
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

  function updateFiltersBtnBadge() {
    const btn = $("filters-btn");
    if (!btn) return;
    const prop = currentProp();
    const hasVal = prop.type === "numeric" ? (state.fltValMin !== "" || state.fltValMax !== "") : Boolean(state.fltValCat);
    const n = [state.fltPeriod, state.fltGroup, state.fltBlock, state.fltSeries].filter(Boolean).length + (hasVal ? 1 : 0);
    btn.textContent = n ? `Filter (${n}) ▾` : "Filter ▾";
    btn.classList.toggle("active-flt", n > 0);
  }

  function updateValueFilterUI() {
    const prop = currentProp();
    const isNum = prop.type === "numeric";
    $("flt-val-num-wrap").classList.toggle("hidden", !isNum);
    $("flt-val-cat-wrap").classList.toggle("hidden", isNum);
    if (isNum) {
      const u = propUnit(prop);
      $("flt-val-title").textContent = `${prop.short}${u ? ` (${u})` : ""}`;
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
    } else {
      const cats = Object.keys(getCategoryColors(prop));
      const sel = $("flt-val-cat");
      sel.innerHTML = `<option value="">Any Value</option>` + cats.map((c) => `<option value="${esc(c)}"${c === state.fltValCat ? " selected" : ""}>${esc(c)}</option>`).join("");
    }
    updateFiltersBtnBadge();
  }

  function matchesFilters(e, skipField = null) {
    if (skipField !== "period" && state.fltPeriod && String(e.period) !== state.fltPeriod) return false;
    if (skipField !== "group" && state.fltGroup && String(e.group_id ?? "") !== state.fltGroup) return false;
    if (skipField !== "block" && state.fltBlock && String(e.block) !== state.fltBlock) return false;
    if (skipField !== "series" && state.fltSeries && String(e.category) !== state.fltSeries) return false;
    return true;
  }

  function updateFilterOptions() {
    const valPool = ELEMENTS.filter(matchesValueFilter);
    const syncSelect = (id, skipField, getVal) => {
      const sel = $(id);
      const counts = new Map();
      for (const e of valPool) {
        if (!matchesFilters(e, skipField)) continue;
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

    syncSelect("flt-period", "period", (e) => e.period);
    syncSelect("flt-group", "group", (e) => e.group_id);
    syncSelect("flt-block", "block", (e) => e.block);
    syncSelect("flt-series", "series", (e) => e.category);
  }

  function initControls() {
    populatePropertySelect();

    syncCustomPacksToControls();
    $("size-shape-select").value = state.sizeShape;
    $("base-color-select").value = state.baseColorMode;
    $("base-color-custom").value = state.baseColorCustom;
    $("log-chk").checked = state.logScale;
    $("reverse-cmap-chk").checked = state.reverseCmap;

    // Populate Composable Filter dropdowns (Group 1..18 & Series)
    const fltGroup = $("flt-group");
    fltGroup.innerHTML = `<option value="">All Groups</option>` + Array.from({ length: 18 }, (_, i) => `<option value="${i + 1}">Group ${i + 1}</option>`).join("");
    const fltSeries = $("flt-series");
    fltSeries.innerHTML = `<option value="">All Series</option>` + SERIES_LIST.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("");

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
      } else {
        state.selectedZs = ELEMENTS.filter((e) => matchesFilters(e) && matchesValueFilter(e)).map((e) => e.z);
        if (state.selectedZs.length) {
          state.inspectedZ = state.selectedZs[0];
        }
      }
      renderAll();
      persistSettings();
    };
    ["flt-period", "flt-group", "flt-block", "flt-series"].forEach((id) => $(id).addEventListener("change", applyFilters));

    // Unified Filter popover wiring (Structural + Value)
    const fltPop = $("filters-popover");
    $("filters-btn").addEventListener("click", (ev) => {
      ev.stopPropagation();
      const wasHidden = fltPop.classList.contains("hidden");
      closeAllPopovers();
      if (wasHidden) {
        updateValueFilterUI();
        updateFilterOptions();
        positionFloatingPopover($("filters-btn"), fltPop, 275, false);
      }
    });
    fltPop.addEventListener("click", (ev) => ev.stopPropagation());
    wireSmartNumberInput($("flt-val-min"), "fltValMin", () => valFilterMeta.dataMin, () => valFilterMeta.step, applyFilters);
    wireSmartNumberInput($("flt-val-max"), "fltValMax", () => valFilterMeta.dataMax, () => valFilterMeta.step, applyFilters);
    $("flt-val-cat").addEventListener("change", () => { state.fltValCat = $("flt-val-cat").value; applyFilters(); });
    $("flt-struct-clear").addEventListener("click", () => {
      state.fltValMin = state.fltValMax = state.fltValCat = "";
      $("flt-val-min").value = "";
      $("flt-val-max").value = "";
      ["flt-period", "flt-group", "flt-block", "flt-series"].forEach((id) => { $(id).value = ""; });
      applyFilters();
    });
    $("flt-struct-done").addEventListener("click", () => fltPop.classList.add("hidden"));

    updateValueFilterUI();
    updateFilterOptions();

    // Periodic table tiles + clickable Group (1–18), Period (1–7), and f-block headers
    const ptableGrid = $("ptable-grid");

    const toggleHeaderSelection = (zs, label, additive) => {
      if (SINGLE_SELECT_PROPS.has(currentProp().key) || !zs.length) return;
      if (additive) {
        const cur = new Set(state.selectedZs);
        const allIn = zs.every((z) => cur.has(z));
        if (allIn) zs.forEach((z) => cur.delete(z));
        else zs.forEach((z) => cur.add(z));
        state.selectedZs = [...cur];
      } else {
        const same = state.selectedZs.length === zs.length && zs.every((z) => state.selectedZs.includes(z));
        state.selectedZs = same ? [] : [...zs];
      }
      if (state.selectedZs.length) state.inspectedZ = state.selectedZs[0];
      renderAll();
      persistSettings();
      setStatus(state.selectedZs.length ? `Selected ${label} (${state.selectedZs.length} elements)` : "Selection cleared");
    };

    const setHeaderHover = (zs, on) => {
      for (const z of zs) TILE_BY_Z[z]?.tile.classList.toggle("header-hover", on);
    };

    const addHeaderBtn = (r, c, txt, cls, zs, title, label) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = cls;
      el.style.gridRow = r;
      el.style.gridColumn = c;
      el.textContent = txt;
      el.title = `${title} (Shift+click to add/remove)`;
      el.addEventListener("click", (ev) => toggleHeaderSelection(zs, label, ev.shiftKey));
      el.addEventListener("mouseenter", () => setHeaderHover(zs, true));
      el.addEventListener("mouseleave", () => setHeaderHover(zs, false));
      ptableGrid.appendChild(el);
    };

    // Group headers (1..18) in grid row 1, cols 2..19
    for (let g = 1; g <= 18; g++) {
      const zs = ELEMENTS.filter((e) => e.group_id === g).map((e) => e.z);
      addHeaderBtn(1, g + 1, String(g), "pt-hdr pt-group-hdr", zs, `Select Group ${g}`, `Group ${g}`);
    }
    // Period headers (1..7) in grid col 1, rows 2..8
    for (let p = 1; p <= 7; p++) {
      const zs = ELEMENTS.filter((e) => e.period === p).map((e) => e.z);
      addHeaderBtn(p + 1, 1, String(p), "pt-hdr pt-period-hdr", zs, `Select Period ${p}`, `Period ${p}`);
    }

    const lanthZs = ELEMENTS.filter((e) => e.z >= 57 && e.z <= 71).map((e) => e.z);
    const actZs = ELEMENTS.filter((e) => e.z >= 89 && e.z <= 103).map((e) => e.z);
    addHeaderBtn(7, 4, "57–71", "tile placeholder clickable-ph", lanthZs, "Select Lanthanides (57–71)", "Lanthanides");
    addHeaderBtn(8, 4, "89–103", "tile placeholder clickable-ph", actZs, "Select Actinides (89–103)", "Actinides");
    addHeaderBtn(10, 4, "La–Lu", "fblock-label clickable-ph", lanthZs, "Select Lanthanides (57–71)", "Lanthanides");
    addHeaderBtn(11, 4, "Ac–Lr", "fblock-label clickable-ph", actZs, "Select Actinides (89–103)", "Actinides");

    let isDraggingTiles = false;
    let dragAction = "add";
    const dragTouched = new Set();
    let dragRaf = 0;

    document.addEventListener("mouseup", () => {
      if (!isDraggingTiles) return;
      isDraggingTiles = false;
      dragTouched.clear();
      if (dragRaf) { cancelAnimationFrame(dragRaf); dragRaf = 0; }
      if (state.scopeMode === "subset") renderPeriodicTable();
      renderAllPanes();
      persistSettings();
    });

    const applyDragToZ = (z) => {
      if (dragTouched.has(z)) return;
      dragTouched.add(z);
      const idx = state.selectedZs.indexOf(z);
      if (dragAction === "add" && idx < 0) state.selectedZs.push(z);
      else if (dragAction === "remove" && idx >= 0) state.selectedZs.splice(idx, 1);
      state.inspectedZ = z;
      if (state.scopeMode === "bulk") {
        TILE_BY_Z[z]?.tile.classList.toggle("selected", dragAction === "add");
        $("sel-badge").textContent = `Selected: ${state.selectedZs.length}`;
        if ($("clear-btn")) $("clear-btn").disabled = state.selectedZs.length === 0;
        if (!dragRaf) dragRaf = requestAnimationFrame(() => { dragRaf = 0; renderAllPanes(); });
      } else {
        if (!dragRaf) dragRaf = requestAnimationFrame(() => { dragRaf = 0; renderPeriodicTable(); renderAllPanes(); });
      }
    };

    for (const e of ELEMENTS) {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.dataset.z = e.z;
      tile.style.gridRow = e.row + 2;
      tile.style.gridColumn = e.col + 2;
      tile.innerHTML = `<span class="tile-z">${e.z}</span><span class="tile-sym">${e.symbol}</span><span class="tile-val"></span><div class="tile-ball hidden"></div>`;
      const ref = {
        z: e.z,
        elem: e,
        tile,
        valEl: tile.querySelector(".tile-val"),
        ballEl: tile.querySelector(".tile-ball"),
      };
      TILE_REFS.push(ref);
      TILE_BY_Z[e.z] = ref;
      tile.addEventListener("mousedown", (ev) => {
        if (ev.button !== 0) return;
        ev.preventDefault();
        if (SINGLE_SELECT_PROPS.has(currentProp().key)) {
          toggleSelectElement(e.z);
          return;
        }
        if (ev.shiftKey && state.inspectedZ) {
          const lo = Math.min(state.inspectedZ, e.z);
          const hi = Math.max(state.inspectedZ, e.z);
          const sel = new Set(state.selectedZs);
          for (let rz = lo; rz <= hi; rz++) if (BY_Z[rz]) sel.add(rz);
          state.selectedZs = [...sel];
          state.inspectedZ = e.z;
          renderAll();
          persistSettings();
          return;
        }
        isDraggingTiles = true;
        dragTouched.clear();
        dragAction = state.selectedZs.includes(e.z) ? "remove" : "add";
        applyDragToZ(e.z);
      });
      tile.addEventListener("dblclick", (ev) => {
        ev.preventDefault();
        state.inspectedZ = e.z;
        state.panelOpen = true;
        state.activeTab = "inspector";
        syncLayout();
        renderPeriodicTable();
        renderAllPanes();
        persistSettings();
      });
      tile.addEventListener("mouseenter", () => {
        onHoverElement(e.z);
        if (isDraggingTiles) applyDragToZ(e.z);
      });
      tile.addEventListener("mouseleave", () => onHoverElement(null));
      ptableGrid.appendChild(tile);
    }

    const srcSub = $("sources-subtitle");
    if (srcSub) srcSub.textContent = `PeriLens v${BOOT.version} · ${ELEMENTS.length} elements · ${PROPERTIES.length} properties — primary scientific references`;
  }

  // ---- Top Bar & Dock Layout Sync ----
  let lastParamPropKey = null;
  function renderParamControls(prop) {
    const host = $("param-controls");
    if (!prop.params || !prop.params.length) {
      host.classList.add("hidden");
      host.innerHTML = "";
      lastParamPropKey = null;
      return;
    }
    const pvals = getPropParams(prop);
    host.classList.remove("hidden");
    if (lastParamPropKey !== prop.key) {
      lastParamPropKey = prop.key;
      host.classList.remove("param-pulse");
      void host.offsetWidth;
      host.classList.add("param-pulse");
    }
    host.innerHTML = "";
    if (prop.param_kind === "temperature") {
      const curK = Math.max(0, Math.min(6000, Number(pvals.temp_k ?? 298)));
      const minV = Math.round(tempFromK(0)), maxV = Math.round(tempFromK(6000));
      const curDisp = Math.round(tempFromK(curK));
      const unitLbl = tempUnitLabel();
      const presets = state.tempUnit === "C"
        ? [["-196°C", 77, "Liquid N₂ (77 K)"], ["25°C", 298, "Room temperature (298 K)"], ["727°C", 1000, "Furnace (1000 K)"], ["1727°C", 2000, "Molten steel (2000 K)"], ["3227°C", 3500, "Refractory (3500 K)"]]
        : (state.tempUnit === "F"
          ? [["-321°F", 77, "Liquid N₂ (77 K)"], ["77°F", 298, "Room temperature (298 K)"], ["1340°F", 1000, "Furnace (1000 K)"], ["3140°F", 2000, "Molten steel (2000 K)"], ["5840°F", 3500, "Refractory (3500 K)"]]
          : [["77K", 77, "Liquid N₂"], ["298K", 298, "Room temperature (STP)"], ["1000K", 1000, "Furnace (alkalis & Al molten)"], ["2000K", 2000, "Molten steel (Fe/Cu/Ti molten)"], ["3500K", 3500, "Refractory (only W/C/Re/Os/Ta solid)"]]);
      host.innerHTML = `
        <span class="param-scope-tag">Options</span>
        <span class="param-label">T</span>
        <input id="temp-slider" class="temp-slider" type="range" min="${minV}" max="${maxV}" step="10" value="${curDisp}" />
        <input id="temp-num" class="input temp-num" type="number" min="${minV}" max="${maxV}" step="10" value="${curDisp}" />
        <span class="clip-sep">${unitLbl}</span>
        <button type="button" class="btn small reset-mini-btn" data-tk="298" title="Reset to room temp (298 K)">↺</button>
        ${presets.map(([lbl, tk, tip]) => `<button type="button" class="btn small" data-tk="${tk}" title="${tip}">${lbl}</button>`).join("")}
      `;
      const setTK = (valK, live = false) => {
        const clamped = Math.max(0, Math.min(6000, Math.round(Number(valK) || 0)));
        if (!state.propParams[prop.key]) state.propParams[prop.key] = {};
        state.propParams[prop.key].temp_k = String(clamped);
        const disp = Math.round(tempFromK(clamped));
        const sl = $("temp-slider"), nm = $("temp-num");
        if (sl) sl.value = String(disp);
        if (nm) nm.value = String(disp);
        if (live) {
          if (!tempRaf) {
            tempRaf = requestAnimationFrame(() => { tempRaf = 0; renderPeriodicTable(); renderAllPanes(); });
          }
        } else {
          if (tempRaf) { cancelAnimationFrame(tempRaf); tempRaf = 0; }
          renderPeriodicTable();
          renderAllPanes();
          persistSettings();
        }
      };
      const setDisp = (v, live = false) => setTK(tempToK(Number(v)), live);
      $("temp-slider").addEventListener("input", (ev) => setDisp(ev.target.value, true));
      $("temp-slider").addEventListener("change", (ev) => setDisp(ev.target.value, false));
      $("temp-num").addEventListener("change", (ev) => setDisp(ev.target.value, false));
      host.querySelectorAll("[data-tk]").forEach((b) => b.addEventListener("click", () => setTK(b.dataset.tk, false)));
      return;
    }
    const scopeTag = document.createElement("span");
    scopeTag.className = "param-scope-tag";
    scopeTag.textContent = "Options";
    host.appendChild(scopeTag);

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
        if (prop.param_kind === "variant") {
          const opt = pdef.options.find((o) => o.value === sel.value);
          if (opt?.signed) state.logScale = false;
          else if (opt && opt.default_log !== undefined) state.logScale = Boolean(opt.default_log);
          if ($("log-chk")) $("log-chk").checked = state.logScale;
          state.colorMin = state.colorMax = "";
        }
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
    const isSide = state.dockPosition === "right" || state.dockPosition === "left";
    ws.classList.toggle("dock-bottom", state.dockPosition === "bottom");
    ws.classList.toggle("dock-right", state.dockPosition === "right");
    ws.classList.toggle("dock-left", state.dockPosition === "left");
    ws.classList.toggle("dock-side", isSide);

    $("panel-area").classList.toggle("hidden", !state.panelOpen);
    $("dock-splitter").classList.toggle("hidden", !state.panelOpen);
    $("panel-area").style.flexBasis = `${state.panelSize}px`;
    $("pane-1").classList.toggle("hidden", !state.splitOpen);
    $("pane-splitter").classList.toggle("hidden", !state.splitOpen);
    $("pane-0").style.flex = state.splitOpen ? `${state.splitRatio} 1 0` : "1 1 0";
    $("pane-1").style.flex = `${1 - state.splitRatio} 1 0`;
    $("split-toggle-btn").textContent = state.splitOpen ? "⊟" : "⊞";

    const dockBtn = $("dock-toggle-btn");
    if (dockBtn) {
      dockBtn.textContent = state.dockPosition === "left" ? "◨" : (state.dockPosition === "right" ? "◧" : "⬓");
      dockBtn.title = "Choose panel dock position (Left / Bottom / Right)";
    }
    document.querySelectorAll("#dock-popover .dock-opt-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.dock === state.dockPosition);
    });

    const ptBtn = $("panel-toggle-btn");
    if (ptBtn) {
      ptBtn.classList.toggle("active-flt", state.panelOpen);
      ptBtn.title = state.panelOpen ? "Minimize panel (Ctrl+J)" : "Show Inspector & Plots panel (Ctrl+J)";
    }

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
    $("base-color-custom").classList.toggle("hidden", state.baseColorMode !== "custom");

    if (isNum) {
      activeBounds(prop);
      const cMin = $("color-min"), cMax = $("color-max");
      cMin.step = String(autoColorMeta.step);
      cMax.step = String(autoColorMeta.step);
      cMin.placeholder = fmtNum(autoColorMeta.vmin, prop.decimals);
      cMax.placeholder = fmtNum(autoColorMeta.vmax, prop.decimals);
    }

    const isSingle = SINGLE_SELECT_PROPS.has(prop.key);
    $("scope-wrap")?.classList.toggle("disabled", isSingle);
    document.querySelector(".filter-group")?.classList.toggle("disabled", isSingle);
    const selAllBtn = $("select-all-btn");
    if (selAllBtn) selAllBtn.disabled = isSingle;
    const invBtn = $("invert-btn");
    if (invBtn) invBtn.disabled = isSingle;
    const clrBtn = $("clear-btn");
    if (clrBtn) clrBtn.disabled = state.selectedZs.length === 0;
    if (isSingle && state.selectedZs.length > 1) {
      state.selectedZs = [state.selectedZs[state.selectedZs.length - 1]];
      state.scopeMode = "bulk";
    }

    const qvBtn = $("quick-viz-btn");
    if (qvBtn) {
      qvBtn.disabled = !isNum;
      const mode = (useColor && useSize) ? "both" : (useSize ? "balls" : "heatmap");
      qvBtn.classList.toggle("active-flt", mode !== "heatmap");
      if (mode === "both") {
        qvBtn.textContent = "◉ Both";
        qvBtn.title = "Display: Color + Size (click for Heatmap)";
      } else if (mode === "balls") {
        qvBtn.textContent = "● Balls";
        qvBtn.title = "Display: Proportional Size (click for Color + Size)";
      } else {
        qvBtn.textContent = "■ Heatmap";
        qvBtn.title = "Display: Heatmap (click for Proportional Size)";
      }
    }
    $("size-shape-select").value = state.sizeShape;
    $("base-color-select").value = state.baseColorMode;
    document.querySelectorAll("#scope-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.scope === state.scopeMode));
    document.querySelectorAll("#temp-unit-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.tunit === state.tempUnit));
    document.querySelectorAll("#press-unit-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.punit === state.pressUnit));
    document.querySelectorAll("#energy-unit-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.eunit === state.energyUnit));
    document.querySelectorAll("#dist-unit-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.dunit === state.distUnit));
    $("reverse-cmap-chk").checked = state.reverseCmap;
    syncLayout();
  }

  // ---- Periodic Table Render ----
  const TILE_REFS = [];
  const TILE_BY_Z = {};
  let tempRaf = 0;
  let kbdFocusActive = false;
  let brushedZ = null;
  const rankByZ = new Map();
  let rankTotal = 0;

  function brushTileZ(z) {
    if (brushedZ === z) return;
    if (brushedZ != null) TILE_BY_Z[brushedZ]?.tile.classList.remove("header-hover");
    brushedZ = z;
    if (z != null) TILE_BY_Z[z]?.tile.classList.add("header-hover");
  }

  function renderPeriodicTable() {
    const prop = currentProp();
    const isNum = prop.type === "numeric";
    const isSG = prop.type === "space_group";
    const isEconf = prop.type === "econf";
    const isOxAll = isOxAllMode(prop);
    const isSignedOx = isSignedOxMode(prop);
    const isHalfLife = prop.key === "longest_half_life_s";
    const subActive = state.scopeMode === "subset" && state.selectedZs.length > 0;
    const selSet = new Set(state.selectedZs);
    const [vmin, vmax] = activeBounds(prop);
    const catColors = isNum ? {} : getCategoryColors(prop);
    const useBalls = isNum && state.useSize;
    const useColor = isNum && state.useColor;
    const shape = state.sizeShape;
    const showInspectedRing = kbdFocusActive || (state.panelOpen && (state.activeTab === "inspector" || (state.splitOpen && state.splitTab === "inspector")));
    let availCount = 0;
    const numericPairs = [];

    $("sel-badge").textContent = `Selected: ${state.selectedZs.length}`;
    if ($("clear-btn")) $("clear-btn").disabled = state.selectedZs.length === 0;

    for (let i = 0; i < TILE_REFS.length; i++) {
      const { z, elem: e, tile, valEl, ballEl } = TILE_REFS[i];
      const isSel = selSet.has(z);
      tile.classList.toggle("selected", isSel);
      tile.classList.toggle("inspected", showInspectedRing && z === state.inspectedZ);
      tile.classList.toggle("ball-tile", useBalls);

      const raw = resolveValue(e, prop).value;
      const hasVal = raw != null && raw !== "";
      if (hasVal) {
        availCount++;
        if (isNum && typeof raw === "number" && Number.isFinite(raw)) numericPairs.push([z, raw]);
      }

      if (subActive && !isSel) {
        ballEl.className = "tile-ball hidden";
        tile.style.background = "var(--tile-dim)";
        tile.style.color = "var(--tile-dim-fg)";
        tile.dataset.norm = "";
        valEl.textContent = isSG ? (e.space_group_hm || "—") : (isEconf ? fmtEconf(raw, true) : (isOxAll ? (raw || "—") : (isSignedOx ? fmtSignedOx(raw) : (isNum ? fmtNum(raw, prop.decimals) : (raw || "—")))));
        continue;
      }
      if (!hasVal) {
        ballEl.className = "tile-ball hidden";
        tile.style.background = "var(--tile-empty)";
        tile.style.color = "var(--tile-empty-fg)";
        tile.dataset.norm = "";
        valEl.textContent = "—";
        continue;
      }
      if (!isNum) {
        ballEl.className = "tile-ball hidden";
        const nmrIso = isNmrIsoMode(prop);
        const bg = catColors[isSG ? e.crystal_system : (isEconf ? e.block : (nmrIso ? (prop.key === "medical_use" ? e.medical_role : e.nmr_active) : String(raw)))] || "#64748B";
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
        tile.dataset.norm = "";
        valEl.textContent = isSG
          ? e.space_group_hm
          : (isEconf
            ? (getPropParams(prop).view === "electron_shells_str" ? String(raw).replace(/,\s*/g, ",") : fmtEconf(raw, true))
            : (nmrIso ? String(raw).split(" ")[0] : String(raw).slice(0, 7)));
        continue;
      }

      const numForColor = isOxAll ? textVariantColorVal(e, prop) : raw;
      const t = normalizeVal(numForColor, vmin, vmax, state.logScale);
      valEl.textContent = isOxAll ? String(raw) : (isSignedOx ? fmtSignedOx(raw) : (isHalfLife ? fmtHalfLife(raw) : fmtNum(raw, prop.decimals)));
      if (t == null) {
        ballEl.className = "tile-ball hidden";
        tile.style.background = "var(--tile-empty)";
        tile.style.color = "var(--tile-empty-fg)";
        tile.dataset.norm = "";
        continue;
      }
      tile.dataset.norm = String(t);

      if (!useBalls) {
        ballEl.className = "tile-ball hidden";
        const bg = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
        tile.style.background = bg;
        tile.style.color = contrastText(bg);
      } else {
        tile.style.background = "var(--ball-bg)";
        tile.style.color = "var(--text)";
        const ballColor = useColor ? interpolateCmap(state.colormap, t) : getBaseColor(e);
        if (shape === "bar") {
          ballEl.className = "tile-ball shape-bar";
          ballEl.style.height = `${Math.round(14 + 86 * t)}%`;
          ballEl.style.aspectRatio = "";
          ballEl.style.background = ballColor;
          ballEl.style.opacity = "0.70";
        } else {
          const pct = Math.round(26 + 52 * Math.sqrt(t));
          const extraCls = shape === "sphere" ? "" : (shape === "circle" ? " flat-ball" : ` shape-${shape}`);
          ballEl.className = `tile-ball${extraCls}`;
          ballEl.style.height = `${pct}%`;
          ballEl.style.aspectRatio = "1 / 1";
          ballEl.style.background = shape === "sphere"
            ? `radial-gradient(circle at 32% 30%, rgba(255,255,255,0.58) 0%, ${ballColor} 45%, ${ballColor} 100%)`
            : ballColor;
          ballEl.style.opacity = shape === "sphere" ? "0.86" : "0.74";
        }
      }
    }

    // Precompute O(1) rank lookup for tile hover tooltips
    rankByZ.clear();
    rankTotal = numericPairs.length;
    if (rankTotal > 1) {
      numericPairs.sort((a, b) => b[1] - a[1]);
      let rank = 1;
      for (let i = 0; i < numericPairs.length; i++) {
        if (i > 0 && numericPairs[i][1] < numericPairs[i - 1][1]) rank = i + 1;
        rankByZ.set(numericPairs[i][0], rank);
      }
    }

    // Legend
    const scope = subActive ? `Selected (${state.selectedZs.length})` : `All Elements (${availCount} with data)`;
    const u = propUnit(prop);
    const bu = propBaseUnit(prop);
    const isConvertibleUnit = ["K", "GPa", "eV", "eV/atom", "kJ/mol", "pm", "Å"].includes(bu);
    const unitTagHtml = u
      ? (isConvertibleUnit
          ? ` <button type="button" class="legend-unit-pill" id="legend-unit-btn" title="Click to switch unit">${esc(u)}</button>`
          : ` (${esc(u)})`)
      : "";
    const paramSub = activeParamSubtitle(prop);
    const hasCustomRange = useColor && (state.colorMin !== "" || state.colorMax !== "");
    const scaleTag = (isNum && (useColor || useBalls) && state.logScale ? " · Log10" : "")
      + (hasCustomRange ? " · Custom Range" : "");

    const EXPLORE_LABELS = {
      pourbaix: "Pourbaix Diagram",
      pt: "P–T Phase",
      vapor: "Vapor Pressure",
      debye: "Debye Cv(T)",
      ie: "IE Shell-Jump",
      alloy: "Alloy / Phase",
      xrd: "Powder XRD",
      xray: "X-ray Spectrum",
      emission: "Emission Spectrum",
      nmr: "NMR Reference",
      nuclear: "Nuclear / Isotopes",
      ashby: "Ashby Map",
      galvanic: "Galvanic Matrix",
      abundance_profile: "Reservoir Profile",
      dosage: "Dosage Window",
    };
    const exploreKind = PROP_TO_EXPLORE[prop.key];
    const explorePill = exploreKind
      ? `<button type="button" class="explore-pill" id="legend-explore-btn" title="Open interactive ${esc(EXPLORE_LABELS[exploreKind] || "Explore")} model">Explore: ${esc(EXPLORE_LABELS[exploreKind] || "Model")} →</button>`
      : "";

    let bodyHtml = "";
    let isColorbar = false;
    if (!isNum) {
      bodyHtml = `<div class="cat-legend">${Object.entries(catColors).map(([cat, col]) =>
        `<span class="cat-swatch" data-cat="${esc(cat)}" title="Click to select all ${esc(cat)} elements"><span class="cat-dot" style="background:${col}"></span>${esc(cat)}</span>`
      ).join("")}</div>`;
    } else if (vmin == null || vmax == null) {
      bodyHtml = `<div style="color:var(--text-muted)">No numeric data available for current selection</div>`;
    } else if (useBalls && !useColor) {
      const sampleColor = state.baseColorMode === "custom" ? state.baseColorCustom : "#3B82F6";
      const sampleBg = shape === "sphere"
        ? `radial-gradient(circle at 32% 30%, rgba(255,255,255,0.6), ${sampleColor} 50%)`
        : sampleColor;
      const sampleCls = shape === "sphere" ? "ball-sample" : (shape === "circle" ? "ball-sample flat-ball" : `ball-sample shape-${shape}`);
      bodyHtml = `<div class="ball-legend">${[0, 0.25, 0.5, 0.75, 1].map((f) => {
        const val = interpScale(vmin, vmax, f, state.logScale);
        const px = Math.round(10 + 22 * Math.sqrt(f));
        const wPx = shape === "bar" ? 16 : px;
        const hPx = shape === "bar" ? Math.round(6 + 24 * f) : px;
        return `<div class="ball-legend-item"><div class="${sampleCls}" style="width:${wPx}px;height:${hPx}px;background:${sampleBg}"></div><span>${fmtNum(val, prop.decimals)}</span></div>`;
      }).join("")}</div>`;
    } else if (!useColor && !useBalls) {
      const lbl = state.baseColorMode === "block" ? "Colored by Orbital Block" : (state.baseColorMode === "series" ? "Colored by Element Series" : "Uniform Base Color");
      bodyHtml = `<div style="color:var(--text-muted);font-size:11px">${lbl} (Colormap &amp; Size off)</div>`;
    } else {
      isColorbar = true;
      const grad = Array.from({ length: 16 }, (_, i) => `${interpolateCmap(state.colormap, i / 15)} ${(i / 15 * 100).toFixed(1)}%`).join(", ");
      const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => `<span>${fmtNum(interpScale(vmin, vmax, f, state.logScale), prop.decimals)}</span>`).join("");
      bodyHtml = `
        <div class="colorbar-wrap">
          <div class="colorbar-track" title="Hover to highlight elements · Drag ends to clip range · Double-click to reset">
            <div class="colorbar" style="background:linear-gradient(90deg, ${grad})"></div>
            <div class="colorbar-cursor hidden"></div>
            <div class="colorbar-readout hidden"></div>
            <div class="cbar-handle cbar-min" data-handle="min" title="Drag to set minimum color bound"></div>
            <div class="cbar-handle cbar-max" data-handle="max" title="Drag to set maximum color bound"></div>
          </div>
          <div class="colorbar-ticks">${ticks}</div>
        </div>`;
    }

    const leg = $("ptable-legend");
    leg.innerHTML = `<div class="legend-header"><span class="legend-title">${esc(prop.short)}${unitTagHtml}${esc(paramSub)} — ${esc(scope)}${scaleTag}</span>${explorePill}</div>${bodyHtml}`;
    const unitBtn = $("legend-unit-btn");
    if (unitBtn) {
      unitBtn.addEventListener("click", () => {
        const bu = prop.unit;
        if (bu === "K") {
          const order = ["K", "C", "F"];
          state.tempUnit = order[(order.indexOf(state.tempUnit) + 1) % order.length];
          onUnitChange(["K"]);
        } else if (bu === "GPa") {
          const order = ["GPa", "MPa", "kbar", "Mpsi"];
          state.pressUnit = order[(order.indexOf(state.pressUnit) + 1) % order.length];
          onUnitChange(["GPa"]);
        } else if (bu === "eV" || bu === "eV/atom" || bu === "kJ/mol") {
          const cur = state.energyUnit === "auto" ? (bu === "kJ/mol" ? "kJ/mol" : "eV") : state.energyUnit;
          const order = ["eV", "kJ/mol", "kcal/mol"];
          state.energyUnit = order[(order.indexOf(cur) + 1) % order.length];
          onUnitChange(["eV", "eV/atom", "kJ/mol"]);
        } else if (bu === "pm" || bu === "Å") {
          const cur = state.distUnit === "auto" ? (bu === "Å" ? "A" : "pm") : state.distUnit;
          const order = ["pm", "A", "nm"];
          state.distUnit = order[(order.indexOf(cur) + 1) % order.length];
          onUnitChange(["pm", "Å"]);
        }
      });
    }
    const expBtn = $("legend-explore-btn");
    if (expBtn) {
      expBtn.addEventListener("click", () => {
        state.panelOpen = true;
        if (state.splitOpen && state.activeTab !== "explore") state.splitTab = "explore";
        else state.activeTab = "explore";
        syncLayout();
        renderAllPanes();
        persistSettings();
      });
    }
    if (isColorbar) {
      const track = leg.querySelector(".colorbar-track");
      const cursor = leg.querySelector(".colorbar-cursor");
      const readout = leg.querySelector(".colorbar-readout");
      const grid = $("ptable-grid");
      const clearCbarHighlight = () => {
        cursor.classList.add("hidden");
        readout.classList.add("hidden");
        grid.classList.remove("cbar-hovering");
        for (let i = 0; i < TILE_REFS.length; i++) TILE_REFS[i].tile.classList.remove("cbar-match");
      };
      let draggingHandle = null;
      let cachedTrackRect = null;
      let cbarRaf = 0;
      let cbarClientX = 0;
      track.addEventListener("mouseenter", () => { cachedTrackRect = track.getBoundingClientRect(); });
      const applyCbarHover = () => {
        cbarRaf = 0;
        if (draggingHandle) return;
        const r = cachedTrackRect || track.getBoundingClientRect();
        const f = Math.max(0, Math.min(1, (cbarClientX - r.left) / (r.width || 1)));
        const val = interpScale(vmin, vmax, f, state.logScale);
        cursor.style.left = `${(f * 100).toFixed(2)}%`;
        cursor.classList.remove("hidden");
        readout.style.left = `${(f * 100).toFixed(2)}%`;
        readout.textContent = `${fmtNum(val, prop.decimals)}${u ? " " + u : ""}`;
        readout.classList.remove("hidden");
        grid.classList.add("cbar-hovering");
        for (let i = 0; i < TILE_REFS.length; i++) {
          const ns = TILE_REFS[i].tile.dataset.norm;
          const match = ns !== "" && Math.abs(Number(ns) - f) <= 0.065;
          TILE_REFS[i].tile.classList.toggle("cbar-match", match);
        }
      };
      track.addEventListener("mousemove", (ev) => {
        if (draggingHandle) return;
        cbarClientX = ev.clientX;
        if (!cbarRaf) cbarRaf = requestAnimationFrame(applyCbarHover);
      });
      track.addEventListener("mouseleave", () => {
        cachedTrackRect = null;
        if (cbarRaf) { cancelAnimationFrame(cbarRaf); cbarRaf = 0; }
        if (!draggingHandle) clearCbarHighlight();
      });
      track.addEventListener("dblclick", () => {
        if (state.colorMin === "" && state.colorMax === "") return;
        state.colorMin = state.colorMax = "";
        if ($("color-min")) $("color-min").value = "";
        if ($("color-max")) $("color-max").value = "";
        renderAll();
        setStatus("Color range reset to automatic.");
      });
      track.querySelectorAll(".cbar-handle").forEach((h) => {
        h.addEventListener("mousedown", (ev) => {
          ev.preventDefault();
          ev.stopPropagation();
          draggingHandle = h.dataset.handle;
          clearCbarHighlight();
          const startMin = vmin;
          const startMax = vmax;
          const onMove = (me) => {
            const r = track.getBoundingClientRect();
            const f = Math.max(0, Math.min(1, (me.clientX - r.left) / (r.width || 1)));
            const v = interpScale(startMin, startMax, f, state.logScale);
            const rounded = Number(v.toPrecision(4));
            if (draggingHandle === "min" && v < startMax) {
              h.style.left = `${(f * 100).toFixed(1)}%`;
              readout.style.left = `${(f * 100).toFixed(1)}%`;
              readout.textContent = `Min: ${fmtNum(rounded, prop.decimals)}`;
              readout.classList.remove("hidden");
              state.colorMin = String(rounded);
              if ($("color-min")) $("color-min").value = state.colorMin;
            } else if (draggingHandle === "max" && v > startMin) {
              h.style.left = `${(f * 100).toFixed(1)}%`;
              readout.style.left = `${(f * 100).toFixed(1)}%`;
              readout.textContent = `Max: ${fmtNum(rounded, prop.decimals)}`;
              readout.classList.remove("hidden");
              state.colorMax = String(rounded);
              if ($("color-max")) $("color-max").value = state.colorMax;
            }
          };
          const onUp = () => {
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", onUp);
            draggingHandle = null;
            renderAll();
          };
          document.addEventListener("mousemove", onMove);
          document.addEventListener("mouseup", onUp);
        });
      });
    }
    leg.querySelectorAll(".cat-swatch").forEach((sw) => {
      sw.addEventListener("click", (ev) => {
        const cat = sw.dataset.cat;
        const matchZs = ELEMENTS.filter((e) => {
          if (prop.type === "space_group") return String(e.crystal_system) === cat;
          if (prop.type === "econf") return String(e.block) === cat;
          return String(resolveValue(e, prop).value) === cat;
        }).map((e) => e.z);
        if (ev.shiftKey && !SINGLE_SELECT_PROPS.has(prop.key)) {
          const cur = new Set(state.selectedZs);
          const allIn = matchZs.every((z) => cur.has(z));
          if (allIn) matchZs.forEach((z) => cur.delete(z));
          else matchZs.forEach((z) => cur.add(z));
          state.selectedZs = [...cur];
        } else {
          state.selectedZs = matchZs;
        }
        if (state.selectedZs.length) state.inspectedZ = state.selectedZs[0];
        renderAll();
        persistSettings();
      });
    });
  }

  // ---- Generic Multi-Pane Visualizer Renderer ----
  function renderPane(paneIdx, tab) {
    const tb = $(`pane-toolbar-${paneIdx}`);
    const body = $(`pane-body-${paneIdx}`);
    if (body._diagRO) {
      body._diagRO.disconnect();
      body._diagRO = null;
    }
    tb.innerHTML = "";
    body.innerHTML = "";

    if (tab === "inspector") renderInspectorPane(tb, body);
    else if (tab === "plots") renderPlotsPane(tb, body);
    else if (tab === "table") renderTablePane(tb, body);
    else if (tab === "explore") renderExplorePane(tb, body);
  }

  // 1. Inspector Pane (Pinned to clicked/focused element, clickable rows + inline range sparkbars)
  const propRangeCache = new Map();
  function getPropGlobalBounds(p) {
    if (p.type !== "numeric") return null;
    const cacheKey = `${p.key}|${JSON.stringify(getPropParams(p))}|${state.tempUnit}|${state.pressUnit}|${state.energyUnit}|${state.distUnit}`;
    if (propRangeCache.has(cacheKey)) return propRangeCache.get(cacheKey);
    const nums = ELEMENTS.map((el) => resolveValue(el, p).value).filter((v) => typeof v === "number" && Number.isFinite(v));
    const bounds = nums.length >= 2 ? [Math.min(...nums), Math.max(...nums)] : null;
    propRangeCache.set(cacheKey, bounds);
    return bounds;
  }

  function renderInspectorPane(tb, body) {
    const z = state.inspectedZ;
    const e = BY_Z[z] || BY_Z[26];
    tb.innerHTML = `
      <span class="card-title">${esc(e.name)} (${e.symbol}, Z = ${e.z})</span>
      <span class="insp-hint">Click any property to visualize</span>
      <div class="spacer"></div>
      <input type="text" class="input small insp-filter-input" placeholder="Filter properties..." value="${esc(state.inspFilter)}" />
    `;
    const buildRowsHtml = () => {
      const filt = state.inspFilter.trim().toLowerCase();
      const rows = [];
      for (const p of PROPERTIES) {
        const searchKey = `${p.group} ${p.short} ${p.key}`.toLowerCase();
        const hidden = filt && !searchKey.includes(filt);
        const res = resolveValue(e, p);
        let vstr = fmtNum(res.value, p.decimals);
        const pu = propUnit(p);
        if (pu && res.value != null && res.value !== "") vstr += ` ${pu}`;
        if (res.meta && res.value != null) vstr += ` [${res.meta}]`;
        const desc = PROP_DESCRIPTIONS[p.key] || p.label;
        const isActive = p.key === state.property;
        let sparkHtml = "";
        if (p.type === "numeric" && typeof res.value === "number" && Number.isFinite(res.value)) {
          const b = getPropGlobalBounds(p);
          if (b && b[1] > b[0]) {
            const pct = Math.max(2, Math.min(100, Math.round(((res.value - b[0]) / (b[1] - b[0])) * 100)));
            sparkHtml = `<div class="insp-spark" aria-hidden="true"><div class="insp-spark-fill" style="width:${pct}%"></div></div>`;
          }
        }
        rows.push(`<tr class="insp-prop-row${isActive ? " active-prop-row" : ""}${hidden ? " hidden" : ""}" data-prop="${esc(p.key)}" data-search="${esc(searchKey)}" title="${esc(desc)} — Click to visualize on periodic table"><td>${esc(p.group)}</td><td>${esc(p.short + activeParamSubtitle(p))}</td><td class="num"><div class="insp-val-cell"><span>${esc(vstr)}</span>${sparkHtml}</div></td></tr>`);
      }
      return rows.join("");
    };
    tb.querySelector(".insp-filter-input").addEventListener("input", (ev) => {
      state.inspFilter = ev.target.value;
      const filt = state.inspFilter.trim().toLowerCase();
      body.querySelectorAll(".insp-prop-row").forEach((tr) => {
        tr.classList.toggle("hidden", Boolean(filt) && !tr.dataset.search.includes(filt));
      });
    });
    tb.appendChild(createExportButton(() => {
      const jsonStr = JSON.stringify(e, null, 2);
      const buildElemCsv = () => {
        const lines = ["Category,Property,Value,Unit"];
        for (const p of PROPERTIES) {
          const res = resolveValue(e, p);
          lines.push(`"${p.group}","${p.short}","${res.value ?? ""}","${propUnit(p)}"`);
        }
        return lines.join("\n") + "\n";
      };
      openExportModal({
        title: `Export Element: ${e.name} (${e.symbol})`,
        tabs: [
          {
            label: "JSON",
            kind: "data",
            subtitle: `perilens_${e.symbol}.json`,
            infoHtml: `Export the complete structured record for <strong>${esc(e.name)} (${e.symbol}, Z = ${e.z})</strong> including all ${PROPERTIES.length} properties and metadata.`,
            copyLabel: "Copy JSON",
            onCopy: () => nativeCopy(jsonStr, `Copied ${e.symbol} JSON to clipboard.`),
            onConfirm: () => nativeExportFile(`perilens_${e.symbol}.json`, jsonStr, "utf-8"),
          },
          {
            label: "CSV",
            kind: "data",
            subtitle: `perilens_${e.symbol}.csv`,
            infoHtml: `Export a spreadsheet-ready table of all <strong>${PROPERTIES.length} properties</strong> for <strong>${esc(e.name)} (${e.symbol})</strong> with units.`,
            copyLabel: "Copy CSV",
            onCopy: () => nativeCopy(buildElemCsv(), `Copied ${e.symbol} CSV to clipboard.`),
            onConfirm: () => nativeExportFile(`perilens_${e.symbol}.csv`, buildElemCsv(), "utf-8"),
          },
        ],
      });
    }, "Export element properties"));

    const heroBg = SERIES_COLOR[e.category] || "#7C2D12";
    const shells = Array.isArray(e.electron_shells) ? e.electron_shells : [];
    const massStr = e.atomic_weight != null ? Number(e.atomic_weight).toFixed(3).replace(/\.?0+$/, "") : "—";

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
            <tbody>${buildRowsHtml()}</tbody>
          </table>
        </div>
      </div>`;
    body.querySelector("tbody")?.addEventListener("click", (ev) => {
      const tr = ev.target.closest?.(".insp-prop-row");
      if (tr?.dataset.prop) jumpToProperty(tr.dataset.prop);
    });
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
      state.plotAxes = defaultPlotAxes();
      renderAllPanes();
      persistSettings();
    });
  }

  function renderBarChartPane(tb, body, prefixHtml = "") {
    const prop = currentProp();
    const u = propUnit(prop);
    const unitStr = u ? ` (${u})` : "";
    const logTag = prop.type === "numeric" && state.logScale ? " · Log10" : "";
    const items = state.selectedZs.map((z) => ({ z, sym: BY_Z[z].symbol, elem: BY_Z[z], val: resolveValue(BY_Z[z], prop).value }));
    const statsText = prop.type === "numeric" ? computeStatsSummary(items.map((it) => it.val), prop.decimals) : "";
    tb.innerHTML = `
      ${prefixHtml}
      <span class="card-title">${esc(prop.short)}${esc(unitStr)}${esc(activeParamSubtitle(prop))}${logTag}</span>
      ${statsText ? `<span class="stats-strip" title="${esc(statsText)}">${esc(statsText)}</span>` : ""}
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

    const oxAll = isOxAllMode(prop);
    if (prop.type === "numeric" && !oxAll && state.sortMode === "value") {
      items.sort((a, b) => (a.val == null ? 1 : b.val == null ? -1 : Number(b.val) - Number(a.val)));
    } else {
      items.sort((a, b) => a.z - b.z);
    }

    const wrap = document.createElement("div");
    wrap.className = "bar-chart";
    if (prop.type !== "numeric" || oxAll) {
      const catColors = oxAll ? {} : getCategoryColors(prop);
      const [cmin, cmax] = oxAll ? activeBounds(prop) : [null, null];
      wrap.innerHTML = items.map((it) => {
        const vstr = it.val || "Unknown";
        let bg = "#64748B";
        if (oxAll) {
          const t = normalizeVal(textVariantColorVal(it.elem, prop), cmin, cmax, false);
          bg = t != null ? interpolateCmap(state.colormap, t) : "#64748B";
        } else {
          bg = catColors[prop.type === "space_group" ? it.elem.crystal_system : (prop.type === "econf" ? it.elem.block : String(vstr))] || "#64748B";
        }
        const disp = prop.type === "econf" ? fmtEconf(vstr, false) : vstr;
        return `<div class="bar-row" data-z="${it.z}" title="Click to inspect ${it.sym}"><button type="button" class="row-del-btn" data-rm="${it.z}" title="Remove ${it.sym}">×</button><div class="bar-lbl">${it.sym} (${it.z})</div><div><span class="cat-pill-bar" style="background:${bg};color:${contrastText(bg)}">${esc(disp)}</span></div><div class="bar-num"></div></div>`;
      }).join("");
    } else {
      const valid = items.filter((it) => it.val != null);
      if (!valid.length) { body.innerHTML = `<div class="empty-hint">No numeric data for selected elements.</div>`; return; }
      const [cmin, cmax] = activeBounds(prop);
      const [bmin, bmax] = computeBounds(valid.map((x) => x.val), state.logScale, false);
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
        return `<div class="bar-row" data-z="${it.z}" title="Click to inspect ${it.sym}"><button type="button" class="row-del-btn" data-rm="${it.z}" title="Remove ${it.sym}">×</button><div class="bar-lbl">${it.sym} (${it.z})</div><div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${col}"></div></div><div class="bar-num">${fmtNum(v, prop.decimals)}</div></div>`;
      }).join("");
    }
    wrap.querySelectorAll(".bar-row").forEach((row) => {
      const rz = Number(row.dataset.z);
      row.addEventListener("mouseenter", () => brushTileZ(rz));
      row.addEventListener("mouseleave", () => brushTileZ(null));
      row.addEventListener("click", () => {
        state.inspectedZ = rz;
        renderAllPanes();
      });
    });
    wrap.querySelectorAll(".row-del-btn").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        removeSelectedElement(Number(btn.dataset.rm));
      });
    });
    body.appendChild(wrap);
  }

  // 3. Comparison Table Pane (Active property by default; add extra columns as needed)
  function renderTablePane(tb, body) {
    const prop = currentProp();
    const colKeys = [prop.key, ...state.tableCols.filter((k) => PROP_BY_KEY[k] && k !== prop.key)];
    const statsText = prop.type === "numeric"
      ? computeStatsSummary(state.selectedZs.map((z) => resolveValue(BY_Z[z], prop).value), prop.decimals)
      : "";

    tb.innerHTML = `
      <button type="button" class="btn small cols-open-btn">Columns (${colKeys.length}) ▾</button>
      ${statsText ? `<span class="stats-strip" title="${esc(statsText)}">${esc(statsText)}</span>` : ""}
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
            subtitle: "perilens_comparison.csv",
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
              nativeExportFile("perilens_comparison.csv", buildCsv(), "utf-8");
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
      ...colKeys.map((k) => {
        const pu = propUnit(PROP_BY_KEY[k]);
        return { key: k, label: PROP_BY_KEY[k].short + (pu ? ` (${pu})` : ""), cls: PROP_BY_KEY[k].type === "numeric" ? "num" : "" };
      }),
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
      <thead><tr><th class="ctr" style="width:28px"></th>${headers.map((h) => `<th class="${h.cls}" data-col="${h.key}">${esc(h.label)}${state.tableSortCol === h.key ? (state.tableSortAsc ? " ▲" : " ▼") : ""}</th>`).join("")}</tr></thead>
      <tbody>${rows.map((e) => `<tr class="clickable-row" data-z="${e.z}" title="Click to inspect ${e.symbol}"><td class="ctr"><button type="button" class="row-del-btn" data-rm="${e.z}" title="Remove ${e.symbol}">×</button></td>${headers.map((h) => `<td class="${h.cls}">${esc(h.key === "symbol" || h.key === "z" ? String(e[h.key]) : fmtNum(getCell(e, h.key), PROP_BY_KEY[h.key]?.decimals ?? 2))}</td>`).join("")}</tr>`).join("")}</tbody>
    </table>`;
    scroll.querySelectorAll("th[data-col]").forEach((th) => th.addEventListener("click", () => {
      const k = th.dataset.col;
      if (state.tableSortCol === k) state.tableSortAsc = !state.tableSortAsc;
      else { state.tableSortCol = k; state.tableSortAsc = true; }
      renderAllPanes();
    }));
    scroll.querySelectorAll("tbody tr[data-z]").forEach((tr) => {
      const rz = Number(tr.dataset.z);
      tr.addEventListener("mouseenter", () => brushTileZ(rz));
      tr.addEventListener("mouseleave", () => brushTileZ(null));
      tr.addEventListener("click", () => {
        state.inspectedZ = rz;
        renderAllPanes();
      });
    });
    scroll.querySelectorAll(".row-del-btn").forEach((btn) => btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      removeSelectedElement(Number(btn.dataset.rm));
    }));
    body.appendChild(scroll);
  }

  // 4. Dedicated X vs Y Scatter Pane (+ Trend, Histogram, Box Plot Panes)
  function makeScatterColorResolver(mode) {
    if (mode === "family") return (e) => SERIES_COLOR[e.category] || "#3B82F6";
    if (mode === "block") return (e) => BLOCK_COLORS[e.block] || "#64748B";
    if (mode === "period") return (e) => CAT_PALETTE[((e.period || 1) - 1) % CAT_PALETTE.length];
    if (mode === "property") {
      const p = currentProp();
      if (p.type === "numeric") {
        const [vmin, vmax] = activeBounds(p);
        return (e) => {
          const t = normalizeVal(resolveValue(e, p).value, vmin, vmax, state.logScale);
          return t != null ? interpolateCmap(state.colormap, t) : "#64748B";
        };
      }
    }
    return () => "#3B82F6";
  }

  function bindPopInputs(pop, bindings, rerender) {
    for (const [sel, key, kind] of bindings) {
      pop.querySelector(sel)?.addEventListener("change", (ev) => {
        state[key] = kind === "bool" ? ev.target.checked : (kind === "num" ? Number(ev.target.value) : ev.target.value);
        rerender();
      });
    }
  }

  function renderScatterPane(tb, body, prefixHtml = "") {
    const D = window.PeriLensDiagrams;
    const px = currentProp();
    if (px.type !== "numeric") {
      tb.innerHTML = prefixHtml;
      body.innerHTML = `<div class="empty-hint">X vs Y scatter plots require a continuous numeric property on X.</div>`;
      return;
    }
    const numProps = PROPERTIES.filter((p) => p.type === "numeric");
    if (!numProps.some((p) => p.key === state.scatterY)) {
      state.scatterY = (numProps.find((p) => p.key !== px.key) || numProps[0]).key;
    }
    const propOpts = buildGroupedPropOptionsHtml(numProps, state.scatterY);

    tb.innerHTML = `
      ${prefixHtml}
      <span class="param-label">Y</span>
      <select class="select param-select sc-y" aria-label="Y Property">${propOpts}</select>
      <div class="spacer"></div>
    `;

    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.querySelector(".sc-y").addEventListener("change", (ev) => { state.scatterY = ev.target.value; state.plotAxes = defaultPlotAxes(); rerender(); });

    tb.appendChild(createSettingsPopover({
      title: "Plot settings",
      width: 285,
      bodyHtml: `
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
        ${axisControlsHtml({ hasX: true, hasY: true })}
        <div class="pop-divider"></div>
        <div class="pop-row">
          <span class="pop-label">Defaults</span>
          <button type="button" class="btn small sc-rst-all">↺ Reset Plot Settings</button>
        </div>`,
      onInit: (pop) => {
        wireAxisControls(pop, rerender);
        bindPopInputs(pop, [
          [".sc-lx", "scatterLogX", "bool"], [".sc-ly", "scatterLogY", "bool"],
          [".sc-scope", "scatterScope", "str"], [".sc-fitm", "scatterFitMode", "str"],
          [".sc-col", "scatterColor", "str"], [".sc-lbl", "scatterLabels", "str"],
          [".sc-grid", "scatterGrid", "bool"], [".sc-xh", "scatterCrosshair", "bool"],
          [".sc-id", "scatterIdentity", "bool"], [".sc-rad", "scatterRadius", "num"],
          [".sc-op", "scatterOpacity", "num"],
        ], rerender);
        pop.querySelector(".sc-rad-rst").addEventListener("click", () => { state.scatterRadius = 3.8; rerender(); });
        pop.querySelector(".sc-op-rst").addEventListener("click", () => { state.scatterOpacity = 0.82; rerender(); });
        pop.querySelector(".sc-rst-all").addEventListener("click", () => {
          state.scatterLogX = false; state.scatterLogY = false; state.scatterScope = "selected";
          state.scatterFitMode = "linear"; state.scatterColor = "family"; state.scatterLabels = "selected";
          state.scatterGrid = true; state.scatterCrosshair = true; state.scatterIdentity = false;
          state.scatterRadius = 3.8; state.scatterOpacity = 0.82;
          state.plotAxes = defaultPlotAxes();
          rerender();
        });
      },
    }));

    const py = PROP_BY_KEY[state.scatterY] || numProps[0];
    const colorResolver = makeScatterColorResolver(state.scatterColor);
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
      getColor: (e) => colorResolver(e),
      ...state.plotAxes,
      unitX: propUnit(px),
      unitY: propUnit(py),
    };

    mountDiagramCanvas(tb, body, {
      renderSvg: (w, h) => D.renderScatter(ELEMENTS, new Set(state.selectedZs), px, py, resolveValue, { ...scOpts, ...state.plotAxes }, w, h),
      title: `Export Plot: ${px.short} vs ${py.short}`,
      expandTitle: `X vs Y: ${px.short} vs ${py.short}`,
      baseName: `perilens_${px.key}_vs_${py.key}`,
      exportTip: "Export scatter plot",
      zoomable: { hasX: true, hasY: true },
    });
  }

  function renderTrendPane(tb, body, prefixHtml = "") {
    const D = window.PeriLensDiagrams;
    const prop = currentProp();
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.innerHTML = `${prefixHtml}<div class="spacer"></div>`;
    tb.appendChild(createSettingsPopover({
      title: "Trend settings",
      width: 265,
      bodyHtml: `
        <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="tr-ly"${state.trendLogY ? " checked" : ""}/>LogY</label></div>
        <div class="pop-row"><span class="pop-label">Lines</span><label class="chk-label"><input type="checkbox" class="tr-ln"${state.trendLines ? " checked" : ""}/>Connect Periods</label></div>
        <div class="pop-row"><span class="pop-label">Guides</span><label class="chk-label"><input type="checkbox" class="tr-pb"${state.trendPeriods ? " checked" : ""}/>Period Breaks</label></div>
        ${axisControlsHtml({ hasX: true, hasY: true })}`,
      onInit: (pop) => {
        wireAxisControls(pop, rerender);
        bindPopInputs(pop, [[".tr-ly", "trendLogY", "bool"], [".tr-ln", "trendLines", "bool"], [".tr-pb", "trendPeriods", "bool"]], rerender);
      },
    }));

    const trendColor = makeScatterColorResolver("property");
    const opts = { logY: state.trendLogY, showLines: state.trendLines, showPeriods: state.trendPeriods, getColor: trendColor, ...state.plotAxes, unit: propUnit(prop) };
    mountDiagramCanvas(tb, body, {
      renderSvg: (w, h) => D.renderPeriodicTrend(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, { ...opts, ...state.plotAxes }, w, h),
      title: `Export Periodic Trend: ${prop.short}`,
      expandTitle: `Periodic Trend: ${prop.short} vs Z`,
      baseName: `perilens_trend_${prop.key}`,
      exportTip: "Export periodic trend",
      zoomable: { hasX: true, hasY: true },
    });
  }

  function renderHistPane(tb, body, prefixHtml = "") {
    const D = window.PeriLensDiagrams;
    const prop = currentProp();
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.innerHTML = `${prefixHtml}<div class="spacer"></div>`;
    tb.appendChild(createSettingsPopover({
      title: "Histogram settings",
      width: 265,
      bodyHtml: `
        <div class="pop-row"><span class="pop-label">Bins (${state.histBins})</span><div class="ctrl-group"><input type="range" class="temp-slider hi-bins" style="width:92px" min="6" max="30" step="2" value="${state.histBins}" /><button type="button" class="btn small reset-mini-btn hi-bins-rst" title="Reset bins to 16">↺</button></div></div>
        <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="hi-lx"${state.histLogX ? " checked" : ""}/>LogX</label></div>
        ${axisControlsHtml({ hasX: true, hasY: true })}`,
      onInit: (pop) => {
        wireAxisControls(pop, rerender);
        bindPopInputs(pop, [[".hi-bins", "histBins", "num"], [".hi-lx", "histLogX", "bool"]], rerender);
        pop.querySelector(".hi-bins-rst").addEventListener("click", () => { state.histBins = 16; rerender(); });
      },
    }));

    const opts = { bins: state.histBins, logX: state.histLogX, ...state.plotAxes, unit: propUnit(prop) };
    mountDiagramCanvas(tb, body, {
      renderSvg: (w, h) => D.renderHistogram(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, { ...opts, ...state.plotAxes }, w, h),
      title: `Export Histogram: ${prop.short}`,
      expandTitle: `Distribution: ${prop.short}`,
      baseName: `perilens_hist_${prop.key}`,
      exportTip: "Export histogram",
      zoomable: { hasX: true, hasY: true },
    });
  }

  function renderBoxPane(tb, body, prefixHtml = "") {
    const D = window.PeriLensDiagrams;
    const prop = currentProp();
    const rerender = () => { renderAllPanes(); persistSettings(); };
    tb.innerHTML = `
      ${prefixHtml}
      <span class="param-label">By</span>
      <select class="select param-select bx-grp">
        <option value="series"${state.boxGroupBy === "series" ? " selected" : ""}>Element Series</option>
        <option value="block"${state.boxGroupBy === "block" ? " selected" : ""}>Orbital Block</option>
        <option value="period"${state.boxGroupBy === "period" ? " selected" : ""}>Period (1–7)</option>
      </select>
      <div class="spacer"></div>
    `;
    tb.querySelector(".bx-grp").addEventListener("change", (ev) => { state.boxGroupBy = ev.target.value; rerender(); });
    tb.appendChild(createSettingsPopover({
      title: "Box plot settings",
      width: 260,
      bodyHtml: `
        <div class="pop-row"><span class="pop-label">Scale</span><label class="chk-label"><input type="checkbox" class="bx-ly"${state.boxLogY ? " checked" : ""}/>LogY</label></div>
        <div class="pop-row"><span class="pop-label">Overlay</span><label class="chk-label"><input type="checkbox" class="bx-pts"${state.boxShowPoints ? " checked" : ""}/>Show Points</label></div>
        ${axisControlsHtml({ hasX: false, hasY: true })}`,
      onInit: (pop) => {
        wireAxisControls(pop, rerender);
        bindPopInputs(pop, [[".bx-ly", "boxLogY", "bool"], [".bx-pts", "boxShowPoints", "bool"]], rerender);
      },
    }));

    const opts = { groupBy: state.boxGroupBy, logY: state.boxLogY, showPoints: state.boxShowPoints, ...state.plotAxes, unit: propUnit(prop) };
    mountDiagramCanvas(tb, body, {
      renderSvg: (w, h) => D.renderGroupBoxPlot(ELEMENTS, new Set(state.selectedZs), prop, resolveValue, { ...opts, ...state.plotAxes }, w, h),
      title: `Export Box Plot: ${prop.short}`,
      expandTitle: `Box Plot: ${prop.short}`,
      baseName: `perilens_box_${prop.key}`,
      exportTip: "Export box plot",
      zoomable: { hasX: false, hasY: true },
    });
  }

  // 5. Contextual Explore Pane (driven directly by the main Property dropdown!)
  function renderExplorePane(tb, body) {
    const D = window.PeriLensDiagrams;
    const prop = currentProp();
    const etype = PROP_TO_EXPLORE[prop.key];

    if (!etype) {
      body.innerHTML = `
        <div class="empty-hint">
          <strong>${esc(prop.short)}</strong> has no specialized model view.<br/>
          Select a supported property in the top bar (or jump directly):
          <div style="margin-top:8px;display:flex;gap:5px;justify-content:center;flex-wrap:wrap">
            <button type="button" class="chip" data-jump="space_group">Powder XRD</button>
            <button type="button" class="chip" data-jump="atomic_emission">Emission Spectrum</button>
            <button type="button" class="chip" data-jump="nmr_parameters">NMR Reference</button>
            <button type="button" class="chip" data-jump="xray_energy">X-ray / Moseley</button>
            <button type="button" class="chip" data-jump="nuclear_binding_energy">Nuclear B/A</button>
            <button type="button" class="chip" data-jump="mech_performance">Ashby Maps</button>
            <button type="button" class="chip" data-jump="galvanic_potential">Galvanic Matrix</button>
            <button type="button" class="chip" data-jump="abundance">Reservoir Profile</button>
            <button type="button" class="chip" data-jump="dietary_intake">Dosage Window</button>
            <button type="button" class="chip" data-jump="alloy_compatibility">Alloy / Phase</button>
            <button type="button" class="chip" data-jump="pourbaix_diagram">Pourbaix (E–pH)</button>
            <button type="button" class="chip" data-jump="phase_temp">P–T / Vapor P</button>
            <button type="button" class="chip" data-jump="debye_temperature">Debye Cv(T)</button>
            <button type="button" class="chip" data-jump="ionization_energy">IE Shell-Jump</button>
          </div>
        </div>`;
      body.querySelectorAll("[data-jump]").forEach((b) => b.addEventListener("click", () => jumpToProperty(b.dataset.jump)));
      return;
    }

    if (etype === "alloy") {
      renderAlloyExplore(tb, body);
      return;
    }

    const selElems = state.selectedZs.length ? state.selectedZs.map((z) => BY_Z[z]) : [BY_Z[state.inspectedZ] || BY_Z[26]];
    const selSet = new Set(state.selectedZs);
    let title = prop.short;
    let renderSvg = null;
    let isHtmlOnly = false;

    if (etype === "pt" || etype === "vapor") {
      const mode = etype === "vapor" ? "vapor" : state.ptSubMode;
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${mode === "pt" ? " active" : ""}" data-pt="pt">P–T Phase</button>
          <button type="button" class="seg-btn${mode === "vapor" ? " active" : ""}" data-pt="vapor">Vapor P</button>
        </div>
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-pt]").forEach((b) => b.addEventListener("click", () => { state.ptSubMode = b.dataset.pt; renderAllPanes(); }));
      title = mode === "vapor" ? "Vapor Pressure (Clausius–Clapeyron)" : "P–T Phase Diagram";
      renderSvg = (w, h) => (mode === "vapor" ? D.renderVaporPressure(selElems, w, h) : D.renderPTPhase(selElems, w, h));
    } else if (etype === "pourbaix") {
      const pElem = BY_Z[state.selectedZs[0] || state.inspectedZ] || BY_Z[26];
      title = `Pourbaix Diagram: ${pElem.symbol}–H₂O (298 K)`;
      tb.innerHTML = `<span class="card-title">${esc(title)}</span><div class="spacer"></div>`;
      renderSvg = (w, h) => D.renderPourbaix(pElem, w, h);
    } else if (etype === "debye") {
      tb.innerHTML = `<span class="card-title">Debye Heat Capacity Cv(T)</span><div class="spacer"></div>`;
      title = "Debye Molar Heat Capacity Cv(T)";
      renderSvg = (w, h) => D.renderDebye(selElems, w, h);
    } else if (etype === "ie") {
      tb.innerHTML = `<span class="card-title">Ionization Energies (1st–6th)</span><div class="spacer"></div>`;
      title = "Successive Ionization Energies (1st–6th)";
      renderSvg = (w, h) => D.renderIESteps(selElems, w, h);
    } else if (etype === "xrd") {
      tb.innerHTML = `
        <span class="param-label">Anode</span>
        <select class="select param-select xrd-anode">
          ${[["Cu", "Cu Kα1"], ["Mo", "Mo Kα1"], ["Co", "Co Kα1"], ["Cr", "Cr Kα1"], ["Fe", "Fe Kα1"]].map(([k, l]) => `<option value="${k}"${state.xrdAnode === k ? " selected" : ""}>${l}</option>`).join("")}
        </select>
        <span class="param-label">FWHM</span>
        <input type="range" class="temp-slider xrd-fwhm" style="width:76px" min="0.15" max="1.2" step="0.05" value="${state.xrdFwhm}" />
        <div class="spacer"></div>
      `;
      tb.querySelector(".xrd-anode").addEventListener("change", (ev) => { state.xrdAnode = ev.target.value; renderAllPanes(); });
      tb.querySelector(".xrd-fwhm").addEventListener("input", (ev) => { state.xrdFwhm = Number(ev.target.value); renderAllPanes(); });
      title = `Powder XRD (${state.xrdAnode} Kα1)`;
      renderSvg = (w, h) => D.renderPowderXRD(selElems, { anode: state.xrdAnode, fwhm: state.xrdFwhm }, w, h);
    } else if (etype === "xray") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.xrayMode === "spectrum" ? " active" : ""}" data-xm="spectrum">Spectrum</button>
          <button type="button" class="seg-btn${state.xrayMode === "moseley" ? " active" : ""}" data-xm="moseley">Moseley's Law</button>
        </div>
        ${state.xrayMode === "spectrum" ? `<label class="chk-label"><input type="checkbox" class="xray-log"${state.xrayLogX ? " checked" : ""}/>LogE</label>` : ""}
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-xm]").forEach((b) => b.addEventListener("click", () => { state.xrayMode = b.dataset.xm; renderAllPanes(); }));
      tb.querySelector(".xray-log")?.addEventListener("change", (ev) => { state.xrayLogX = ev.target.checked; renderAllPanes(); });
      title = state.xrayMode === "moseley" ? "X-ray Moseley's Law" : "Characteristic X-ray Spectrum";
      renderSvg = (w, h) => D.renderXraySpectrum(selElems, ELEMENTS, selSet, { mode: state.xrayMode, logX: state.xrayLogX }, w, h);
    } else if (etype === "emission") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.emMode === "emission" ? " active" : ""}" data-em="emission">Emission</button>
          <button type="button" class="seg-btn${state.emMode === "absorption" ? " active" : ""}" data-em="absorption">Absorption</button>
        </div>
        <div class="segmented small">
          <button type="button" class="seg-btn${state.emRange === "vis" ? " active" : ""}" data-er="vis">Visible</button>
          <button type="button" class="seg-btn${state.emRange === "uvvis" ? " active" : ""}" data-er="uvvis">UV–Vis</button>
        </div>
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-em]").forEach((b) => b.addEventListener("click", () => { state.emMode = b.dataset.em; renderAllPanes(); }));
      tb.querySelectorAll("[data-er]").forEach((b) => b.addEventListener("click", () => { state.emRange = b.dataset.er; renderAllPanes(); }));
      title = `Atomic ${state.emMode === "absorption" ? "Absorption" : "Emission"} Spectrum`;
      renderSvg = (w, h) => D.renderEmissionSpectrum(selElems, { mode: state.emMode, range: state.emRange }, w, h);
    } else if (etype === "nmr") {
      tb.innerHTML = `
        <span class="param-label">B₀</span>
        <select class="select param-select nmr-b0">
          ${[[7.046, "7.05 T (300 MHz)"], [9.395, "9.40 T (400 MHz)"], [11.7433, "11.74 T (500 MHz)"], [14.092, "14.09 T (600 MHz)"], [18.79, "18.79 T (800 MHz)"]].map(([v, l]) => `<option value="${v}"${Math.abs(state.nmrFieldT - v) < 0.05 ? " selected" : ""}>${l}</option>`).join("")}
        </select>
        <div class="spacer"></div>
      `;
      tb.querySelector(".nmr-b0").addEventListener("change", (ev) => { state.nmrFieldT = Number(ev.target.value); renderAllPanes(); });
      title = "NMR Frequency & Receptivity";
      renderSvg = (w, h) => D.renderNMRReference(selElems, ELEMENTS, { fieldT: state.nmrFieldT }, w, h);
    } else if (etype === "nuclear") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.nucMode === "binding" ? " active" : ""}" data-nm="binding">Binding Energy</button>
          <button type="button" class="seg-btn${state.nucMode === "isotopes" ? " active" : ""}" data-nm="isotopes">Isotopes</button>
        </div>
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-nm]").forEach((b) => b.addEventListener("click", () => { state.nucMode = b.dataset.nm; renderAllPanes(); }));
      title = state.nucMode === "isotopes" ? "Natural Isotope Mass Spectrum" : "Nuclear Binding Energy Curve";
      renderSvg = (w, h) => D.renderNuclearView(selElems, ELEMENTS, selSet, { mode: state.nucMode }, w, h);
    } else if (etype === "ashby") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.ashbyPreset === "stiffness" ? " active" : ""}" data-ap="stiffness">E vs ρ</button>
          <button type="button" class="seg-btn${state.ashbyPreset === "wf" ? " active" : ""}" data-ap="wf">WF Law</button>
          <button type="button" class="seg-btn${state.ashbyPreset === "pugh" ? " active" : ""}" data-ap="pugh">Pugh B/G</button>
          <button type="button" class="seg-btn${state.ashbyPreset === "thermal" ? " active" : ""}" data-ap="thermal">κ vs αL</button>
        </div>
        ${state.ashbyPreset === "wf" ? `<select class="select param-select ash-wf"><option value="metals"${state.ashbyWfScope === "metals" ? " selected" : ""}>Metals</option><option value="all"${state.ashbyWfScope === "all" ? " selected" : ""}>All</option></select>` : ""}
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-ap]").forEach((b) => b.addEventListener("click", () => { state.ashbyPreset = b.dataset.ap; renderAllPanes(); }));
      tb.querySelector(".ash-wf")?.addEventListener("change", (ev) => { state.ashbyWfScope = ev.target.value; renderAllPanes(); });
      title = "Ashby Material Selection Map";
      renderSvg = (w, h) => D.renderAshbyMap(ELEMENTS, selSet, { preset: state.ashbyPreset, wfScope: state.ashbyWfScope, getColor: (e) => SERIES_COLOR[e.category] || "#3B82F6" }, w, h);
    } else if (etype === "galvanic") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.galvMode === "series" ? " active" : ""}" data-gm="series">Galvanic Ladder</button>
          <button type="button" class="seg-btn${state.galvMode === "matrix" ? " active" : ""}" data-gm="matrix">Matrix</button>
        </div>
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-gm]").forEach((b) => b.addEventListener("click", () => { state.galvMode = b.dataset.gm; renderAllPanes(); }));
      title = "Seawater Galvanic Compatibility";
      if (state.galvMode === "matrix") {
        isHtmlOnly = true;
        const scroll = document.createElement("div");
        scroll.className = "table-scroll";
        scroll.innerHTML = D.renderGalvanicMatrix(selElems, ELEMENTS, selSet, { mode: "matrix" });
        body.appendChild(scroll);
      } else {
        renderSvg = (w, h) => D.renderGalvanicMatrix(selElems, ELEMENTS, selSet, { mode: "series" }, w, h);
      }
    } else if (etype === "abundance_profile") {
      tb.innerHTML = `
        <div class="segmented small">
          <button type="button" class="seg-btn${state.abundMode === "abs" ? " active" : ""}" data-ab="abs">Absolute</button>
          <button type="button" class="seg-btn${state.abundMode === "ci" ? " active" : ""}" data-ab="ci">CI-Normalized</button>
        </div>
        <div class="spacer"></div>
      `;
      tb.querySelectorAll("[data-ab]").forEach((b) => b.addEventListener("click", () => { state.abundMode = b.dataset.ab; renderAllPanes(); }));
      title = state.abundMode === "ci" ? "CI-Normalized Geochemical Spidergram" : "Reservoir Abundance Profile";
      renderSvg = (w, h) => D.renderAbundanceProfile(selElems, { mode: state.abundMode }, w, h);
    } else if (etype === "dosage") {
      tb.innerHTML = `<span class="card-title">Essentiality &amp; Occupational Dosage Window</span><div class="spacer"></div>`;
      title = "Dosage & Safety Window";
      renderSvg = (w, h) => D.renderDosageWindow(selElems, ELEMENTS, w, h);
    }

    if (renderSvg && !isHtmlOnly) {
      mountDiagramCanvas(tb, body, {
        renderSvg,
        title: `Export Diagram: ${title}`,
        expandTitle: title,
        baseName: `perilens_${etype}`,
        exportTip: "Export diagram",
      });
    }
  }

  function renderAlloyExplore(tb, body) {
    const D = window.PeriLensDiagrams;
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
      mountDiagramCanvas(tb, body, {
        renderSvg: (w, h) => D.renderBinaryPhaseDiagram(host, sol, w, h),
        title: `Export Binary Phase: ${host?.symbol || "A"}–${sol?.symbol || "B"}`,
        expandTitle: `${host?.symbol}–${sol?.symbol} Binary Phase Diagram`,
        baseName: `perilens_${host?.symbol || "A"}_${sol?.symbol || "B"}_phase`,
        exportTip: "Export binary phase diagram",
      });
    }
  }

  function renderAllPanes() {
    if (state.panelOpen) {
      renderPane(0, state.activeTab);
      if (state.splitOpen) renderPane(1, state.splitTab);
    }
    if (expandedModalTab && !$("diag-modal")?.classList.contains("hidden")) {
      renderExpandedDiagModal();
    }
  }

  function renderAll() {
    syncControlStates(currentProp());
    renderPeriodicTable();
    renderAllPanes();
  }

  // ---- Modals (Expanded Interactive Diagram, Table Columns, Context-Aware Sources) ----
  let expandedModalTab = null;

  function renderExpandedDiagModal() {
    const modalTb = $("diag-modal-toolbar");
    const modalBody = $("diag-modal-body");
    if (!modalTb || !modalBody) return;
    if (modalBody._diagRO) {
      modalBody._diagRO.disconnect();
      modalBody._diagRO = null;
    }
    modalTb.innerHTML = "";
    modalBody.innerHTML = "";
    if (expandedModalTab === "explore") renderExplorePane(modalTb, modalBody);
    else renderPlotsPane(modalTb, modalBody);
  }

  function openDiagModal(title, sourceTab = "plots") {
    expandedModalTab = sourceTab === "explore" ? "explore" : "plots";
    $("diag-modal-title").textContent = title;
    $("diag-modal").classList.remove("hidden");
    renderExpandedDiagModal();
  }

  function openColsModal() {
    const body = $("cols-modal-body");
    const activeKey = currentProp().key;
    const selSet = new Set(state.tableCols);
    body.innerHTML = PROPERTIES.map((p) => {
      const isAct = p.key === activeKey;
      const pu = propUnit(p);
      return `
      <label class="col-chk-item"${isAct ? ' style="border-color:var(--accent);background:var(--accent-soft)"' : ""}>
        <input type="checkbox" value="${p.key}"${isAct || selSet.has(p.key) ? " checked" : ""}${isAct ? " disabled" : ""} />
        <span>${esc(p.short)}${pu ? ` (${esc(pu)})` : ""}${isAct ? " <em>(Active)</em>" : ""}</span>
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
      else if (etype === "xrd") { ids.add("icsd_mp"); ids.add("kittel"); ids.add("massalski"); contextTags.push("Powder XRD Simulator"); }
      else if (etype === "xray") { ids.add("nist_xray_neutron"); contextTags.push("X-ray Spectrum / Moseley"); }
      else if (etype === "emission") { ids.add("nist_asd"); contextTags.push("Atomic Emission Spectrum"); }
      else if (etype === "nmr") { ids.add("harris_nmr"); ids.add("nubase"); contextTags.push("NMR Frequency & Receptivity"); }
      else if (etype === "nuclear") { ids.add("ame2020"); ids.add("nubase"); contextTags.push("Nuclear Binding / Isotopes"); }
      else if (etype === "ashby") { ids.add("ashby_pugh"); ids.add("crc"); contextTags.push("Ashby Selection Map"); }
      else if (etype === "galvanic") { ids.add("astm_galvanic"); ids.add("pourbaix"); contextTags.push("Galvanic Matrix"); }
      else if (etype === "abundance_profile") { ids.add("lodders"); ids.add("asplund_sun"); ids.add("mcdonough_rudnick"); ids.add("mcdonough_core"); ids.add("kabata_soil"); ids.add("gaillardet_river"); ids.add("bruland_lohan"); contextTags.push("Reservoir Abundance Profile"); }
      else if (etype === "dosage") { ids.add("nasem_dri"); ids.add("niosh"); contextTags.push("Dosage & Safety Window"); }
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
    const tip = $("tile-tooltip");
    if (z == null) {
      if (tip) tip.classList.add("hidden");
      return;
    }
    const e = BY_Z[z];
    const prop = currentProp();
    const res = resolveValue(e, prop);
    const u = propUnit(prop);
    const vstr = fmtNum(res.value, prop.decimals) + (u && res.value != null ? ` ${u}` : "") + (res.meta && res.value != null ? ` [${res.meta}]` : "");
    setStatus(`Z=${z} ${e.symbol} (${e.name}) · ${e.category || ""} · ${prop.short}: ${vstr}${e.space_group ? ` · ${e.space_group}` : ""}`);

    if (tip && TILE_BY_Z[z]) {
      const rk = rankByZ.get(z);
      const rankHtml = (prop.type === "numeric" && rk != null && rankTotal > 1)
        ? `<span class="tt-rank">#${rk} / ${rankTotal}</span>`
        : "";
      const seriesCol = SERIES_COLOR[e.category] || "var(--accent)";
      tip.innerHTML = `
        <div class="tt-head">
          <span class="tt-dot" style="background:${seriesCol}"></span>
          <strong>${esc(e.symbol)}</strong>
          <span class="tt-name">${esc(e.name)}</span>
          <span class="tt-z">Z=${e.z}</span>
        </div>
        <div class="tt-series">${esc(e.category || "")}</div>
        <div class="tt-val-row">
          <span class="tt-prop">${esc(prop.short)}:</span>
          <strong class="tt-val">${esc(vstr)}</strong>
          ${rankHtml}
        </div>`;
      tip.classList.remove("hidden");
      const r = TILE_BY_Z[z].tile.getBoundingClientRect();
      const tw = tip.offsetWidth || 210;
      const th = tip.offsetHeight || 72;
      let left = r.left + r.width / 2 - tw / 2;
      left = Math.max(8, Math.min(window.innerWidth - tw - 8, left));
      let top = r.top - th - 8;
      if (top < 8) top = r.bottom + 8;
      tip.style.left = `${Math.round(left)}px`;
      tip.style.top = `${Math.round(top)}px`;
    }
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

  function removeSelectedElement(z) {
    const idx = state.selectedZs.indexOf(z);
    if (idx < 0) return;
    state.selectedZs.splice(idx, 1);
    renderAll();
    persistSettings();
  }

  function buildCsv() {
    const prop = currentProp();
    const colKeys = [prop.key, ...state.tableCols.filter((k) => PROP_BY_KEY[k] && k !== prop.key)];
    const cols = [
      { header: "z", get: (e) => e.z },
      { header: "symbol", get: (e) => e.symbol },
      { header: "name", get: (e) => e.name },
      { header: "category", get: (e) => e.category },
      ...colKeys.map((k) => {
        const p = PROP_BY_KEY[k];
        const pu = propUnit(p);
        return { header: pu ? `${p.short} (${pu})` : p.short, get: (e) => resolveValue(e, p).value };
      }),
    ];
    const csvEsc = (v) => (v == null ? "" : /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
    const lines = [cols.map((c) => csvEsc(c.header)).join(",")];
    for (const z of [...state.selectedZs].sort((a, b) => a - b)) {
      const e = BY_Z[z];
      lines.push(cols.map((c) => csvEsc(c.get(e))).join(","));
    }
    return lines.join("\n") + "\n";
  }

  function jumpToProperty(propKey) {
    state.property = propKey;
    populatePropertySelect();
    applyPropertyDefaults(currentProp());
    renderAll();
    persistSettings();
  }

  // Draggable Dock & Split-Pane Splitters (rAF-throttled, cached bounds, deferred SVG redraw)
  const splitter = $("dock-splitter");
  const paneSplitter = $("pane-splitter");
  let dragSplitter = null; // "dock" | "pane" | null
  let dragRect = null;
  let dragRaf = 0;
  let dragLastX = 0;
  let dragLastY = 0;

  function beginSplitterDrag(kind, ev) {
    dragSplitter = kind;
    dragRect = (kind === "dock" ? $("workspace") : $("panel-area")).getBoundingClientRect();
    dragLastX = ev.clientX;
    dragLastY = ev.clientY;
    (kind === "dock" ? splitter : paneSplitter).classList.add("dragging");
    const isRow = (kind === "dock") === (state.dockPosition === "bottom");
    document.body.classList.add("is-resizing", isRow ? "resizing-row" : "resizing-col");
    ev.preventDefault();
  }

  function applySplitterFrame() {
    dragRaf = 0;
    if (!dragSplitter || !dragRect) return;
    if (dragSplitter === "dock") {
      if (state.dockPosition === "bottom") {
        state.panelSize = Math.max(180, Math.min(dragRect.height - 220, Math.round(dragRect.bottom - dragLastY)));
      } else if (state.dockPosition === "left") {
        state.panelSize = Math.max(280, Math.min(dragRect.width - 360, Math.round(dragLastX - dragRect.left)));
      } else {
        state.panelSize = Math.max(280, Math.min(dragRect.width - 360, Math.round(dragRect.right - dragLastX)));
      }
      $("panel-area").style.flexBasis = `${state.panelSize}px`;
    } else {
      const raw = state.dockPosition === "bottom"
        ? (dragLastX - dragRect.left) / (dragRect.width || 1)
        : (dragLastY - dragRect.top) / (dragRect.height || 1);
      state.splitRatio = Math.max(0.2, Math.min(0.8, Math.round(raw * 1000) / 1000));
      $("pane-0").style.flex = `${state.splitRatio} 1 0`;
      $("pane-1").style.flex = `${1 - state.splitRatio} 1 0`;
    }
  }

  splitter.addEventListener("mousedown", (ev) => beginSplitterDrag("dock", ev));
  paneSplitter.addEventListener("mousedown", (ev) => beginSplitterDrag("pane", ev));
  paneSplitter.addEventListener("dblclick", () => { state.splitRatio = 0.5; syncLayout(); persistSettings(); });
  document.addEventListener("mousemove", (ev) => {
    if (!dragSplitter) return;
    dragLastX = ev.clientX;
    dragLastY = ev.clientY;
    if (!dragRaf) dragRaf = requestAnimationFrame(applySplitterFrame);
  });
  document.addEventListener("mouseup", () => {
    if (!dragSplitter) return;
    if (dragRaf) { cancelAnimationFrame(dragRaf); applySplitterFrame(); }
    dragSplitter = null;
    dragRect = null;
    splitter.classList.remove("dragging");
    paneSplitter.classList.remove("dragging");
    document.body.classList.remove("is-resizing", "resizing-row", "resizing-col");
    window.dispatchEvent(new Event("perilens:resize-end"));
    persistSettings();
  });

  function applyPropertyDefaults(p) {
    state.logScale = Boolean(p.default_log);
    $("log-chk").checked = state.logScale;
    state.colorMin = state.colorMax = "";
    state.plotAxes = defaultPlotAxes();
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
  $("prop-select").addEventListener("change", () => {
    state.property = $("prop-select").value;
    applyPropertyDefaults(currentProp());
    renderAll();
    persistSettings();
  });

  $("cmap-select").addEventListener("change", () => { state.colormap = $("cmap-select").value; renderAll(); persistSettings(); });
  $("reverse-cmap-chk").addEventListener("change", () => { state.reverseCmap = $("reverse-cmap-chk").checked; renderAll(); persistSettings(); });
  $("log-chk").addEventListener("change", () => { state.logScale = $("log-chk").checked; renderAll(); persistSettings(); });

  wireSmartNumberInput($("color-min"), "colorMin", () => autoColorMeta.vmin, () => autoColorMeta.step, renderAll);
  wireSmartNumberInput($("color-max"), "colorMax", () => autoColorMeta.vmax, () => autoColorMeta.step, renderAll);
  $("color-range-reset-btn").addEventListener("click", () => {
    state.colorMin = state.colorMax = "";
    $("color-min").value = ""; $("color-max").value = "";
    renderAll();
  });

  $("theme-select").addEventListener("change", () => { state.themeMode = $("theme-select").value; applyTheme(); persistSettings(); });
  const onUnitChange = (affectedUnits) => {
    if (affectedUnits.includes(currentProp().unit)) {
      state.colorMin = state.colorMax = "";
      state.fltValMin = state.fltValMax = "";
      if ($("color-min")) $("color-min").value = "";
      if ($("color-max")) $("color-max").value = "";
      if ($("flt-val-min")) $("flt-val-min").value = "";
      if ($("flt-val-max")) $("flt-val-max").value = "";
      state.plotAxes = defaultPlotAxes();
    }
    populatePropertySelect();
    updateValueFilterUI();
    renderAll();
    persistSettings();
  };

  document.querySelectorAll("#temp-unit-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.tempUnit = ["K", "C", "F"].includes(b.dataset.tunit) ? b.dataset.tunit : "K";
    onUnitChange(["K"]);
  }));
  document.querySelectorAll("#press-unit-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.pressUnit = ["GPa", "MPa", "kbar", "Mpsi"].includes(b.dataset.punit) ? b.dataset.punit : "GPa";
    onUnitChange(["GPa"]);
  }));
  document.querySelectorAll("#energy-unit-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.energyUnit = ["auto", "eV", "kJ/mol", "kcal/mol"].includes(b.dataset.eunit) ? b.dataset.eunit : "auto";
    onUnitChange(["eV", "eV/atom", "kJ/mol"]);
  }));
  document.querySelectorAll("#dist-unit-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.distUnit = ["auto", "pm", "A", "nm"].includes(b.dataset.dunit) ? b.dataset.dunit : "auto";
    onUnitChange(["pm", "Å"]);
  }));

  $("quick-viz-btn")?.addEventListener("click", () => {
    if (currentProp().type !== "numeric") return;
    if (state.useColor && !state.useSize) {
      // Heatmap -> Balls
      state.useColor = false;
      state.useSize = true;
    } else if (!state.useColor && state.useSize) {
      // Balls -> Both (Color + Size)
      state.useColor = true;
      state.useSize = true;
    } else {
      // Both (or neither) -> Heatmap
      state.useColor = true;
      state.useSize = false;
    }
    renderAll();
    persistSettings();
  });
  $("quick-theme-btn")?.addEventListener("click", () => {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    state.themeMode = isDark ? "light" : "dark";
    if ($("theme-select")) $("theme-select").value = state.themeMode;
    applyTheme();
    persistSettings();
  });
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

  $("invert-btn").addEventListener("click", () => {
    const prop = currentProp();
    if (SINGLE_SELECT_PROPS.has(prop.key)) return;
    const cur = new Set(state.selectedZs);
    state.selectedZs = ELEMENTS.filter((e) => {
      const v = resolveValue(e, prop).value;
      return v != null && v !== "" && !cur.has(e.z);
    }).map((e) => e.z);
    if (state.selectedZs.length) state.inspectedZ = state.selectedZs[0];
    renderAll();
    persistSettings();
    setStatus(`Inverted selection (${state.selectedZs.length} elements).`);
  });

  $("clear-btn").addEventListener("click", () => {
    state.selectedZs = [];
    kbdFocusActive = false;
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

  let recordingShortcutId = null;

  function eventToShortcut(ev) {
    const k = ev.key;
    if (!k || k === "Control" || k === "Shift" || k === "Alt" || k === "Meta") return null;
    const mods = [];
    if (ev.ctrlKey || ev.metaKey) mods.push("Ctrl");
    if (ev.altKey) mods.push("Alt");
    // Only include Shift for multi-char keys or letters with modifiers; keep literal symbols like "?" or "/"
    const isLetter = /^[a-zA-Z]$/.test(k);
    if (ev.shiftKey && (mods.length > 0 || k.length > 1)) mods.push("Shift");
    const keyPart = isLetter ? k.toUpperCase() : (k === " " ? "Space" : k);
    return mods.length ? `${mods.join("+")}+${keyPart}` : keyPart;
  }

  function syncShortcutHints() {
    const sc = state.shortcuts;
    const kbd = document.querySelector(".omni-kbd");
    if (kbd) kbd.textContent = sc.search || "/";
    const bar = $("status-shortcuts-btn");
    if (bar) {
      bar.textContent = `Click / Drag: Select · ${sc.search} Search · ${sc.togglePanel} Panel · ${sc.openShortcuts} Shortcuts`;
    }
    const ptBtn = $("panel-toggle-btn");
    if (ptBtn) {
      ptBtn.title = state.panelOpen ? `Minimize panel (${sc.togglePanel})` : `Show Inspector & Plots panel (${sc.togglePanel})`;
    }
  }

  function renderShortcutRows(host) {
    if (!host) return;
    host.innerHTML = SHORTCUT_DEFS.map((d) => {
      const isRec = recordingShortcutId === d.id;
      const cur = state.shortcuts[d.id] || DEFAULT_SHORTCUTS[d.id];
      return `<div class="sc-row">
        <div><div class="sc-desc">${esc(d.label)}</div><div class="sc-sub">${esc(d.note)}</div></div>
        <button type="button" class="sc-key-btn${isRec ? " recording" : ""}" data-sc-id="${d.id}" title="Click and press a new key combination">${isRec ? "Press key…" : esc(cur)}</button>
      </div>`;
    }).join("");
    host.querySelectorAll(".sc-key-btn").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        recordingShortcutId = recordingShortcutId === btn.dataset.scId ? null : btn.dataset.scId;
        renderShortcutsModal();
      });
    });
  }

  function renderShortcutsModal() {
    renderShortcutRows($("shortcuts-pop-list"));
    const host = $("shortcuts-body");
    if (!host) return;
    host.innerHTML = `
      <div>
        <div class="sc-section-title">Customizable Shortcuts</div>
        <div class="sc-list" id="shortcuts-modal-list"></div>
      </div>
      <div>
        <div class="sc-section-title">Navigation &amp; Mouse Gestures</div>
        <div class="sc-list">
          ${STATIC_GESTURES.map(([k, desc]) => `<div class="sc-row"><span class="sc-desc">${esc(desc)}</span><kbd class="sc-kbd-static">${esc(k)}</kbd></div>`).join("")}
        </div>
      </div>`;
    renderShortcutRows($("shortcuts-modal-list"));
  }

  function openShortcutsModal() {
    closeAllPopovers();
    recordingShortcutId = null;
    renderShortcutsModal();
    $("shortcuts-modal")?.classList.remove("hidden");
  }

  document.addEventListener("keydown", (ev) => {
    if (recordingShortcutId) {
      ev.preventDefault();
      ev.stopPropagation();
      if (ev.key === "Escape") {
        recordingShortcutId = null;
        renderShortcutsModal();
        return;
      }
      const combo = eventToShortcut(ev);
      if (!combo) return;
      state.shortcuts[recordingShortcutId] = combo;
      recordingShortcutId = null;
      syncShortcutHints();
      renderShortcutsModal();
      persistSettings();
      setStatus(`Shortcut updated to ${combo}`);
      return;
    }

    const tag = document.activeElement?.tagName;
    const inField = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
    const combo = eventToShortcut(ev);
    const sc = state.shortcuts;

    if (ev.ctrlKey && ev.key === "0") {
      ev.preventDefault();
      applyPanelZoom(lastHoveredPanel, 1.0);
    } else if (combo && combo === sc.togglePanel && (!inField || combo.includes("+"))) {
      ev.preventDefault();
      state.panelOpen = !state.panelOpen;
      syncLayout();
      if (state.panelOpen) renderAllPanes();
      persistSettings();
    } else if (((ev.ctrlKey || ev.metaKey) && (ev.key === "k" || ev.key === "f")) || (combo && combo === sc.search && (!inField || combo.includes("+")))) {
      ev.preventDefault();
      const s = $("search-input");
      s?.focus();
      s?.select();
    } else if (ev.key === "Escape") {
      const openModal = document.querySelector(".modal-backdrop:not(.hidden)");
      const openPop = document.querySelector(".visual-popover:not(.hidden), .plot-pop:not(.hidden)");
      if (openModal) {
        boundModals.forEach((close) => close());
      } else if (openPop) {
        closeAllPopovers();
      } else if (!inField && state.selectedZs.length) {
        $("clear-btn")?.click();
        setStatus("Selection cleared");
      }
    } else if (combo && combo === sc.openShortcuts && (!inField || combo.includes("+"))) {
      ev.preventDefault();
      openShortcutsModal();
    } else if (combo && combo === sc.toggleLog && (!inField || combo.includes("+"))) {
      if (currentProp().type === "numeric") {
        ev.preventDefault();
        state.logScale = !state.logScale;
        if ($("log-chk")) $("log-chk").checked = state.logScale;
        renderAll();
        persistSettings();
        setStatus(state.logScale ? "Log10 scale enabled" : "Linear scale enabled");
      }
    } else if (combo && combo === sc.cycleViz && (!inField || combo.includes("+"))) {
      if (currentProp().type === "numeric") {
        ev.preventDefault();
        $("quick-viz-btn")?.click();
      }
    } else if (!inField && !ev.ctrlKey && !ev.metaKey && !ev.altKey && (ev.key === "ArrowLeft" || ev.key === "ArrowRight" || ev.key === "ArrowUp" || ev.key === "ArrowDown")) {
      ev.preventDefault();
      const cur = BY_Z[state.inspectedZ] || BY_Z[1];
      let nextElem = null;
      if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") {
        const step = ev.key === "ArrowRight" ? 1 : -1;
        const nextZ = ((cur.z - 1 + step + ELEMENTS.length) % ELEMENTS.length) + 1;
        nextElem = BY_Z[nextZ];
      } else {
        const dir = ev.key === "ArrowDown" ? 1 : -1;
        const candidates = ELEMENTS
          .filter((el) => el.col === cur.col && (dir > 0 ? el.row > cur.row : el.row < cur.row))
          .sort((a, b) => Math.abs(a.row - cur.row) - Math.abs(b.row - cur.row));
        if (candidates.length) {
          nextElem = candidates[0];
        } else {
          // Nearest element in adjacent row if exact column is empty
          const rowCands = ELEMENTS
            .filter((el) => (dir > 0 ? el.row > cur.row : el.row < cur.row))
            .sort((a, b) => (Math.abs(a.row - cur.row) - Math.abs(b.row - cur.row)) || (Math.abs(a.col - cur.col) - Math.abs(b.col - cur.col)));
          if (rowCands.length) nextElem = rowCands[0];
        }
      }
      if (nextElem) {
        kbdFocusActive = true;
        state.inspectedZ = nextElem.z;
        renderPeriodicTable();
        renderAllPanes();
        setStatus(`Z=${nextElem.z} ${nextElem.symbol} (${nextElem.name}) — Space to select`);
        persistSettings();
      }
    } else if (!inField && tag !== "BUTTON" && !ev.ctrlKey && !ev.metaKey && !ev.altKey && (ev.key === " " || ev.key === "Enter")) {
      ev.preventDefault();
      if (BY_Z[state.inspectedZ]) toggleSelectElement(state.inspectedZ);
    }
  });
  // ---- Live Omnibox Search (Elements, Properties, Series, Blocks, Periods/Rows, Groups) ----
  const searchInput = $("search-input");
  const searchPop = $("search-results");
  let searchHits = [];
  let searchIdx = 0;

  // Build structural search index dynamically from dataset (zero hardcoding)
  const STRUCT_SEARCH_INDEX = (() => {
    const entries = [];
    const bySeries = new Map(), byBlock = new Map(), byPeriod = new Map(), byGroup = new Map();
    for (const e of ELEMENTS) {
      if (e.category) (bySeries.get(e.category) || bySeries.set(e.category, []).get(e.category)).push(e.z);
      if (e.block) (byBlock.get(e.block) || byBlock.set(e.block, []).get(e.block)).push(e.z);
      if (e.period) (byPeriod.get(e.period) || byPeriod.set(e.period, []).get(e.period)).push(e.z);
      if (e.group_id) (byGroup.get(e.group_id) || byGroup.set(e.group_id, []).get(e.group_id)).push(e.z);
    }
    for (const [name, zs] of [...bySeries.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
      entries.push({ kind: "set", zs, label: `${name} (${zs.length})`, tag: "Series", terms: [name.toLowerCase()] });
    }
    for (const [blk, zs] of [...byBlock.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
      entries.push({ kind: "set", zs, label: `${blk}-block (${zs.length})`, tag: "Block", terms: [`${blk}-block`, `${blk} block`, `block ${blk}`] });
    }
    for (const [per, zs] of [...byPeriod.entries()].sort((a, b) => a[0] - b[0])) {
      entries.push({ kind: "set", zs, label: `Period ${per} / Row ${per} (${zs.length})`, tag: "Period", terms: [`period ${per}`, `row ${per}`, `p${per}`] });
    }
    for (const [grp, zs] of [...byGroup.entries()].sort((a, b) => a[0] - b[0])) {
      entries.push({ kind: "set", zs, label: `Group ${grp} (${zs.length})`, tag: "Group", terms: [`group ${grp}`, `col ${grp}`, `column ${grp}`, `g${grp}`] });
    }
    return entries;
  })();

  const SUB_DIGITS = "₀₁₂₃₄₅₆₇₈₉";
  function parseChemicalFormula(raw) {
    const clean = raw.trim().replace(/[-·\s]+/g, "");
    if (!clean || clean.length < 2 || !/[A-Z]/.test(clean)) return null;
    if (!/^(?:[A-Z][a-z]?(?:\d+(?:\.\d+)?)?)+$/.test(clean)) return null;
    const re = /([A-Z][a-z]?)(\d+(?:\.\d+)?)?/g;
    const counts = new Map();
    let m, totalTokens = 0;
    while ((m = re.exec(clean)) !== null) {
      const el = BY_SYM[m[1]];
      if (!el) return null;
      const n = m[2] ? Number(m[2]) : 1;
      counts.set(el.z, (counts.get(el.z) || 0) + n);
      totalTokens++;
    }
    if (counts.size < 2 && totalTokens < 2) return null;
    let mass = 0;
    let massOk = true;
    for (const [z, n] of counts.entries()) {
      const aw = BY_Z[z]?.atomic_weight;
      if (aw == null) { massOk = false; break; }
      mass += aw * n;
    }
    const pretty = clean.replace(/\d/g, (d) => SUB_DIGITS[Number(d)]);
    const syms = [...counts.keys()].map((z) => BY_Z[z].symbol).join(", ");
    return {
      zs: [...counts.keys()],
      label: massOk ? `${pretty} · ${mass.toFixed(2)} g/mol (${syms})` : `${pretty} (${syms})`,
    };
  }

  function findSearchHits(raw) {
    const q = raw.trim().toLowerCase();
    if (!q) return [];
    const hits = [];
    const selSet = new Set(state.selectedZs);
    const formula = parseChemicalFormula(raw);
    if (formula) {
      hits.push({ kind: "set", zs: formula.zs, label: formula.label, tag: "Formula" });
    }
    const isNumQ = /^\d+$/.test(q);
    if (isNumQ) {
      const exact = BY_Z[Number(q)];
      if (exact) hits.push({ kind: "el", z: exact.z, label: `${exact.z} ${exact.symbol} — ${exact.name}`, tag: selSet.has(exact.z) ? "Selected" : "Element" });
    } else {
      const elExact = [], elPrefix = [], elSub = [];
      for (const e of ELEMENTS) {
        const sym = e.symbol.toLowerCase(), nm = e.name.toLowerCase();
        if (sym === q || nm === q) elExact.push(e);
        else if (sym.startsWith(q) || nm.startsWith(q)) elPrefix.push(e);
        else if (nm.includes(q)) elSub.push(e);
      }
      for (const e of [...elExact, ...elPrefix, ...elSub].slice(0, 5)) {
        hits.push({ kind: "el", z: e.z, label: `${e.z} ${e.symbol} — ${e.name}`, tag: selSet.has(e.z) ? "Selected" : "Element" });
      }
    }

    const stExact = [], stSub = [];
    for (const entry of STRUCT_SEARCH_INDEX) {
      if (entry.terms.some((t) => t === q)) stExact.push(entry);
      else if (entry.terms.some((t) => t.includes(q)) || entry.tag.toLowerCase().startsWith(q)) stSub.push(entry);
    }
    for (const s of [...stExact, ...stSub].slice(0, 5)) hits.push(s);

    if (!isNumQ) {
      const pExact = [], pSub = [];
      for (const p of PROPERTIES) {
        const sh = p.short.toLowerCase(), lb = p.label.toLowerCase(), ky = p.key.toLowerCase();
        if (sh === q || ky === q) pExact.push(p);
        else if (sh.includes(q) || lb.includes(q) || ky.includes(q)) pSub.push(p);
      }
      for (const p of [...pExact, ...pSub].slice(0, 5)) {
        const pu = propUnit(p);
        hits.push({ kind: "prop", key: p.key, label: `${p.short}${pu ? ` (${pu})` : ""}`, tag: p.group });
      }
    }
    return hits.slice(0, 10);
  }

  function applySearchHit(hit) {
    if (!hit) return;
    if (hit.kind === "el") {
      toggleSelectElement(hit.z);
    } else if (hit.kind === "set") {
      if (SINGLE_SELECT_PROPS.has(currentProp().key)) {
        state.selectedZs = [hit.zs[0]];
      } else {
        state.selectedZs = [...hit.zs];
      }
      if (state.selectedZs.length) state.inspectedZ = state.selectedZs[0];
      renderAll();
      persistSettings();
      setStatus(`Selected ${state.selectedZs.length} elements (${hit.label.replace(/\s*\(\d+\)$/, "")}).`);
    } else {
      jumpToProperty(hit.key);
      setStatus(`Switched property to ${PROP_BY_KEY[hit.key]?.short || hit.key}`);
    }
    searchInput.value = "";
    searchHits = [];
    searchPop.classList.add("hidden");
  }

  function renderSearchDropdown() {
    const q = searchInput.value.trim();
    if (!q) { searchHits = []; searchPop.classList.add("hidden"); return; }
    searchHits = findSearchHits(q);
    if (searchIdx >= searchHits.length) searchIdx = 0;
    searchPop.innerHTML = searchHits.length
      ? searchHits.map((h, i) => `<div class="sr-item${i === searchIdx ? " active" : ""}" data-si="${i}" role="option"><span class="sr-main">${esc(h.label)}</span><span class="sr-tag">${esc(h.tag)}</span></div>`).join("")
      : `<div class="sr-empty">No match for "${esc(q)}"</div>`;
    searchPop.querySelectorAll(".sr-item").forEach((el) => {
      el.addEventListener("mousedown", (ev) => {
        ev.preventDefault();
        applySearchHit(searchHits[Number(el.dataset.si)]);
      });
    });
    const w = Math.max(300, Math.round(searchInput.getBoundingClientRect().width));
    positionFloatingPopover(searchInput, searchPop, w, false);
  }

  function syncSearchHighlight() {
    searchPop.querySelectorAll(".sr-item").forEach((el, i) => {
      el.classList.toggle("active", i === searchIdx);
      if (i === searchIdx) el.scrollIntoView({ block: "nearest" });
    });
  }

  searchInput.addEventListener("input", () => { searchIdx = 0; renderSearchDropdown(); });
  searchInput.addEventListener("focus", () => { if (searchInput.value.trim()) renderSearchDropdown(); });
  searchInput.addEventListener("click", (ev) => ev.stopPropagation());
  searchPop.addEventListener("click", (ev) => ev.stopPropagation());
  searchInput.addEventListener("keydown", (ev) => {
    if (ev.key === "ArrowDown" && searchHits.length) {
      ev.preventDefault();
      searchIdx = (searchIdx + 1) % searchHits.length;
      syncSearchHighlight();
    } else if (ev.key === "ArrowUp" && searchHits.length) {
      ev.preventDefault();
      searchIdx = (searchIdx - 1 + searchHits.length) % searchHits.length;
      syncSearchHighlight();
    } else if (ev.key === "Enter") {
      ev.preventDefault();
      if (!searchHits.length && searchInput.value.trim()) searchHits = findSearchHits(searchInput.value);
      if (searchHits.length) applySearchHit(searchHits[searchIdx] || searchHits[0]);
      else if (searchInput.value.trim()) setStatus(`No element or property matching "${searchInput.value.trim()}"`);
    } else if (ev.key === "Escape") {
      searchPop.classList.add("hidden");
      searchInput.blur();
    }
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

  $("split-toggle-btn").addEventListener("click", () => {
    state.splitOpen = !state.splitOpen;
    if (state.splitOpen && state.splitTab === state.activeTab) {
      const hasExplore = Boolean(PROP_TO_EXPLORE[currentProp().key]);
      if (hasExplore && state.activeTab !== "explore") state.splitTab = "explore";
      else state.splitTab = state.activeTab === "inspector" ? "plots" : "inspector";
    }
    syncLayout();
    renderAllPanes();
    persistSettings();
  });
  $("close-split-btn").addEventListener("click", () => { state.splitOpen = false; syncLayout(); persistSettings(); });
  const dockPop = $("dock-popover");
  $("dock-toggle-btn").addEventListener("click", (ev) => {
    ev.stopPropagation();
    const wasHidden = dockPop.classList.contains("hidden");
    closeAllPopovers();
    if (wasHidden) positionFloatingPopover($("dock-toggle-btn"), dockPop, 155, true);
  });
  dockPop?.addEventListener("click", (ev) => ev.stopPropagation());
  dockPop?.querySelectorAll(".dock-opt-btn").forEach((b) => b.addEventListener("click", () => {
    const next = b.dataset.dock;
    if (["bottom", "right", "left"].includes(next)) {
      state.dockPosition = next;
      state.panelSize = next === "bottom" ? 310 : 440;
      dockPop.classList.add("hidden");
      syncLayout();
      renderAllPanes();
      persistSettings();
    }
  }));

  const togglePanelOpen = () => {
    state.panelOpen = !state.panelOpen;
    syncLayout();
    if (state.panelOpen) renderAllPanes();
    persistSettings();
  };
  $("panel-toggle-btn")?.addEventListener("click", togglePanelOpen);
  $("sel-badge")?.addEventListener("click", () => {
    state.panelOpen = true;
    if (state.selectedZs.length > 0 && state.activeTab === "inspector") {
      state.activeTab = "plots";
    }
    syncLayout();
    renderAllPanes();
    persistSettings();
  });
  $("panel-hide-btn")?.addEventListener("click", () => {
    state.panelOpen = false;
    syncLayout();
    persistSettings();
  });

  // Popovers & Modals
  const visualPop = $("visual-popover");
  let activeSettingsTab = "display";
  function setSettingsTab(tab) {
    activeSettingsTab = tab;
    recordingShortcutId = null;
    document.querySelectorAll("#settings-tab-group .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.stab === tab));
    document.querySelectorAll("#visual-popover .settings-tab-pane").forEach((p) => p.classList.toggle("hidden", p.dataset.stpane !== tab));
    if (tab === "shortcuts") renderShortcutRows($("shortcuts-pop-list"));
  }
  document.querySelectorAll("#settings-tab-group .seg-btn").forEach((b) => {
    b.addEventListener("click", () => setSettingsTab(b.dataset.stab));
  });
  $("visual-btn").addEventListener("click", (ev) => {
    ev.stopPropagation();
    const wasHidden = visualPop.classList.contains("hidden");
    closeAllPopovers();
    if (wasHidden) {
      setSettingsTab(activeSettingsTab);
      positionFloatingPopover($("visual-btn"), visualPop, 356, true);
    }
  });
  visualPop.addEventListener("click", (ev) => ev.stopPropagation());
  // Standardized PT Export Button -> Unified Tabbed Export Modal
  $("pt-export-btn").addEventListener("click", () => {
    visualPop.classList.add("hidden");
    const prop = currentProp();
    openImageExportModal({
      title: `Export Periodic Table: ${prop.short}`,
      baseName: `perilens_table_${prop.key}`,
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
    "Light": { builtinCss: true, dark: false, vars: { "--bg": "#DFE4EC", "--surface": "#EDF0F5", "--text": "#1E293B", "--accent": "#2563EB", "--text-muted": "#526175" } },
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

  const DIVERGING_DEFAULTS = new Set(["bwr", "coolwarm"]);
  const BUILTIN_CMAPS = {
    ...Object.fromEntries(DEFAULT_CMAP_KEYS.map((k) => [k, { type: DIVERGING_DEFAULTS.has(k) ? "Default · Diverging" : "Default", stops: COLORMAPS[k] }])),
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
    if (previewThemeObj) { previewThemeObj = null; applyTheme(); changed = true; }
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
    const isThemes = galleryTab === "themes";
    const catalog = isThemes ? BUILTIN_THEMES : BUILTIN_CMAPS;
    const enabledList = isThemes ? state.enabledThemes : state.enabledColormaps;
    const entries = Object.entries(catalog).filter(([name]) => !q || name.toLowerCase().includes(q));
    const onlyOne = enabledList.length <= 1;

    grid.innerHTML = entries.map(([name, item]) => {
      const installed = enabledList.includes(name);
      const lockLast = installed && onlyOne;
      const isPrev = isThemes ? (previewThemeObj === item) : (previewCmap && previewCmap.name === name);
      const tag = isThemes ? `${item.builtinCss ? "Default · " : ""}${item.dark ? "Dark" : "Light"}` : item.type;
      let visualHtml = "";
      if (isThemes) {
        const v = item.vars || {};
        const swatches = [v["--bg"], v["--surface"], v["--text"], v["--accent"], v["--text-muted"]].filter(Boolean);
        visualHtml = `<div class="gal-swatches">${swatches.map((c) => `<span class="gal-swatch" style="background:${c}" title="${c}"></span>`).join("")}</div>`;
      } else {
        const grad = item.stops.map(([t, rgb]) => `rgb(${rgb[0]},${rgb[1]},${rgb[2]}) ${(t * 100).toFixed(0)}%`).join(", ");
        visualHtml = `<div class="gal-grad" style="background:linear-gradient(90deg, ${grad})"></div>`;
      }
      return `<div class="gal-card${isPrev ? " previewing" : ""}">
        <div class="gal-head">
          <span class="gal-title">${esc(name)}</span>
          <span class="gal-tag">${esc(tag)}</span>
        </div>
        ${visualHtml}
        <div class="gal-actions">
          <button type="button" class="btn small gal-prev" data-name="${esc(name)}">${isPrev ? "Previewing" : "Preview"}</button>
          <button type="button" class="btn small gal-toggle" data-name="${esc(name)}"${lockLast ? ` disabled title="At least one ${isThemes ? "theme" : "colormap"} must remain in your dropdown"` : ""} style="${installed ? "border-color:#10B981;color:#10B981" : ""}">${installed ? "✓ Added" : "+ Add"}</button>
        </div>
      </div>`;
    }).join("") || `<div class="empty-hint">No ${isThemes ? "themes" : "colormaps"} matching "${esc(q)}".</div>`;

    grid.querySelectorAll(".gal-prev").forEach((b) => b.addEventListener("click", () => {
      const name = b.dataset.name;
      if (isThemes) {
        previewThemeObj = BUILTIN_THEMES[name];
        applyTheme();
      } else {
        if (!savedCmapBeforePreview) savedCmapBeforePreview = state.colormap;
        previewCmap = { name, stops: BUILTIN_CMAPS[name].stops };
        state.colormap = name;
        renderPeriodicTable();
        renderAllPanes();
      }
      $("packs-status").textContent = `Previewing ${isThemes ? "theme" : "colormap"} "${name}" — click + Add to keep it in your dropdown, or Close to revert.`;
      renderGalleryGrid();
    }));

    grid.querySelectorAll(".gal-toggle").forEach((b) => b.addEventListener("click", () => {
      const name = b.dataset.name;
      const idx = enabledList.indexOf(name);
      if (idx >= 0) {
        if (enabledList.length <= 1) {
          $("packs-status").textContent = `At least one ${isThemes ? "theme" : "colormap"} must remain enabled.`;
          return;
        }
        enabledList.splice(idx, 1);
        delete (isThemes ? state.customThemes : state.customColormaps)[name];
        $("packs-status").textContent = `Removed "${name}" from your dropdown.`;
      } else {
        enabledList.push(name);
        if (isThemes) {
          if (!BUILTIN_THEMES[name].builtinCss) state.customThemes[name] = BUILTIN_THEMES[name];
          state.themeMode = themeKeyToMode(name);
          previewThemeObj = null;
        } else {
          const stops = BUILTIN_CMAPS[name].stops;
          if (!DEFAULT_CMAP_KEYS.includes(name)) state.customColormaps[name] = stops;
          COLORMAPS[name] = stops;
          state.colormap = name;
          previewCmap = null;
          savedCmapBeforePreview = null;
        }
        $("packs-status").textContent = `Added & applied "${name}"!`;
      }
      syncCustomPacksToControls();
      if (isThemes) applyTheme();
      else renderAll();
      persistSettings();
      renderGalleryGrid();
    }));
  }

  const boundModals = [];
  function bindModal(modalId, closeBtnIds = [], onClose = null) {
    const el = $(modalId);
    const close = () => {
      if (onClose) onClose();
      el.classList.add("hidden");
    };
    closeBtnIds.forEach((id) => $(id)?.addEventListener("click", close));
    el.addEventListener("click", (ev) => { if (ev.target === el) close(); });
    boundModals.push(close);
    return close;
  }

  $("online-packs-btn").addEventListener("click", () => {
    closeAllPopovers();
    $("packs-modal").classList.remove("hidden");
    $("packs-status").textContent = `${Object.keys(BUILTIN_THEMES).length} themes & ${Object.keys(BUILTIN_CMAPS).length} scientific colormaps ready offline. Click Preview to test live, or + Add to include in your dropdowns.`;
    renderGalleryGrid();
  });
  $("gallery-search").addEventListener("input", renderGalleryGrid);
  document.querySelectorAll("#gallery-tab-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    galleryTab = b.dataset.gtab;
    document.querySelectorAll("#gallery-tab-group .seg-btn").forEach((x) => x.classList.toggle("active", x.dataset.gtab === galleryTab));
    renderGalleryGrid();
  }));

  document.addEventListener("click", closeAllPopovers);

  bindModal("export-img-modal", ["exp-close-btn", "exp-cancel-btn"]);
  bindModal("packs-modal", ["packs-close-btn"], clearGalleryPreview);
  bindModal("cols-modal", ["cols-close-btn"]);
  bindModal("diag-modal", ["close-diag-modal-btn"], () => {
    expandedModalTab = null;
    const mb = $("diag-modal-body");
    if (mb?._diagRO) { mb._diagRO.disconnect(); mb._diagRO = null; }
  });
  bindModal("sources-modal", ["close-sources-btn"]);
  bindModal("updates-modal", ["close-updates-btn"]);
  bindModal("shortcuts-modal", ["shortcuts-close-btn"], () => { recordingShortcutId = null; });

  // ---- About & OS-Aware Software Updates ----
  const updateState = {
    checking: false,
    installing: false,
    result: null,
    installResult: null,
  };

  const verLabel = $("updates-ver-label");
  if (verLabel) verLabel.textContent = `v${BOOT.version || "1.0.0"}`;

  function fmtBytes(n) {
    if (!n || n <= 0) return "";
    if (n >= 1048576) return `${(n / 1048576).toFixed(1)} MB`;
    return `${Math.max(1, Math.round(n / 1024))} KB`;
  }

  function formatReleaseNotesHtml(md) {
    const raw = String(md || "").trim();
    if (!raw) return `<div style="color:var(--muted)">No release notes provided for this release.</div>`;
    const lines = raw.split(/\r?\n/);
    const out = [];
    let inList = false;
    const inlineFmt = (s) => esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    for (const line of lines) {
      const t = line.trim();
      if (!t) {
        if (inList) { out.push("</ul>"); inList = false; }
        continue;
      }
      if (/^#{1,3}\s+/.test(t)) {
        if (inList) { out.push("</ul>"); inList = false; }
        out.push(`<h4>${inlineFmt(t.replace(/^#{1,3}\s+/, ""))}</h4>`);
      } else if (/^[-*•]\s+/.test(t)) {
        if (!inList) { out.push("<ul>"); inList = true; }
        out.push(`<li>${inlineFmt(t.replace(/^[-*•]\s+/, ""))}</li>`);
      } else {
        if (inList) { out.push("</ul>"); inList = false; }
        out.push(`<div>${inlineFmt(t)}</div>`);
      }
    }
    if (inList) out.push("</ul>");
    return out.join("");
  }

  function renderUpdatesModal() {
    const body = $("updates-body");
    const sub = $("updates-subtitle");
    const checkBtn = $("updates-check-btn");
    if (!body) return;
    const curVer = BOOT.version || "1.0.0";
    const platLabel = BOOT.platformPackage?.label || (IS_NATIVE_SHELL ? BOOT.platform : "Web App");
    if (sub) sub.textContent = `Installed: PeriLens v${curVer} · ${platLabel}`;
    if (checkBtn) {
      checkBtn.disabled = updateState.checking || updateState.installing;
      checkBtn.textContent = updateState.checking ? "Checking…" : "Check Now";
    }

    const r = updateState.result;
    const ir = updateState.installResult;
    let html = "";

    if (updateState.checking) {
      html += `<div class="update-banner"><span>Checking GitHub Releases for newer versions…</span></div>`;
    } else if (!r) {
      html += `<div class="update-banner"><span>Click <strong>Check Now</strong> to check GitHub Releases for updates and release notes.</span></div>`;
    } else if (!r.ok) {
      html += `<div class="update-banner is-error"><span>${esc(r.error || "Update check failed.")}</span></div>`;
    } else if (r.updateAvailable) {
      const pub = r.publishedAt ? ` · ${r.publishedAt.slice(0, 10)}` : "";
      html += `<div class="update-banner has-update"><div><strong>Update available: PeriLens v${esc(r.latestVersion)}</strong><div style="font-size:11px;color:var(--muted)">Installed v${esc(curVer)}${esc(pub)}</div></div></div>`;
      html += `<div class="update-notes">${formatReleaseNotesHtml(r.notes)}</div>`;
      html += `<div class="update-actions">`;
      if (IS_NATIVE_SHELL && r.asset) {
        const sz = fmtBytes(r.asset.size);
        const shaNote = r.asset.sha256 ? " (SHA-256 verified)" : "";
        html += `<button type="button" id="upd-install-btn" class="btn small active-flt" ${updateState.installing ? "disabled" : ""}>${updateState.installing ? "Downloading…" : `⤓ Download & Install ${esc(r.platform?.label || r.asset.name)}${sz ? ` · ${sz}` : ""}`}</button>`;
        if (shaNote) html += `<span style="font-size:11px;color:var(--muted)">✓ SHA-256 verified</span>`;
      }
      html += `<button type="button" id="upd-open-release-btn" class="btn small">Release Page ↗</button>`;
      if (state.skippedVersion !== r.latestVersion) {
        html += `<button type="button" id="upd-skip-btn" class="btn small">Skip v${esc(r.latestVersion)}</button>`;
      }
      html += `</div>`;
    } else {
      html += `<div class="update-banner"><div><strong>You're up to date!</strong><div style="font-size:11px;color:var(--muted)">PeriLens v${esc(curVer)} is the latest release (v${esc(r.latestVersion)}).</div></div></div>`;
      if (r.notes) html += `<div class="update-notes">${formatReleaseNotesHtml(r.notes)}</div>`;
    }

    if (ir) {
      if (ir.ok) {
        const verTag = ir.sha256Verified ? " (SHA-256 verified)" : "";
        html += `<div class="update-banner has-update"><div><strong>Downloaded ${esc(ir.filename)}</strong>${esc(verTag)}<div style="font-size:11px;color:var(--muted)">Saved to ${esc(ir.path)}${ir.launched ? " · Opened with system installer." : ""}</div></div></div>`;
        if (ir.installCmd) {
          html += `<div class="update-cmd-box"><code>${esc(ir.installCmd)}</code><button type="button" id="upd-copy-cmd-btn" class="btn small">Copy</button></div>`;
        }
      } else {
        html += `<div class="update-banner is-error"><span>${esc(ir.error || "Download failed.")}</span></div>`;
      }
    }

    html += `<div class="update-footer">`;
    if (IS_NATIVE_SHELL) {
      html += `<label class="chk-label"><input type="checkbox" id="upd-auto-chk" ${state.autoCheckUpdates ? "checked" : ""} /><span>Auto-check on startup (daily)</span></label>`;
    } else {
      html += `<span>Web App · Always latest build</span>`;
    }
    html += `<div style="display:flex;gap:8px"><button type="button" id="upd-changelog-btn" class="btn small">Changelog ↗</button><button type="button" id="upd-issue-btn" class="btn small">Report Issue ↗</button></div>`;
    html += `</div>`;

    body.innerHTML = html;

    $("upd-install-btn")?.addEventListener("click", () => {
      if (!r?.asset || updateState.installing) return;
      updateState.installing = true;
      updateState.installResult = null;
      renderUpdatesModal();
      postNative(
        "install_update",
        { url: r.asset.url, filename: r.asset.name, sha256: r.asset.sha256 || "" },
        (fn) => fn(r.asset.url, r.asset.name, r.asset.sha256 || ""),
        () => nativeOpenUrl(r.asset.url)
      );
    });
    $("upd-open-release-btn")?.addEventListener("click", () => nativeOpenUrl(r?.releaseUrl || "https://github.com/SWeav02/perilens/releases/latest"));
    $("upd-skip-btn")?.addEventListener("click", () => {
      if (!r?.latestVersion) return;
      state.skippedVersion = r.latestVersion;
      $("updates-dot")?.classList.add("hidden");
      persistSettings();
      renderUpdatesModal();
      setStatus(`Skipped update notification for v${r.latestVersion}.`);
    });
    $("upd-copy-cmd-btn")?.addEventListener("click", () => {
      if (ir?.installCmd) nativeCopy(ir.installCmd, "Copied install command to clipboard.");
    });
    $("upd-auto-chk")?.addEventListener("change", (ev) => {
      state.autoCheckUpdates = ev.target.checked;
      persistSettings();
    });
    $("upd-changelog-btn")?.addEventListener("click", () => nativeOpenUrl("https://github.com/SWeav02/perilens/blob/main/CHANGELOG.md"));
    $("upd-issue-btn")?.addEventListener("click", () => nativeOpenUrl("https://github.com/SWeav02/perilens/issues/new/choose"));
  }

  function handleUpdateResult(res, manual = false) {
    updateState.checking = false;
    updateState.result = res;
    if (res?.ok) {
      state.lastUpdateCheck = Date.now();
      persistSettings();
      const showDot = Boolean(res.updateAvailable && res.latestVersion !== state.skippedVersion);
      $("updates-dot")?.classList.toggle("hidden", !showDot);
      if (showDot && !manual) {
        setStatus(`Update available: PeriLens v${res.latestVersion} — click v${BOOT.version || "1.0.0"} to view release notes.`);
      }
    }
    if (!$("updates-modal")?.classList.contains("hidden")) renderUpdatesModal();
  }

  window.__perilensUpdateResult = (res) => handleUpdateResult(res, false);
  window.__perilensInstallResult = (res) => {
    updateState.installing = false;
    updateState.installResult = res;
    renderUpdatesModal();
    if (res?.ok) setStatus(`Downloaded ${res.filename} to ${res.path}`);
  };

  function compareSemver(a, b) {
    const pa = String(a || "").replace(/^v/i, "").split("-")[0].split(".").map((n) => parseInt(n, 10) || 0);
    const pb = String(b || "").replace(/^v/i, "").split("-")[0].split(".").map((n) => parseInt(n, 10) || 0);
    const len = Math.max(pa.length, pb.length);
    for (let i = 0; i < len; i++) {
      if ((pa[i] || 0) !== (pb[i] || 0)) return (pa[i] || 0) - (pb[i] || 0);
    }
    return 0;
  }

  function triggerUpdateCheck(manual = false) {
    if (updateState.checking) return;
    updateState.checking = true;
    if (manual) renderUpdatesModal();
    const handled = postNative(
      "check_updates",
      {},
      (fn) => fn(),
      () => {
        fetch("https://api.github.com/repos/SWeav02/perilens/releases/latest", { headers: { Accept: "application/vnd.github+json" } })
          .then((resp) => { if (!resp.ok) throw new Error(`HTTP ${resp.status}`); return resp.json(); })
          .then((data) => {
            const latest = String(data.tag_name || "").replace(/^v/i, "");
            handleUpdateResult({
              ok: true,
              currentVersion: BOOT.version || "1.0.0",
              latestVersion: latest,
              updateAvailable: compareSemver(latest, BOOT.version || "1.0.0") > 0,
              publishedAt: data.published_at || "",
              releaseUrl: data.html_url || "https://github.com/SWeav02/perilens/releases/latest",
              notes: String(data.body || "").slice(0, 1800),
              platform: { label: "Web App" },
              asset: null,
            }, manual);
          })
          .catch((err) => handleUpdateResult({ ok: false, error: `Unable to check for updates (${err.message || err})` }, manual));
      }
    );
    if (handled && manual) renderUpdatesModal();
  }

  $("updates-btn")?.addEventListener("click", () => {
    closeAllPopovers();
    $("updates-modal").classList.remove("hidden");
    renderUpdatesModal();
    if (!updateState.result && !updateState.checking) triggerUpdateCheck(true);
  });
  $("updates-check-btn")?.addEventListener("click", () => triggerUpdateCheck(true));

  $("shortcuts-btn")?.addEventListener("click", openShortcutsModal);
  $("status-shortcuts-btn")?.addEventListener("click", openShortcutsModal);
  const resetShortcuts = () => {
    state.shortcuts = { ...DEFAULT_SHORTCUTS };
    recordingShortcutId = null;
    syncShortcutHints();
    renderShortcutsModal();
    persistSettings();
    setStatus("Keyboard shortcuts reset to defaults.");
  };
  $("shortcuts-reset-btn")?.addEventListener("click", resetShortcuts);
  $("shortcuts-pop-reset")?.addEventListener("click", resetShortcuts);

  $("cols-default-btn").addEventListener("click", () => { state.tableCols = []; openColsModal(); renderAllPanes(); persistSettings(); });
  $("sources-btn").addEventListener("click", () => { closeAllPopovers(); renderSourcesModal(); $("sources-modal").classList.remove("hidden"); });
  $("copy-citations-btn").addEventListener("click", () => nativeCopy(REFERENCES.map((r) => `[${r.category}] ${r.citation} (${r.url})`).join("\n"), "Copied all data citations to clipboard."));
  $("request-dataset-btn").addEventListener("click", () => nativeOpenUrl("https://github.com/SWeav02/perilens/issues/new?template=dataset-request.yml"));

  $("repo-btn")?.addEventListener("click", (ev) => {
    if (IS_NATIVE_SHELL) {
      ev.preventDefault();
      nativeOpenUrl($("repo-btn").href);
    }
  });

  $("kofi-btn")?.addEventListener("click", (ev) => {
    if (IS_NATIVE_SHELL) {
      ev.preventDefault();
      nativeOpenUrl($("kofi-btn").href);
    }
  });

  // ---- Modern App Preferences (Font, Safe Scale, Precision, Contrast, Motion, Reset) ----
  const FONT_STACKS = {
    system: '"Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, "Noto Sans", sans-serif',
    sans: '"Inter", "Liberation Sans", "Helvetica Neue", Arial, sans-serif',
    serif: 'Georgia, "Liberation Serif", "Times New Roman", serif',
    mono: '"JetBrains Mono", "Fira Code", "Cascadia Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
  };
  const FONT_SCALES = { compact: 0.88, normal: 1.0, large: 1.15, xlarge: 1.3 };

  function applyPreferences() {
    const root = document.documentElement;
    root.style.setProperty("--ui-font", FONT_STACKS[state.fontFamily] || FONT_STACKS.system);
    root.style.setProperty("--font-scale", String(FONT_SCALES[state.fontScale] || 1.0));
    document.body.dataset.font = state.fontFamily;
    document.body.classList.toggle("high-contrast", Boolean(state.highContrast));
    document.body.classList.toggle("reduced-motion", Boolean(state.reducedMotion));

    if ($("font-family-select")) $("font-family-select").value = state.fontFamily;
    document.querySelectorAll("#font-scale-group .seg-btn").forEach((b) =>
      b.classList.toggle("active", b.dataset.fscale === state.fontScale)
    );
    document.querySelectorAll("#precision-group .seg-btn").forEach((b) =>
      b.classList.toggle("active", b.dataset.prec === state.numPrecision)
    );
    if ($("high-contrast-chk")) $("high-contrast-chk").checked = Boolean(state.highContrast);
    if ($("reduced-motion-chk")) $("reduced-motion-chk").checked = Boolean(state.reducedMotion);
    if ($("prefs-auto-update-chk")) $("prefs-auto-update-chk").checked = Boolean(state.autoCheckUpdates);
    if ($("prefs-auto-update-row")) $("prefs-auto-update-row").classList.toggle("hidden", !IS_NATIVE_SHELL);
  }

  $("font-family-select")?.addEventListener("change", () => {
    state.fontFamily = $("font-family-select").value;
    applyPreferences();
    persistSettings();
  });
  document.querySelectorAll("#font-scale-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.fontScale = b.dataset.fscale;
    applyPreferences();
    persistSettings();
  }));
  document.querySelectorAll("#precision-group .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.numPrecision = b.dataset.prec;
    applyPreferences();
    renderAll();
    persistSettings();
  }));
  $("high-contrast-chk")?.addEventListener("change", () => {
    state.highContrast = $("high-contrast-chk").checked;
    applyPreferences();
    persistSettings();
  });
  $("reduced-motion-chk")?.addEventListener("change", () => {
    state.reducedMotion = $("reduced-motion-chk").checked;
    applyPreferences();
    persistSettings();
  });
  $("prefs-auto-update-chk")?.addEventListener("change", () => {
    state.autoCheckUpdates = $("prefs-auto-update-chk").checked;
    persistSettings();
  });
  $("reset-all-settings-btn")?.addEventListener("click", () => {
    Object.assign(state, {
      property: "electronegativity",
      propParams: {},
      colormap: "viridis",
      reverseCmap: false,
      useColor: true,
      useSize: false,
      sizeShape: "sphere",
      baseColorMode: "series",
      baseColorCustom: "#3b82f6",
      logScale: false,
      colorMin: "",
      colorMax: "",
      scopeMode: "bulk",
      themeMode: "auto",
      tempUnit: "K",
      pressUnit: "GPa",
      energyUnit: "auto",
      distUnit: "auto",
      fontFamily: "system",
      fontScale: "normal",
      numPrecision: "auto",
      highContrast: false,
      reducedMotion: false,
      autoCheckUpdates: true,
      shortcuts: { ...DEFAULT_SHORTCUTS },
    });
    initControls();
    applyPreferences();
    syncShortcutHints();
    applyTheme();
    renderAll();
    persistSettings();
    setStatus("All settings reset to defaults.");
  });

  // Boot!
  initControls();
  applyPreferences();
  syncShortcutHints();
  applyTheme();
  renderAll();

  // Non-blocking background update check (native desktop only, at most once every 24h)
  if (IS_NATIVE_SHELL && state.autoCheckUpdates && (Date.now() - state.lastUpdateCheck > 86400000)) {
    setTimeout(() => triggerUpdateCheck(false), 2500);
  }
})();
