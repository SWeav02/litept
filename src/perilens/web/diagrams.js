/* Pure-SVG Elemental Thermodynamics & Analytical Diagrams Engine for PeriLens */
window.PeriLensDiagrams = (() => {
  "use strict";

  const PALETTE = ["#3B82F6", "#F59E0B", "#10B981", "#EF4444", "#A855F7", "#06B6D4"];
  const R_GAS = 8.314462618; // J/(mol·K)

  // Curated Elemental Pourbaix (E-pH) Domains at 298 K, [M^n+] = 10^-6 M (Pourbaix 1974)
  // Each polygon: { state: "immune"|"corrode"|"passivate", label, pts: [[pH, E], ...] }
  const POURBAIX_DB = {
    Fe: [
      { state: "immune", label: "Fe (immune)", pts: [[0, -2], [14, -2], [14, -1.06], [9.5, -0.78], [0, -0.62]] },
      { state: "corrode", label: "Fe²⁺", pts: [[0, -0.62], [9.5, -0.78], [9.5, -0.1], [6.5, 0.2], [2, 0.77], [0, 0.77]] },
      { state: "corrode", label: "Fe³⁺", pts: [[0, 0.77], [2, 0.77], [2, 2], [0, 2]] },
      { state: "passivate", label: "Fe₂O₃ / Fe₃O₄", pts: [[2, 0.77], [6.5, 0.2], [9.5, -0.1], [9.5, -0.78], [13, -0.95], [13, 2], [2, 2]] },
      { state: "corrode", label: "HFeO₂⁻", pts: [[13, -0.95], [14, -1.06], [14, -0.5], [13, -0.5]] },
      { state: "passivate", label: "Fe₂O₃", pts: [[13, -0.5], [14, -0.5], [14, 2], [13, 2]] },
    ],
    Cu: [
      { state: "immune", label: "Cu (immune)", pts: [[0, -2], [14, -2], [14, -0.35], [6, 0.12], [0, 0.16]] },
      { state: "corrode", label: "Cu²⁺", pts: [[0, 0.16], [6, 0.12], [6, 2], [0, 2]] },
      { state: "passivate", label: "Cu₂O / CuO", pts: [[6, 0.12], [12.5, -0.26], [12.5, 2], [6, 2]] },
      { state: "corrode", label: "CuO₂²⁻", pts: [[12.5, -0.26], [14, -0.35], [14, 2], [12.5, 2]] },
    ],
    Zn: [
      { state: "immune", label: "Zn (immune)", pts: [[0, -2], [14, -2], [14, -1.35], [8.5, -0.94], [0, -0.94]] },
      { state: "corrode", label: "Zn²⁺", pts: [[0, -0.94], [8.5, -0.94], [8.5, 2], [0, 2]] },
      { state: "passivate", label: "Zn(OH)₂ / ZnO", pts: [[8.5, -0.94], [11.5, -1.15], [11.5, 2], [8.5, 2]] },
      { state: "corrode", label: "ZnO₂²⁻", pts: [[11.5, -1.15], [14, -1.35], [14, 2], [11.5, 2]] },
    ],
    Al: [
      { state: "immune", label: "Al (immune)", pts: [[0, -2], [14, -2], [14, -2.0], [14, -1.9], [0, -1.78]] },
      { state: "corrode", label: "Al³⁺", pts: [[0, -1.78], [4.0, -1.78], [4.0, 2], [0, 2]] },
      { state: "passivate", label: "Al₂O₃·3H₂O", pts: [[4.0, -1.78], [8.6, -1.92], [8.6, 2], [4.0, 2]] },
      { state: "corrode", label: "AlO₂⁻", pts: [[8.6, -1.92], [14, -2.0], [14, 2], [8.6, 2]] },
    ],
    Cr: [
      { state: "immune", label: "Cr (immune)", pts: [[0, -2], [14, -2], [14, -1.45], [5.5, -0.95], [0, -0.95]] },
      { state: "corrode", label: "Cr²⁺ / Cr³⁺", pts: [[0, -0.95], [4.5, -0.95], [4.5, 1.05], [0, 1.33]] },
      { state: "passivate", label: "Cr₂O₃ / Cr(OH)₃", pts: [[4.5, -0.95], [12.5, -1.36], [12.5, 0.15], [4.5, 1.05]] },
      { state: "corrode", label: "Cr₂O₇²⁻ / CrO₄²⁻", pts: [[0, 1.33], [4.5, 1.05], [12.5, 0.15], [14, 0.0], [14, 2], [0, 2]] },
      { state: "corrode", label: "CrO₂⁻", pts: [[12.5, -1.36], [14, -1.45], [14, 0.0], [12.5, 0.15]] },
    ],
    Ni: [
      { state: "immune", label: "Ni (immune)", pts: [[0, -2], [14, -2], [14, -0.75], [8.5, -0.43], [0, -0.43]] },
      { state: "corrode", label: "Ni²⁺", pts: [[0, -0.43], [8.5, -0.43], [8.5, 1.35], [0, 1.8]] },
      { state: "passivate", label: "Ni(OH)₂ / NiOOH", pts: [[8.5, -0.43], [14, -0.75], [14, 2], [8.5, 2], [0, 2], [0, 1.8], [8.5, 1.35]] },
    ],
    Ti: [
      { state: "immune", label: "Ti (immune)", pts: [[0, -2], [14, -2], [14, -1.85], [0, -1.65]] },
      { state: "corrode", label: "Ti²⁺ / Ti³⁺", pts: [[0, -1.65], [1.6, -1.65], [1.6, -0.3], [0, 0.1]] },
      { state: "passivate", label: "TiO₂ (very stable)", pts: [[0, 0.1], [1.6, -0.3], [1.6, -1.65], [14, -1.85], [14, 2], [0, 2]] },
    ],
    Au: [
      { state: "immune", label: "Au (immune across pH)", pts: [[0, -2], [14, -2], [14, 0.65], [0, 1.45]] },
      { state: "passivate", label: "Au(OH)₃", pts: [[0, 1.45], [14, 0.65], [14, 2], [0, 2]] },
    ],
    Pt: [
      { state: "immune", label: "Pt (immune)", pts: [[0, -2], [14, -2], [14, 0.15], [0, 0.98]] },
      { state: "passivate", label: "PtO / PtO₂", pts: [[0, 0.98], [14, 0.15], [14, 2], [0, 2]] },
    ],
    Ag: [
      { state: "immune", label: "Ag (immune)", pts: [[0, -2], [14, -2], [14, 0.34], [10.5, 0.44], [0, 0.44]] },
      { state: "corrode", label: "Ag⁺", pts: [[0, 0.44], [10.5, 0.44], [10.5, 2], [0, 2]] },
      { state: "passivate", label: "Ag₂O / AgO", pts: [[10.5, 0.44], [14, 0.34], [14, 2], [10.5, 2]] },
    ],
    Pb: [
      { state: "immune", label: "Pb (immune)", pts: [[0, -2], [14, -2], [14, -0.62], [8, -0.30], [0, -0.30]] },
      { state: "corrode", label: "Pb²⁺", pts: [[0, -0.30], [8, -0.30], [8, 0.85], [0, 1.45]] },
      { state: "passivate", label: "PbO / PbO₂", pts: [[8, -0.30], [11.5, -0.48], [11.5, 0.65], [14, 0.50], [14, 2], [0, 2], [0, 1.45], [8, 0.85]] },
      { state: "corrode", label: "HPbO₂⁻", pts: [[11.5, -0.48], [14, -0.62], [14, 0.50], [11.5, 0.65]] },
    ],
    Sn: [
      { state: "immune", label: "Sn (immune)", pts: [[0, -2], [14, -2], [14, -0.95], [2, -0.31], [0, -0.31]] },
      { state: "corrode", label: "Sn²⁺", pts: [[0, -0.31], [2, -0.31], [2, 0.15], [0, 0.15]] },
      { state: "passivate", label: "SnO₂", pts: [[0, 0.15], [2, 0.15], [2, -0.31], [11, -0.78], [11, 2], [0, 2]] },
      { state: "corrode", label: "SnO₃²⁻", pts: [[11, -0.78], [14, -0.95], [14, 2], [11, 2]] },
    ],
    Mg: [
      { state: "immune", label: "Mg", pts: [[0, -2], [14, -2], [14, -1.95], [0, -1.95]] },
      { state: "corrode", label: "Mg²⁺ (corrodes)", pts: [[0, -1.95], [11.2, -1.95], [11.2, 2], [0, 2]] },
      { state: "passivate", label: "Mg(OH)₂", pts: [[11.2, -1.95], [14, -1.95], [14, 2], [11.2, 2]] },
    ],
    Co: [
      { state: "immune", label: "Co (immune)", pts: [[0, -2], [14, -2], [14, -0.78], [8.8, -0.45], [0, -0.45]] },
      { state: "corrode", label: "Co²⁺", pts: [[0, -0.45], [8.8, -0.45], [8.8, 1.15], [0, 1.75]] },
      { state: "passivate", label: "Co(OH)₂ / Co₃O₄", pts: [[8.8, -0.45], [14, -0.78], [14, 2], [0, 2], [0, 1.75], [8.8, 1.15]] },
    ],
    Mn: [
      { state: "immune", label: "Mn (immune)", pts: [[0, -2], [14, -2], [14, -1.55], [9, -1.35], [0, -1.35]] },
      { state: "corrode", label: "Mn²⁺", pts: [[0, -1.35], [9, -1.35], [9, 0.25], [0, 1.25]] },
      { state: "passivate", label: "Mn(OH)₂ / MnO₂", pts: [[9, -1.35], [14, -1.55], [14, 0.55], [0, 1.55], [0, 1.25], [9, 0.25]] },
      { state: "corrode", label: "MnO₄⁻", pts: [[0, 1.55], [14, 0.55], [14, 2], [0, 2]] },
    ],
    W: [
      { state: "immune", label: "W (immune)", pts: [[0, -2], [14, -2], [14, -1.05], [0, -0.12]] },
      { state: "passivate", label: "WO₃", pts: [[0, -0.12], [4.5, -0.38], [4.5, 2], [0, 2]] },
      { state: "corrode", label: "WO₄²⁻", pts: [[4.5, -0.38], [14, -1.05], [14, 2], [4.5, 2]] },
    ],
    Mo: [
      { state: "immune", label: "Mo (immune)", pts: [[0, -2], [14, -2], [14, -1.05], [0, -0.20]] },
      { state: "passivate", label: "MoO₂ / MoO₃", pts: [[0, -0.20], [5.0, -0.45], [5.0, 2], [0, 2]] },
      { state: "corrode", label: "MoO₄²⁻", pts: [[5.0, -0.45], [14, -1.05], [14, 2], [5.0, 2]] },
    ],
    Zr: [
      { state: "immune", label: "Zr", pts: [[0, -2], [14, -2], [14, -1.90], [0, -1.55]] },
      { state: "passivate", label: "ZrO₂ (passive)", pts: [[0, -1.55], [14, -1.90], [14, 2], [0, 2]] },
    ],
    Si: [
      { state: "immune", label: "Si", pts: [[0, -2], [14, -2], [14, -1.75], [0, -0.90]] },
      { state: "passivate", label: "SiO₂", pts: [[0, -0.90], [11.5, -1.60], [11.5, 2], [0, 2]] },
      { state: "corrode", label: "HSiO₃⁻ / SiO₃²⁻", pts: [[11.5, -1.60], [14, -1.75], [14, 2], [11.5, 2]] },
    ],
    Li: [
      { state: "corrode", label: "Li⁺ (corrodes across pH)", pts: [[0, -2], [14, -2], [14, 2], [0, 2]] },
    ],
    Na: [
      { state: "corrode", label: "Na⁺ (corrodes across pH)", pts: [[0, -2], [14, -2], [14, 2], [0, 2]] },
    ],
    K: [
      { state: "corrode", label: "K⁺ (corrodes across pH)", pts: [[0, -2], [14, -2], [14, 2], [0, 2]] },
    ],
    Be: [
      { state: "immune", label: "Be", pts: [[0, -2], [14, -2], [14, -1.96], [0, -1.96]] },
      { state: "corrode", label: "Be²⁺", pts: [[0, -1.96], [5.8, -1.96], [5.8, 2], [0, 2]] },
      { state: "passivate", label: "Be(OH)₂ / BeO", pts: [[5.8, -1.96], [12.5, -1.96], [12.5, 2], [5.8, 2]] },
      { state: "corrode", label: "BeO₂²⁻", pts: [[12.5, -1.96], [14, -1.96], [14, 2], [12.5, 2]] },
    ],
    Ca: [
      { state: "corrode", label: "Ca²⁺", pts: [[0, -2], [12.8, -2], [12.8, 2], [0, 2]] },
      { state: "passivate", label: "Ca(OH)₂", pts: [[12.8, -2], [14, -2], [14, 2], [12.8, 2]] },
    ],
    Sr: [
      { state: "corrode", label: "Sr²⁺", pts: [[0, -2], [13.2, -2], [13.2, 2], [0, 2]] },
      { state: "passivate", label: "Sr(OH)₂", pts: [[13.2, -2], [14, -2], [14, 2], [13.2, 2]] },
    ],
    Ba: [
      { state: "corrode", label: "Ba²⁺", pts: [[0, -2], [13.6, -2], [13.6, 2], [0, 2]] },
      { state: "passivate", label: "Ba(OH)₂", pts: [[13.6, -2], [14, -2], [14, 2], [13.6, 2]] },
    ],
    Sc: [
      { state: "corrode", label: "Sc³⁺", pts: [[0, -2], [6.5, -2], [6.5, 2], [0, 2]] },
      { state: "passivate", label: "Sc(OH)₃", pts: [[6.5, -2], [14, -2], [14, 2], [6.5, 2]] },
    ],
    V: [
      { state: "immune", label: "V (immune)", pts: [[0, -2], [14, -2], [14, -1.55], [4.5, -1.35], [0, -1.35]] },
      { state: "corrode", label: "V²⁺ / V³⁺ / VO²⁺", pts: [[0, -1.35], [4.5, -1.35], [4.5, 0.45], [0, 0.95]] },
      { state: "passivate", label: "V₂O₃ / VO₂", pts: [[4.5, -1.35], [10.5, -1.48], [10.5, 0.15], [4.5, 0.45]] },
      { state: "corrode", label: "VO₂⁺ / H₂VO₄⁻ / VO₄³⁻", pts: [[0, 0.95], [4.5, 0.45], [10.5, 0.15], [14, -0.25], [14, 2], [0, 2]] },
      { state: "passivate", label: "V₂O₃", pts: [[10.5, -1.48], [14, -1.55], [14, -0.25], [10.5, 0.15]] },
    ],
    Y: [
      { state: "corrode", label: "Y³⁺", pts: [[0, -2], [7.8, -2], [7.8, 2], [0, 2]] },
      { state: "passivate", label: "Y(OH)₃", pts: [[7.8, -2], [14, -2], [14, 2], [7.8, 2]] },
    ],
    Nb: [
      { state: "immune", label: "Nb (immune)", pts: [[0, -2], [14, -2], [14, -1.50], [0, -0.65]] },
      { state: "passivate", label: "Nb₂O₅ (very stable)", pts: [[0, -0.65], [14, -1.50], [14, 2], [0, 2]] },
    ],
    Ru: [
      { state: "immune", label: "Ru (immune)", pts: [[0, -2], [14, -2], [14, -0.15], [0, 0.68]] },
      { state: "passivate", label: "RuO₂", pts: [[0, 0.68], [14, -0.15], [14, 0.55], [0, 1.38]] },
      { state: "corrode", label: "RuO₄ / RuO₄²⁻", pts: [[0, 1.38], [14, 0.55], [14, 2], [0, 2]] },
    ],
    Rh: [
      { state: "immune", label: "Rh (immune)", pts: [[0, -2], [14, -2], [14, 0.0], [4, 0.60], [0, 0.62]] },
      { state: "corrode", label: "Rh³⁺", pts: [[0, 0.62], [4, 0.60], [4, 1.45], [0, 1.65]] },
      { state: "passivate", label: "Rh₂O₃ / RhO₂", pts: [[0, 1.65], [4, 1.45], [4, 0.60], [14, 0.0], [14, 2], [0, 2]] },
    ],
    Pd: [
      { state: "immune", label: "Pd (immune)", pts: [[0, -2], [14, -2], [14, 0.08], [2, 0.80], [0, 0.80]] },
      { state: "corrode", label: "Pd²⁺", pts: [[0, 0.80], [2, 0.80], [2, 1.35], [0, 1.48]] },
      { state: "passivate", label: "PdO / PdO₂", pts: [[0, 1.48], [2, 1.35], [2, 0.80], [14, 0.08], [14, 2], [0, 2]] },
    ],
    Cd: [
      { state: "immune", label: "Cd (immune)", pts: [[0, -2], [14, -2], [14, -0.82], [9.5, -0.58], [0, -0.58]] },
      { state: "corrode", label: "Cd²⁺", pts: [[0, -0.58], [9.5, -0.58], [9.5, 2], [0, 2]] },
      { state: "passivate", label: "Cd(OH)₂", pts: [[9.5, -0.58], [13.5, -0.80], [13.5, 2], [9.5, 2]] },
      { state: "corrode", label: "HCdO₂⁻", pts: [[13.5, -0.80], [14, -0.82], [14, 2], [13.5, 2]] },
    ],
    Hf: [
      { state: "immune", label: "Hf", pts: [[0, -2], [14, -2], [14, -1.92], [0, -1.62]] },
      { state: "passivate", label: "HfO₂ (very stable)", pts: [[0, -1.62], [14, -1.92], [14, 2], [0, 2]] },
    ],
    Ta: [
      { state: "immune", label: "Ta (immune)", pts: [[0, -2], [14, -2], [14, -1.62], [0, -0.80]] },
      { state: "passivate", label: "Ta₂O₅ (inert)", pts: [[0, -0.80], [14, -1.62], [14, 2], [0, 2]] },
    ],
    Re: [
      { state: "immune", label: "Re (immune)", pts: [[0, -2], [14, -2], [14, -0.60], [0, 0.25]] },
      { state: "passivate", label: "ReO₂", pts: [[0, 0.25], [14, -0.60], [14, -0.35], [0, 0.50]] },
      { state: "corrode", label: "ReO₄⁻", pts: [[0, 0.50], [14, -0.35], [14, 2], [0, 2]] },
    ],
    Os: [
      { state: "immune", label: "Os (immune)", pts: [[0, -2], [14, -2], [14, -0.15], [0, 0.68]] },
      { state: "passivate", label: "OsO₂", pts: [[0, 0.68], [14, -0.15], [14, 0.15], [0, 0.98]] },
      { state: "corrode", label: "OsO₄ / HOsO₅⁻", pts: [[0, 0.98], [14, 0.15], [14, 2], [0, 2]] },
    ],
    Ir: [
      { state: "immune", label: "Ir (immune)", pts: [[0, -2], [14, -2], [14, 0.10], [0, 0.92]] },
      { state: "passivate", label: "Ir₂O₃ / IrO₂", pts: [[0, 0.92], [14, 0.10], [14, 1.35], [0, 2]] },
      { state: "corrode", label: "IrO₄²⁻", pts: [[0, 2], [14, 1.35], [14, 2]] },
    ],
    Hg: [
      { state: "immune", label: "Hg (immune)", pts: [[0, -2], [14, -2], [14, 0.10], [3.5, 0.72], [0, 0.62]] },
      { state: "corrode", label: "Hg₂²⁺ / Hg²⁺", pts: [[0, 0.62], [3.5, 0.72], [3.5, 2], [0, 2]] },
      { state: "passivate", label: "HgO", pts: [[3.5, 0.72], [14, 0.10], [14, 2], [3.5, 2]] },
    ],
    B: [
      { state: "immune", label: "B", pts: [[0, -2], [14, -2], [14, -1.72], [0, -0.89]] },
      { state: "corrode", label: "H₃BO₃ / B(OH)₄⁻", pts: [[0, -0.89], [14, -1.72], [14, 2], [0, 2]] },
    ],
    Ga: [
      { state: "immune", label: "Ga (immune)", pts: [[0, -2], [14, -2], [14, -1.42], [3.2, -0.68], [0, -0.68]] },
      { state: "corrode", label: "Ga³⁺", pts: [[0, -0.68], [3.2, -0.68], [3.2, 2], [0, 2]] },
      { state: "passivate", label: "Ga₂O₃ / Ga(OH)₃", pts: [[3.2, -0.68], [9.8, -1.05], [9.8, 2], [3.2, 2]] },
      { state: "corrode", label: "GaO₂⁻", pts: [[9.8, -1.05], [14, -1.42], [14, 2], [9.8, 2]] },
    ],
    Ge: [
      { state: "immune", label: "Ge (immune)", pts: [[0, -2], [14, -2], [14, -1.10], [0, -0.15]] },
      { state: "passivate", label: "GeO₂", pts: [[0, -0.15], [9.0, -0.68], [9.0, 2], [0, 2]] },
      { state: "corrode", label: "HGeO₃⁻ / GeO₃²⁻", pts: [[9.0, -0.68], [14, -1.10], [14, 2], [9.0, 2]] },
    ],
    As: [
      { state: "corrode", label: "AsH₃ (gas)", pts: [[0, -2], [14, -2], [14, -1.42], [0, -0.60]] },
      { state: "immune", label: "As", pts: [[0, -0.60], [14, -1.42], [14, -0.78], [0, 0.15]] },
      { state: "corrode", label: "H₃AsO₃ / H₃AsO₄ / AsO₄³⁻", pts: [[0, 0.15], [14, -0.78], [14, 2], [0, 2]] },
    ],
    In: [
      { state: "immune", label: "In (immune)", pts: [[0, -2], [14, -2], [14, -1.05], [4.2, -0.45], [0, -0.45]] },
      { state: "corrode", label: "In³⁺", pts: [[0, -0.45], [4.2, -0.45], [4.2, 2], [0, 2]] },
      { state: "passivate", label: "In₂O₃ / In(OH)₃", pts: [[4.2, -0.45], [12.8, -0.96], [12.8, 2], [4.2, 2]] },
      { state: "corrode", label: "InO₂⁻", pts: [[12.8, -0.96], [14, -1.05], [14, 2], [12.8, 2]] },
    ],
    Sb: [
      { state: "corrode", label: "SbH₃", pts: [[0, -2], [14, -2], [14, -1.35], [0, -0.52]] },
      { state: "immune", label: "Sb (immune)", pts: [[0, -0.52], [14, -1.35], [14, -0.72], [0, 0.15]] },
      { state: "passivate", label: "Sb₂O₃ / Sb₂O₅", pts: [[0, 0.15], [10.5, -0.48], [10.5, 2], [0, 2]] },
      { state: "corrode", label: "SbO₂⁻ / SbO₃⁻", pts: [[10.5, -0.48], [14, -0.72], [14, 2], [10.5, 2]] },
    ],
    Tl: [
      { state: "immune", label: "Tl (immune)", pts: [[0, -2], [14, -2], [14, -0.68], [0, -0.68]] },
      { state: "corrode", label: "Tl⁺ / Tl³⁺", pts: [[0, -0.68], [14, -0.68], [14, 0.15], [2.5, 1.15], [0, 1.25]] },
      { state: "passivate", label: "Tl₂O₃", pts: [[0, 1.25], [2.5, 1.15], [14, 0.15], [14, 2], [0, 2]] },
    ],
    Bi: [
      { state: "immune", label: "Bi (immune)", pts: [[0, -2], [14, -2], [14, -0.48], [1.5, 0.28], [0, 0.22]] },
      { state: "corrode", label: "Bi³⁺ / BiO⁺", pts: [[0, 0.22], [1.5, 0.28], [1.5, 1.60], [0, 1.70]] },
      { state: "passivate", label: "Bi₂O₃ / Bi₂O₅", pts: [[0, 1.70], [1.5, 1.60], [1.5, 0.28], [14, -0.48], [14, 2], [0, 2]] },
    ],
    Se: [
      { state: "corrode", label: "H₂Se / HSe⁻ / Se²⁻", pts: [[0, -2], [14, -2], [14, -0.92], [3.8, -0.58], [0, -0.35]] },
      { state: "immune", label: "Se (solid)", pts: [[0, -0.35], [3.8, -0.58], [14, -0.92], [14, -0.25], [0, 0.65]] },
      { state: "corrode", label: "H₂SeO₃ / SeO₃²⁻ / SeO₄²⁻", pts: [[0, 0.65], [14, -0.25], [14, 2], [0, 2]] },
    ],
    Te: [
      { state: "corrode", label: "H₂Te / HTe⁻ / Te²⁻", pts: [[0, -2], [14, -2], [14, -1.14], [2.6, -0.78], [0, -0.62]] },
      { state: "immune", label: "Te (solid)", pts: [[0, -0.62], [2.6, -0.78], [14, -1.14], [14, -0.38], [0, 0.45]] },
      { state: "passivate", label: "TeO₂", pts: [[2.0, 0.34], [9.5, -0.10], [9.5, 0.55], [2.0, 1.00]] },
      { state: "corrode", label: "TeO₃²⁻ / H₂TeO₄", pts: [[0, 0.45], [2.0, 0.34], [2.0, 1.00], [9.5, 0.55], [9.5, -0.10], [14, -0.38], [14, 2], [0, 2]] },
    ],
    C: [
      { state: "corrode", label: "CH₄", pts: [[0, -2], [14, -2], [14, -0.70], [0, 0.13]] },
      { state: "immune", label: "C (graphite)", pts: [[0, 0.13], [14, -0.70], [14, -0.62], [0, 0.21]] },
      { state: "corrode", label: "CO₂ / HCO₃⁻ / CO₃²⁻", pts: [[0, 0.21], [14, -0.62], [14, 2], [0, 2]] },
    ],
    N: [
      { state: "corrode", label: "NH₄⁺ / NH₃", pts: [[0, -2], [14, -2], [14, -0.72], [9.2, -0.35], [0, 0.27]] },
      { state: "immune", label: "N₂ (gas)", pts: [[0, 0.27], [9.2, -0.35], [14, -0.72], [14, 0.42], [0, 1.25]] },
      { state: "corrode", label: "NO₂⁻ / NO₃⁻", pts: [[0, 1.25], [14, 0.42], [14, 2], [0, 2]] },
    ],
    P: [
      { state: "corrode", label: "PH₃", pts: [[0, -2], [14, -2], [14, -1.00], [0, -0.18]] },
      { state: "corrode", label: "H₃PO₄ / H₂PO₄⁻ / HPO₄²⁻ / PO₄³⁻", pts: [[0, -0.18], [14, -1.00], [14, 2], [0, 2]] },
    ],
    S: [
      { state: "corrode", label: "H₂S / HS⁻ / S²⁻", pts: [[0, -2], [14, -2], [14, -0.65], [7.0, -0.25], [0, 0.14]] },
      { state: "immune", label: "S (elemental)", pts: [[0, 0.14], [7.0, -0.25], [7.0, -0.08], [0, 0.35]] },
      { state: "corrode", label: "HSO₄⁻ / SO₄²⁻", pts: [[0, 0.35], [7.0, -0.08], [7.0, -0.25], [14, -0.65], [14, 2], [0, 2]] },
    ],
    Cl: [
      { state: "corrode", label: "Cl⁻", pts: [[0, -2], [14, -2], [14, 0.88], [7.5, 1.28], [0, 1.36]] },
      { state: "corrode", label: "Cl₂ / HClO / ClO⁻ / ClO₄⁻", pts: [[0, 1.36], [7.5, 1.28], [14, 0.88], [14, 2], [0, 2]] },
    ],
    U: [
      { state: "immune", label: "U", pts: [[0, -2], [14, -2], [14, -1.90], [0, -1.80]] },
      { state: "corrode", label: "U³⁺ / U⁴⁺", pts: [[0, -1.80], [2.5, -1.80], [2.5, 0.10], [0, 0.27]] },
      { state: "passivate", label: "UO₂ / U₃O₈", pts: [[2.5, -1.80], [14, -1.90], [14, -0.20], [5.5, 0.15], [2.5, 0.10]] },
      { state: "corrode", label: "UO₂²⁺ / UO₂(OH)₂", pts: [[0, 0.27], [2.5, 0.10], [5.5, 0.15], [14, -0.20], [14, 2], [0, 2]] },
    ],
  };

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  function fmtAxisVal(v, isLog = false, expDigits = 1) {
    const val = isLog ? Math.pow(10, v) : v;
    if (Math.abs(val) >= 1e4 || (Math.abs(val) > 0 && Math.abs(val) < 0.01)) return val.toExponential(expDigits);
    return Number(val.toPrecision(3)).toString();
  }

  function padRange(minV, maxV, frac = 0.08) {
    let lo = minV, hi = maxV;
    if (lo === hi) { lo -= 1; hi += 1; }
    const pad = (hi - lo) * frac;
    return [lo - pad, hi + pad];
  }

  function applyAxisOverride(autoMin, autoMax, ovMin, ovMax, isLog = false) {
    let lo = autoMin, hi = autoMax;
    const parse = (v) => {
      if (v === "" || v == null) return null;
      const n = Number(v);
      if (Number.isNaN(n) || (isLog && n <= 0)) return null;
      return isLog ? Math.log10(n) : n;
    };
    const pLo = parse(ovMin), pHi = parse(ovMax);
    if (pLo != null) lo = pLo;
    if (pHi != null) hi = pHi;
    if (lo >= hi) hi = lo + (Math.abs(lo) * 0.1 || 1);
    return [lo, hi];
  }

  let clipSeq = 0;

  function svgFrame(w, h, ml, mr, mt, mb, xLabel, yLabel, inner, meta = null, clippedInner = "") {
    const metaAttr = meta ? ` data-plot-meta='${esc(JSON.stringify({ w, h, ml, mr, mt, mb, ...meta }))}'` : "";
    const pw = w - ml - mr, ph = h - mt - mb;
    let clipBlock = "";
    if (clippedInner) {
      const cid = `lpt-clip-${++clipSeq}`;
      clipBlock = `<defs><clipPath id="${cid}"><rect x="${ml}" y="${mt}" width="${pw}" height="${ph}"/></clipPath></defs><g clip-path="url(#${cid})">${clippedInner}</g>`;
    }
    return `<svg viewBox="0 0 ${w} ${h}" class="diag-svg" preserveAspectRatio="xMidYMid meet"${metaAttr}>
      <rect x="${ml}" y="${mt}" width="${pw}" height="${ph}" fill="var(--surface-alt)" stroke="var(--border-strong)" stroke-width="1"/>
      ${inner}
      ${clipBlock}
      <g class="diag-xhair" pointer-events="none"></g>
      <text x="${ml + pw / 2}" y="${h - 6}" text-anchor="middle" fill="var(--text-muted)" font-size="11" font-weight="600">${esc(xLabel)}</text>
      <text x="14" y="${mt + ph / 2}" text-anchor="middle" fill="var(--text-muted)" font-size="11" font-weight="600" transform="rotate(-90 14 ${mt + ph / 2})">${esc(yLabel)}</text>
    </svg>`;
  }

  function ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, fmtX, fmtY, showGrid = true, xTicks = 4, yTicks = 4) {
    const nx = Math.max(2, Math.min(10, Math.round(Number(xTicks) || 4)));
    const ny = Math.max(2, Math.min(10, Math.round(Number(yTicks) || 4)));
    let out = "";
    for (let i = 0; i <= nx; i++) {
      const f = i / nx;
      const x = ml + f * pw;
      if (showGrid) {
        out += `<line x1="${x}" y1="${mt}" x2="${x}" y2="${mt + ph}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      }
      out += `<text x="${x}" y="${mt + ph + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="10">${esc(fmtX(xMin + f * (xMax - xMin)))}</text>`;
    }
    for (let i = 0; i <= ny; i++) {
      const f = i / ny;
      const y = mt + ph - f * ph;
      if (showGrid) {
        out += `<line x1="${ml}" y1="${y}" x2="${ml + pw}" y2="${y}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      }
      out += `<text x="${ml - 6}" y="${y + 3}" text-anchor="end" fill="var(--text-muted)" font-size="10">${esc(fmtY(yMin + f * (yMax - yMin)))}</text>`;
    }
    return out;
  }

  // ---- 1. P-T Phase Diagram (Multi-Element Overlay) ----
  function renderPTPhase(elems, w = 560, h = 250) {
    const pool = elems.filter((e) => e.boiling_point && (e.melting_point || e.triple_point_temperature)).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements with melting &amp; boiling points (e.g. Fe, Cu, Hg, H, N) to plot P–T phase boundaries.</div>`;
    }
    const ml = 54, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const tMax = Math.max(...pool.map((e) => e.critical_temperature || e.boiling_point * 1.45)) * 1.06;
    const tMin = 0;
    const lpMin = -6, lpMax = 4; // log10(P / bar)
    const sx = (t) => ml + ((t - tMin) / (tMax - tMin)) * pw;
    const sy = (lp) => mt + ph - ((Math.max(lpMin, Math.min(lpMax, lp)) - lpMin) / (lpMax - lpMin)) * ph;

    let inner = ticksHtml(ml, mt, pw, ph, tMin, tMax, lpMin, lpMax, (v) => `${Math.round(v)}`, (v) => `10^${Math.round(v)}`);
    // 1 atm reference line
    const y1atm = sy(Math.log10(1.01325));
    inner += `<line x1="${ml}" y1="${y1atm}" x2="${ml + pw}" y2="${y1atm}" stroke="var(--text-muted)" stroke-dasharray="4,4" stroke-width="1"/>`;
    inner += `<text x="${ml + pw - 4}" y="${y1atm - 4}" text-anchor="end" fill="var(--text-muted)" font-size="9.5">1 atm</text>`;

    const legend = [];
    const ANOMALOUS = new Set(["Bi", "Ga", "Ge", "Si", "Sb"]);

    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const tb = e.boiling_point;
      const tm = e.triple_point_temperature || e.melting_point;
      const dhv = (e.evaporation_heat || (0.088 * tb)) * 1000; // Trouton fallback J/mol
      const tc = e.critical_temperature || tb * 1.45;
      const lpc = e.critical_pressure_bar ? Math.log10(e.critical_pressure_bar) : Math.min(3.5, Math.log10(1.01325) + (dhv / (R_GAS * 2.302585)) * (1 / tb - 1 / tc));
      const lpt = e.triple_point_pressure_bar ? Math.log10(e.triple_point_pressure_bar) : Math.max(lpMin, Math.log10(1.01325) + (dhv / (R_GAS * 2.302585)) * (1 / tb - 1 / Math.max(tm, 1)));

      // Liquid-Vapor curve (Clausius-Clapeyron from Tm/Ttp to Tc)
      const lvPts = [];
      for (let i = 0; i <= 24; i++) {
        const t = tm + (i / 24) * (tc - tm);
        const lp = Math.log10(1.01325) + (dhv / (R_GAS * 2.302585)) * (1 / tb - 1 / t);
        if (lp >= lpMin && lp <= lpMax) lvPts.push(`${sx(t).toFixed(1)},${sy(lp).toFixed(1)}`);
      }
      if (lvPts.length > 1) {
        inner += `<polyline points="${lvPts.join(" ")}" fill="none" stroke="${col}" stroke-width="2.2"/>`;
      }
      // Solid-Liquid curve from triple point upward
      const slDt = ANOMALOUS.has(e.symbol) ? -Math.max(15, tm * 0.03) : Math.max(15, tm * 0.04);
      inner += `<line x1="${sx(tm).toFixed(1)}" y1="${sy(lpt).toFixed(1)}" x2="${sx(Math.max(0, tm + slDt)).toFixed(1)}" y2="${sy(lpMax).toFixed(1)}" stroke="${col}" stroke-width="1.8" stroke-dasharray="3,2"/>`;
      // Solid-Vapor sublimation curve below triple point
      const svT0 = Math.max(1, tm * 0.65);
      const svLp0 = Math.max(lpMin, lpt - 2.2);
      inner += `<line x1="${sx(svT0).toFixed(1)}" y1="${sy(svLp0).toFixed(1)}" x2="${sx(tm).toFixed(1)}" y2="${sy(lpt).toFixed(1)}" stroke="${col}" stroke-width="1.5" opacity="0.7"/>`;

      // Markers: Triple point (circle), Normal boiling (diamond), Critical point (square)
      inner += `<circle cx="${sx(tm).toFixed(1)}" cy="${sy(lpt).toFixed(1)}" r="3.5" fill="${col}" stroke="#fff" stroke-width="0.8"><title>${e.symbol} Triple/Melt: ${tm} K</title></circle>`;
      inner += `<circle cx="${sx(tb).toFixed(1)}" cy="${y1atm.toFixed(1)}" r="3.2" fill="var(--surface)" stroke="${col}" stroke-width="1.8"><title>${e.symbol} Boiling (1 atm): ${tb} K</title></circle>`;
      inner += `<rect x="${(sx(tc) - 3).toFixed(1)}" y="${(sy(lpc) - 3).toFixed(1)}" width="6" height="6" fill="${col}" stroke="#fff" stroke-width="0.8"><title>${e.symbol} Critical: ${Math.round(tc)} K</title></rect>`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol} (Tm ${Math.round(tm)}K, Tb ${Math.round(tb)}K)</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "Temperature (K)", "log₁₀ P (bar)", inner, { xMin: tMin, xMax: tMax, yMin: lpMin, yMax: lpMax, xUnit: "K", yLog: true, yUnit: "bar" })}`;
  }

  // ---- 2. Elemental Pourbaix Diagram (E vs pH at 298 K) ----
  function renderPourbaix(elem, w = 560, h = 250) {
    const domains = POURBAIX_DB[elem?.symbol];
    if (!domains) {
      const avail = Object.keys(POURBAIX_DB).join(", ");
      return `<div class="empty-hint">Pourbaix E–pH data is available for: <strong>${avail}</strong>.<br/>Click one of those elements on the periodic table to view its aqueous stability diagram.</div>`;
    }
    const ml = 50, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const sx = (pH) => ml + (pH / 14) * pw;
    const sy = (E) => mt + ph - ((E + 2) / 4) * ph;

    const fillMap = {
      immune: "rgba(59, 130, 246, 0.24)",
      corrode: "rgba(239, 68, 68, 0.22)",
      passivate: "rgba(16, 185, 129, 0.24)",
    };
    const strokeMap = {
      immune: "#3B82F6",
      corrode: "#EF4444",
      passivate: "#10B981",
    };

    let inner = "";
    for (const d of domains) {
      const pts = d.pts.map(([p, e]) => `${sx(p).toFixed(1)},${sy(e).toFixed(1)}`).join(" ");
      inner += `<polygon points="${pts}" fill="${fillMap[d.state]}" stroke="${strokeMap[d.state]}" stroke-width="1.2"/>`;
      // Centroid for label
      const cx = d.pts.reduce((a, b) => a + b[0], 0) / d.pts.length;
      const cy = d.pts.reduce((a, b) => a + b[1], 0) / d.pts.length;
      inner += `<text x="${sx(cx).toFixed(1)}" y="${sy(cy).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="10.5" font-weight="700">${esc(d.label)}</text>`;
    }

    inner += ticksHtml(ml, mt, pw, ph, 0, 14, -2, 2, (v) => v.toFixed(0), (v) => `${v.toFixed(1)}V`);

    // Water stability window (OER & HER dashed lines)
    inner += `<line x1="${sx(0)}" y1="${sy(1.23)}" x2="${sx(14)}" y2="${sy(1.23 - 0.0591 * 14)}" stroke="#06B6D4" stroke-width="1.5" stroke-dasharray="5,4"/>`;
    inner += `<line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(14)}" y2="${sy(-0.0591 * 14)}" stroke="#06B6D4" stroke-width="1.5" stroke-dasharray="5,4"/>`;
    inner += `<text x="${sx(1.2)}" y="${sy(1.26)}" fill="#06B6D4" font-size="9" font-weight="600">O₂/H₂O</text>`;
    inner += `<text x="${sx(1.2)}" y="${sy(-0.18)}" fill="#06B6D4" font-size="9" font-weight="600">H⁺/H₂</text>`;

    const legend = `
      <span class="diag-leg-item"><strong>${elem.symbol}–H₂O (298 K, 10⁻⁶ M)</strong></span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#3B82F6"></span>Immunity</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#10B981"></span>Passivation</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#EF4444"></span>Corrosion</span>
    `;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, "pH", "Potential E (V vs SHE)", inner, { xMin: 0, xMax: 14, yMin: -2, yMax: 2, xName: "pH", yName: "E", yUnit: "V" })}`;
  }

  // ---- 3. Enhanced Interactive Property vs. Property Scatter Plot ----
  function renderScatter(allElems, selectedSet, propX, propY, resolveVal, opts = {}, w = 560, h = 250) {
    const {
      logX = false,
      logY = false,
      colorMode = "family",
      labelMode = "selected",
      fitMode = "linear",
      showGrid = true,
      showIdentity = false,
      showCrosshair = true,
      scope = "selected",
      pointRadius = 3.8,
      pointOpacity = 0.82,
      getColor = null,
      xMin: ovXMin = "",
      xMax: ovXMax = "",
      yMin: ovYMin = "",
      yMax: ovYMax = "",
      xTicks = 4,
      yTicks = 4,
      unitX = propX.unit || "",
      unitY = propY.unit || "",
    } = opts;
    const pool = (scope === "selected" && selectedSet.size > 0)
      ? allElems.filter((e) => selectedSet.has(e.z))
      : allElems;
    const pts = [];
    for (const e of pool) {
      const vx = resolveVal(e, propX).value;
      const vy = resolveVal(e, propY).value;
      if (vx == null || vy == null) continue;
      const nx = Number(vx), ny = Number(vy);
      if (Number.isNaN(nx) || Number.isNaN(ny)) continue;
      if ((logX && nx <= 0) || (logY && ny <= 0)) continue;
      const col = getColor ? getColor(e, colorMode) : "#3B82F6";
      pts.push({ e, x: logX ? Math.log10(nx) : nx, y: logY ? Math.log10(ny) : ny, rx: nx, ry: ny, sel: selectedSet.has(e.z), col });
    }
    if (pts.length < 2) {
      return `<div class="empty-hint">${scope === "selected" ? "Select at least 2 elements with overlapping data (or switch Scope to All Elements)." : "Not enough overlapping numeric data for these two properties."}</div>`;
    }
    const ml = 64, mr = 20, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const [autoXMin, autoXMax] = padRange(Math.min(...pts.map((p) => p.x)), Math.max(...pts.map((p) => p.x)), 0.06);
    const [autoYMin, autoYMax] = padRange(Math.min(...pts.map((p) => p.y)), Math.max(...pts.map((p) => p.y)), 0.09);
    const [xMin, xMax] = applyAxisOverride(autoXMin, autoXMax, ovXMin, ovXMax, logX);
    const [yMin, yMax] = applyAxisOverride(autoYMin, autoYMax, ovYMin, ovYMax, logY);

    const sx = (x) => ml + ((x - xMin) / (xMax - xMin)) * pw;
    const sy = (y) => mt + ph - ((y - yMin) / (yMax - yMin)) * ph;

    const n = pts.length;
    const mx = pts.reduce((a, p) => a + p.x, 0) / n;
    const my = pts.reduce((a, p) => a + p.y, 0) / n;
    let sxy = 0, sxx = 0, syy = 0;
    for (const p of pts) { sxy += (p.x - mx) * (p.y - my); sxx += (p.x - mx) ** 2; syy += (p.y - my) ** 2; }
    const r = sxx > 0 && syy > 0 ? sxy / Math.sqrt(sxx * syy) : 0;
    let r2 = r * r;
    const slope = sxx > 0 ? sxy / sxx : 0;
    const intercept = my - slope * mx;

    const gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, (v) => fmtAxisVal(v, logX), (v) => fmtAxisVal(v, logY), showGrid, xTicks, yTicks);
    let inner = "";

    if (showIdentity) {
      const lo = Math.max(xMin, yMin), hi = Math.min(xMax, yMax);
      if (hi > lo) {
        inner += `<line x1="${sx(lo).toFixed(1)}" y1="${sy(lo).toFixed(1)}" x2="${sx(hi).toFixed(1)}" y2="${sy(hi).toFixed(1)}" stroke="var(--text-muted)" stroke-width="1.2" stroke-dasharray="3,4" opacity="0.7"/>`;
      }
    }

    let eq = "";
    if (fitMode === "linear" && n >= 2) {
      const ly0 = slope * xMin + intercept;
      const ly1 = slope * xMax + intercept;
      inner += `<line x1="${sx(xMin).toFixed(1)}" y1="${sy(ly0).toFixed(1)}" x2="${sx(xMax).toFixed(1)}" y2="${sy(ly1).toFixed(1)}" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="4,3" opacity="0.85"/>`;
      eq = `<span class="diag-leg-item">y = ${slope.toFixed(2)}x ${intercept >= 0 ? "+" : "−"} ${Math.abs(intercept).toFixed(2)}</span>`;
    } else if (fitMode === "quad" && n >= 4) {
      // Quadratic fit y = a*u^2 + b*u + c in centered u = x - mx for numerical stability
      let s0 = n, s1 = 0, s2 = 0, s3 = 0, s4 = 0, t0 = 0, t1 = 0, t2 = 0;
      for (const p of pts) {
        const u = p.x - mx, u2 = u * u;
        s1 += u; s2 += u2; s3 += u2 * u; s4 += u2 * u2;
        t0 += p.y; t1 += u * p.y; t2 += u2 * p.y;
      }
      const det = s0 * (s2 * s4 - s3 * s3) - s1 * (s1 * s4 - s2 * s3) + s2 * (s1 * s3 - s2 * s2);
      if (Math.abs(det) > 1e-12) {
        const c = (t0 * (s2 * s4 - s3 * s3) - s1 * (t1 * s4 - t2 * s3) + s2 * (t1 * s3 - t2 * s2)) / det;
        const b = (s0 * (t1 * s4 - t2 * s3) - t0 * (s1 * s4 - s2 * s3) + s2 * (s1 * t2 - s2 * t1)) / det;
        const a = (s0 * (s2 * t2 - s3 * t1) - s1 * (s1 * t2 - s2 * t1) + t0 * (s1 * s3 - s2 * s2)) / det;
        const qPts = [];
        for (let i = 0; i <= 48; i++) {
          const xv = xMin + (i / 48) * (xMax - xMin);
          const u = xv - mx;
          const yv = a * u * u + b * u + c;
          qPts.push(`${sx(xv).toFixed(1)},${sy(yv).toFixed(1)}`);
        }
        if (qPts.length > 1) {
          inner += `<polyline points="${qPts.join(" ")}" fill="none" stroke="var(--accent)" stroke-width="1.6" stroke-dasharray="5,3" opacity="0.88"/>`;
          const ssRes = pts.reduce((acc, p) => { const u = p.x - mx; return acc + (p.y - (a * u * u + b * u + c)) ** 2; }, 0);
          r2 = syy > 0 ? Math.max(0, 1 - ssRes / syy) : 0;
          eq = `<span class="diag-leg-item">Quadratic fit</span>`;
        }
      }
    }

    const rBase = Math.max(2.0, Math.min(7, Number(pointRadius) || 3.8));
    const op = Math.max(0.25, Math.min(1, Number(pointOpacity) || 0.82));

    // Identify extremes if labelMode === "extremes"
    const extremeZs = new Set();
    if (labelMode === "extremes" && pts.length >= 4) {
      const byX = [...pts].sort((a, b) => a.x - b.x);
      const byY = [...pts].sort((a, b) => a.y - b.y);
      [byX[0], byX[1], byX[byX.length - 1], byX[byX.length - 2], byY[0], byY[1], byY[byY.length - 1], byY[byY.length - 2]].forEach((p) => { if (p) extremeZs.add(p.e.z); });
    }

    const labelTag = (cx, cy, sym, offset, size, color, bold) => {
      const flip = cx > ml + pw - 24;
      const lx = flip ? cx - offset : cx + offset;
      return `<text x="${lx.toFixed(1)}" y="${(cy + 3).toFixed(1)}"${flip ? ' text-anchor="end"' : ""} fill="${color}" font-size="${size}"${bold ? ' font-weight="700"' : ""} pointer-events="none">${sym}</text>`;
    };

    for (const p of pts) {
      if (p.sel) continue;
      const cx = sx(p.x), cy = sy(p.y);
      const tip = `${p.e.z} ${p.e.symbol} (${p.e.name}) · ${propX.short}: ${p.rx} · ${propY.short}: ${p.ry}`;
      inner += `<circle class="sc-pt" data-z="${p.e.z}" data-tip="${esc(tip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rBase}" fill="${p.col}" opacity="${op.toFixed(2)}" style="cursor:pointer"></circle>`;
      if (labelMode === "all" || (labelMode === "extremes" && extremeZs.has(p.e.z))) {
        inner += labelTag(cx, cy, p.e.symbol, rBase + 2, 8.5, "var(--text-muted)", false);
      }
    }
    for (const p of pts) {
      if (!p.sel) continue;
      const cx = sx(p.x), cy = sy(p.y);
      const tip = `${p.e.z} ${p.e.symbol} (${p.e.name}) · ${propX.short}: ${p.rx} · ${propY.short}: ${p.ry}`;
      inner += `<circle class="sc-pt" data-z="${p.e.z}" data-tip="${esc(tip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${(rBase + 1.4).toFixed(1)}" fill="${p.col}" stroke="#fff" stroke-width="1.3" opacity="${Math.min(1, op + 0.12).toFixed(2)}" style="cursor:pointer"></circle>`;
      if (labelMode !== "none") {
        inner += labelTag(cx, cy, p.e.symbol, rBase + 3.5, 9.5, "var(--text)", true);
      }
    }

    const legend = `<span class="diag-leg-item">n = ${n}</span><span class="diag-leg-item">r = ${r.toFixed(3)}</span><span class="diag-leg-item"><strong>R² = ${r2.toFixed(3)}</strong></span>${eq}`;
    const xl = `${propX.short}${unitX ? ` (${unitX})` : ""}${logX ? " [Log]" : ""}`;
    const yl = `${propY.short}${unitY ? ` (${unitY})` : ""}${logY ? " [Log]" : ""}`;
    const meta = { xMin, xMax, yMin, yMax, xLog: logX, yLog: logY, xName: "x", yName: "y", hideCrosshair: !showCrosshair };
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, xl, yl, gridInner, meta, inner)}`;
  }

  // ---- 3b. Periodic Trend Plot (Property vs Atomic Number Z) ----
  function renderPeriodicTrend(allElems, selectedSet, prop, resolveVal, opts = {}, w = 580, h = 235) {
    const { logY = false, showLines = true, showPeriods = true, getColor = null, xMin: ovXMin = "", xMax: ovXMax = "", yMin: ovYMin = "", yMax: ovYMax = "", xTicks = 4, yTicks = 4, unit = prop.unit || "" } = opts;
    const pool = selectedSet.size > 0 ? allElems.filter((e) => selectedSet.has(e.z)) : allElems;
    const pts = [];
    for (const e of pool) {
      const v = resolveVal(e, prop).value;
      if (v == null || Number.isNaN(Number(v))) continue;
      const nv = Number(v);
      if (logY && nv <= 0) continue;
      pts.push({ e, z: e.z, y: logY ? Math.log10(nv) : nv, raw: nv, sel: selectedSet.has(e.z), col: getColor ? getColor(e) : "#3B82F6" });
    }
    if (pts.length < 2) return `<div class="empty-hint">Not enough numeric data to plot periodic trend.</div>`;
    pts.sort((a, b) => a.z - b.z);

    const ml = 64, mr = 18, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const [xMin, xMax] = applyAxisOverride(0, 120, ovXMin, ovXMax, false);
    const [autoYMin, autoYMax] = padRange(Math.min(...pts.map((p) => p.y)), Math.max(...pts.map((p) => p.y)), 0.08);
    const [yMin, yMax] = applyAxisOverride(autoYMin, autoYMax, ovYMin, ovYMax, logY);

    const sx = (z) => ml + ((z - xMin) / (xMax - xMin)) * pw;
    const sy = (y) => mt + ph - ((y - yMin) / (yMax - yMin)) * ph;

    const gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, (v) => `${Math.round(v)}`, (v) => fmtAxisVal(v, logY), true, xTicks, yTicks);
    let inner = "";

    if (showPeriods) {
      const breaks = [2, 10, 18, 36, 54, 86];
      for (const bz of breaks) {
        const x = sx(bz + 0.5);
        inner += `<line x1="${x.toFixed(1)}" y1="${mt}" x2="${x.toFixed(1)}" y2="${mt + ph}" stroke="var(--border-strong)" stroke-dasharray="3,3" stroke-width="0.9" opacity="0.7"/>`;
      }
      const pCenters = [[1, 1.5], [2, 6], [3, 14], [4, 27], [5, 45], [6, 70], [7, 102]];
      let lastPx = -1e9;
      for (const [pNum, cz] of pCenters) {
        const px = sx(cz);
        if (px < ml + 8 || px > ml + pw - 8 || px - lastPx < 18) continue;
        lastPx = px;
        inner += `<text x="${px.toFixed(1)}" y="${mt + 11}" text-anchor="middle" fill="var(--text-muted)" font-size="8.5" font-weight="600" opacity="0.75">P${pNum}</text>`;
      }
    }

    if (showLines) {
      // Connect consecutive elements within each period
      const byPeriod = new Map();
      for (const p of pts) {
        const per = p.e.period || 1;
        if (!byPeriod.has(per)) byPeriod.set(per, []);
        byPeriod.get(per).push(p);
      }
      for (const list of byPeriod.values()) {
        if (list.length > 1) {
          inner += `<polyline points="${list.map((p) => `${sx(p.z).toFixed(1)},${sy(p.y).toFixed(1)}`).join(" ")}" fill="none" stroke="var(--accent)" stroke-width="1.35" opacity="0.55"/>`;
        }
      }
    }

    for (const p of pts) {
      const cx = sx(p.z), cy = sy(p.y);
      const tip = `Z=${p.z} ${p.e.symbol} (${p.e.name}) · ${prop.short}: ${p.raw}`;
      if (p.sel) {
        inner += `<circle class="sc-pt" data-z="${p.z}" data-tip="${esc(tip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="4.8" fill="${p.col}" stroke="#fff" stroke-width="1.3" style="cursor:pointer"></circle>`;
        inner += `<text x="${(cx + 6).toFixed(1)}" y="${(cy + 3).toFixed(1)}" fill="var(--text)" font-size="9" font-weight="700" pointer-events="none">${p.e.symbol}</text>`;
      } else {
        inner += `<circle class="sc-pt" data-z="${p.z}" data-tip="${esc(tip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="3.1" fill="${p.col}" opacity="0.82" style="cursor:pointer"></circle>`;
      }
    }

    const yl = `${prop.short}${unit ? ` (${unit})` : ""}${logY ? " [Log]" : ""}`;
    const legend = `<span class="diag-leg-item"><strong>Periodic Trend vs Z</strong> (${pts.length} elements)</span>`;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, "Atomic Number (Z)", yl, gridInner, { xMin, xMax, yMin, yMax, yLog: logY, xName: "Z", yName: prop.short }, inner)}`;
  }

  // ---- 3c. Distribution Histogram ----
  function renderHistogram(allElems, selectedSet, prop, resolveVal, opts = {}, w = 580, h = 235) {
    const { logX = false, bins = 16, xMin: ovXMin = "", xMax: ovXMax = "", yMin: ovYMin = "", yMax: ovYMax = "", xTicks = 4, yTicks = 4, unit = prop.unit || "" } = opts;
    const pool = selectedSet.size > 0 ? allElems.filter((e) => selectedSet.has(e.z)) : allElems;
    const vals = [];
    for (const e of pool) {
      const v = resolveVal(e, prop).value;
      if (v == null || Number.isNaN(Number(v))) continue;
      const nv = Number(v);
      if (logX && nv <= 0) continue;
      vals.push({ e, x: logX ? Math.log10(nv) : nv, raw: nv, sel: selectedSet.has(e.z) });
    }
    if (vals.length < 2) return `<div class="empty-hint">Not enough numeric data to build a distribution histogram.</div>`;

    const xs = vals.map((d) => d.x).sort((a, b) => a - b);
    let autoXMin = xs[0], autoXMax = xs[xs.length - 1];
    if (autoXMin === autoXMax) { autoXMin -= 1; autoXMax += 1; }
    const [xMin, xMax] = applyAxisOverride(autoXMin, autoXMax, ovXMin, ovXMax, logX);
    const nBins = Math.max(5, Math.min(32, Number(bins) || 16));
    const bw = (xMax - xMin) / nBins;
    const counts = Array(nBins).fill(0);
    for (const d of vals) {
      if (d.x < xMin || d.x > xMax) continue;
      const idx = Math.min(nBins - 1, Math.max(0, Math.floor((d.x - xMin) / bw)));
      counts[idx]++;
    }
    const maxC = Math.max(1, ...counts);
    const [yMin, yMax] = applyAxisOverride(0, maxC * 1.12, ovYMin, ovYMax, false);
    const mean = xs.reduce((a, b) => a + b, 0) / xs.length;
    const median = xs[Math.floor(xs.length / 2)];

    const ml = 46, mr = 18, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const sx = (x) => ml + ((x - xMin) / (xMax - xMin)) * pw;
    const sy = (c) => mt + ph - ((c - yMin) / (yMax - yMin)) * ph;

    const fmtX = (v) => fmtAxisVal(v, logX);

    const gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, fmtX, (v) => `${Math.round(v)}`, true, xTicks, yTicks);
    let inner = "";

    const barPx = pw / nBins;
    for (let i = 0; i < nBins; i++) {
      if (!counts[i]) continue;
      const bx = ml + i * barPx + 1;
      const by = sy(counts[i]);
      const bh = mt + ph - by;
      const lo = fmtX(xMin + i * bw), hi = fmtX(xMin + (i + 1) * bw);
      inner += `<rect x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${Math.max(2, barPx - 2).toFixed(1)}" height="${Math.max(0, bh).toFixed(1)}" rx="2" fill="var(--accent)" opacity="0.82"><title>${lo} – ${hi}: ${counts[i]} elements</title></rect>`;
    }

    // Mean & Median reference lines
    inner += `<line x1="${sx(mean).toFixed(1)}" y1="${mt}" x2="${sx(mean).toFixed(1)}" y2="${mt + ph}" stroke="#F59E0B" stroke-width="1.6" stroke-dasharray="4,3"/>`;
    inner += `<line x1="${sx(median).toFixed(1)}" y1="${mt}" x2="${sx(median).toFixed(1)}" y2="${mt + ph}" stroke="#10B981" stroke-width="1.6" stroke-dasharray="2,3"/>`;

    const xl = `${prop.short}${unit ? ` (${unit})` : ""}${logX ? " [Log]" : ""}`;
    const legend = `
      <span class="diag-leg-item">n = ${vals.length}</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#F59E0B"></span>Mean: ${fmtX(mean)}</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#10B981"></span>Median: ${fmtX(median)}</span>
    `;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, xl, "Element Count", gridInner, { xMin, xMax, yMin, yMax, xLog: logX, xName: prop.short, yName: "Count" }, inner)}`;
  }

  // ---- 3d. Group / Series Box-and-Whisker Plot ----
  function renderGroupBoxPlot(allElems, selectedSet, prop, resolveVal, opts = {}, w = 580, h = 235) {
    const { groupBy = "series", logY = false, showPoints = true, yMin: ovYMin = "", yMax: ovYMax = "", yTicks = 4, unit = prop.unit || "" } = opts;
    const pool = selectedSet.size > 0 ? allElems.filter((e) => selectedSet.has(e.z)) : allElems;
    const SHORT_SERIES = {
      "Alkali metals": "Alkali",
      "Alkaline earth metals": "Alk. Earth",
      "Transition metals": "Trans. Met.",
      "Post-transition metals": "Post-TM",
      "Metalloids": "Metalloid",
      "Reactive nonmetals": "Nonmetal",
      "Halogens": "Halogen",
      "Noble gases": "Noble Gas",
      "Lanthanides": "Lanthanide",
      "Actinides": "Actinide",
    };

    const groupsMap = new Map();
    for (const e of pool) {
      const v = resolveVal(e, prop).value;
      if (v == null || Number.isNaN(Number(v))) continue;
      const nv = Number(v);
      if (logY && nv <= 0) continue;
      let gKey = "";
      if (groupBy === "block") gKey = `${e.block || "?"}-block`;
      else if (groupBy === "period") gKey = `P${e.period}`;
      else gKey = SHORT_SERIES[e.category] || e.category || "Other";
      if (!groupsMap.has(gKey)) groupsMap.set(gKey, []);
      groupsMap.get(gKey).push({ e, y: logY ? Math.log10(nv) : nv, raw: nv, sel: selectedSet.has(e.z) });
    }

    let groups = [...groupsMap.entries()].filter(([, arr]) => arr.length >= 1);
    if (!groups.length) return `<div class="empty-hint">Not enough numeric data for box plot.</div>`;
    if (groupBy === "block") {
      const ord = ["s-block", "p-block", "d-block", "f-block"];
      groups.sort((a, b) => ord.indexOf(a[0]) - ord.indexOf(b[0]));
    } else if (groupBy === "period") {
      groups.sort((a, b) => Number(a[0].slice(1)) - Number(b[0].slice(1)));
    } else {
      // Sort series by median value
      const med = (arr) => { const s = arr.map((d) => d.y).sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
      groups.sort((a, b) => med(a[1]) - med(b[1]));
    }

    const allY = groups.flatMap(([, arr]) => arr.map((d) => d.y));
    const [autoYMin, autoYMax] = padRange(Math.min(...allY), Math.max(...allY), 0.08);
    const [yMin, yMax] = applyAxisOverride(autoYMin, autoYMax, ovYMin, ovYMax, logY);

    const ml = 64, mr = 16, mt = 14, mb = 48;
    const pw = w - ml - mr, ph = h - mt - mb;
    const sy = (y) => mt + ph - ((y - yMin) / (yMax - yMin)) * ph;

    // Horizontal grid + Y ticks
    const ny = Math.max(2, Math.min(10, Math.round(Number(yTicks) || 4)));
    let gridInner = "";
    for (let i = 0; i <= ny; i++) {
      const f = i / ny;
      const y = mt + ph - f * ph;
      gridInner += `<line x1="${ml}" y1="${y}" x2="${ml + pw}" y2="${y}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      gridInner += `<text x="${ml - 6}" y="${y + 3}" text-anchor="end" fill="var(--text-muted)" font-size="10">${esc(fmtAxisVal(yMin + f * (yMax - yMin), logY))}</text>`;
    }

    let inner = "";
    const step = pw / groups.length;
    const boxW = Math.min(34, step * 0.52);
    const quant = (sorted, q) => sorted[Math.min(sorted.length - 1, Math.max(0, Math.floor(q * (sorted.length - 1))))];

    groups.forEach(([gName, arr], idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const cx = ml + (idx + 0.5) * step;
      const ys = arr.map((d) => d.y).sort((a, b) => a - b);
      const q0 = ys[0], q1 = quant(ys, 0.25), q2 = quant(ys, 0.5), q3 = quant(ys, 0.75), q4 = ys[ys.length - 1];

      // Whisker
      inner += `<line x1="${cx.toFixed(1)}" y1="${sy(q0).toFixed(1)}" x2="${cx.toFixed(1)}" y2="${sy(q4).toFixed(1)}" stroke="${col}" stroke-width="1.3" opacity="0.75"/>`;
      inner += `<line x1="${(cx - boxW * 0.3).toFixed(1)}" y1="${sy(q0).toFixed(1)}" x2="${(cx + boxW * 0.3).toFixed(1)}" y2="${sy(q0).toFixed(1)}" stroke="${col}" stroke-width="1.3"/>`;
      inner += `<line x1="${(cx - boxW * 0.3).toFixed(1)}" y1="${sy(q4).toFixed(1)}" x2="${(cx + boxW * 0.3).toFixed(1)}" y2="${sy(q4).toFixed(1)}" stroke="${col}" stroke-width="1.3"/>`;
      // IQR Box
      const top = sy(q3), bot = sy(q1);
      inner += `<rect x="${(cx - boxW / 2).toFixed(1)}" y="${top.toFixed(1)}" width="${boxW.toFixed(1)}" height="${Math.max(2, bot - top).toFixed(1)}" rx="2" fill="${col}" fill-opacity="0.25" stroke="${col}" stroke-width="1.5"/>`;
      // Median line
      inner += `<line x1="${(cx - boxW / 2).toFixed(1)}" y1="${sy(q2).toFixed(1)}" x2="${(cx + boxW / 2).toFixed(1)}" y2="${sy(q2).toFixed(1)}" stroke="${col}" stroke-width="2.2"/>`;

      // Individual jittered points (clickable!)
      if (showPoints) {
        arr.forEach((d, j) => {
          const jitter = ((j % 5) - 2) * (boxW * 0.14);
          const tip = `${d.e.z} ${d.e.symbol} (${d.e.name}) · ${prop.short}: ${d.raw}`;
          inner += `<circle class="sc-pt" data-z="${d.e.z}" data-tip="${esc(tip)}" cx="${(cx + jitter).toFixed(1)}" cy="${sy(d.y).toFixed(1)}" r="${d.sel ? 3.8 : 2.3}" fill="${col}" ${d.sel ? 'stroke="#fff" stroke-width="1.1"' : 'opacity="0.75"'} style="cursor:pointer"></circle>`;
        });
      }

      // X label (outside clip region)
      const rot = groups.length > 6 ? ` transform="rotate(-22 ${cx.toFixed(1)} ${mt + ph + 14})"` : "";
      gridInner += `<text x="${cx.toFixed(1)}" y="${mt + ph + 15}" text-anchor="${groups.length > 6 ? "end" : "middle"}" fill="var(--text-muted)" font-size="9"${rot}>${esc(gName)}</text>`;
    });

    const yl = `${prop.short}${unit ? ` (${unit})` : ""}${logY ? " [Log]" : ""}`;
    const legend = `<span class="diag-leg-item"><strong>Box Plot by ${groupBy === "block" ? "Block" : (groupBy === "period" ? "Period" : "Element Series")}</strong> (IQR + Median + Elements)</span>`;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, "", yl, gridInner, null, inner)}`;
  }

  // ---- 4. Debye Molar Heat Capacity Cv(T) ----
  function debyeCv(T, thetaD) {
    if (T <= 0.1) return 0;
    const xm = thetaD / T;
    if (xm > 45) return 9 * R_GAS * (4 * Math.pow(Math.PI, 4) / 15) * Math.pow(T / thetaD, 3);
    const steps = 40;
    const dx = xm / steps;
    let sum = 0;
    for (let i = 1; i <= steps; i++) {
      const x = (i - 0.5) * dx;
      const ex = Math.exp(x);
      sum += (Math.pow(x, 4) * ex) / Math.pow(ex - 1, 2);
    }
    return 9 * R_GAS * Math.pow(T / thetaD, 3) * sum * dx;
  }

  function renderDebye(elems, w = 560, h = 250) {
    const pool = elems.filter((e) => e.debye_temperature > 0).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements with Debye temperatures (e.g. C, Be, Fe, Cu, Pb) to plot Debye Cv(T).</div>`;
    }
    const ml = 50, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const tMax = 1000, cvMax = 28;
    const sx = (t) => ml + (t / tMax) * pw;
    const sy = (c) => mt + ph - (c / cvMax) * ph;

    let inner = ticksHtml(ml, mt, pw, ph, 0, tMax, 0, cvMax, (v) => `${Math.round(v)}`, (v) => v.toFixed(0));
    const y3R = sy(3 * R_GAS);
    inner += `<line x1="${ml}" y1="${y3R}" x2="${ml + pw}" y2="${y3R}" stroke="var(--text-muted)" stroke-dasharray="4,4" stroke-width="1"/>`;
    inner += `<text x="${ml + pw - 4}" y="${y3R - 4}" text-anchor="end" fill="var(--text-muted)" font-size="9.5">Dulong–Petit 3R (24.94)</text>`;
    inner += `<line x1="${sx(298)}" y1="${mt}" x2="${sx(298)}" y2="${mt + ph}" stroke="var(--border-strong)" stroke-dasharray="3,3" stroke-width="1"/>`;
    inner += `<text x="${sx(298) + 4}" y="${mt + 12}" fill="var(--text-muted)" font-size="9">298 K</text>`;

    const legend = [];
    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const pts = [];
      for (let i = 0; i <= 50; i++) {
        const t = (i / 50) * tMax;
        pts.push(`${sx(t).toFixed(1)},${sy(debyeCv(t, e.debye_temperature)).toFixed(1)}`);
      }
      inner += `<polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="2.2"/>`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol} (ΘD=${e.debye_temperature} K)</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "Temperature (K)", "Cv (J / mol·K)", inner, { xMin: 0, xMax: tMax, yMin: 0, yMax: cvMax, xName: "T", xUnit: "K", yName: "Cv", yUnit: "J/mol·K" })}`;
  }

  // ---- 5. Vapor Pressure P_vap(T) in Torr (Clausius-Clapeyron) ----
  function renderVaporPressure(elems, w = 560, h = 250) {
    const pool = elems.filter((e) => e.boiling_point > 0).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements to plot Clausius–Clapeyron vapor pressure curves (Torr vs. K).</div>`;
    }
    const ml = 54, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const tMax = Math.max(...pool.map((e) => e.boiling_point)) * 1.1;
    const lpMin = -8, lpMax = 3.5; // log10(P / Torr)
    const sx = (t) => ml + (t / tMax) * pw;
    const sy = (lp) => mt + ph - ((Math.max(lpMin, Math.min(lpMax, lp)) - lpMin) / (lpMax - lpMin)) * ph;

    let inner = ticksHtml(ml, mt, pw, ph, 0, tMax, lpMin, lpMax, (v) => `${Math.round(v)}`, (v) => `10^${v.toFixed(0)}`);
    const y760 = sy(Math.log10(760));
    const yUHV = sy(-6);
    inner += `<line x1="${ml}" y1="${y760}" x2="${ml + pw}" y2="${y760}" stroke="var(--text-muted)" stroke-dasharray="4,4" stroke-width="1"/>`;
    inner += `<text x="${ml + pw - 4}" y="${y760 - 4}" text-anchor="end" fill="var(--text-muted)" font-size="9">760 Torr (1 atm)</text>`;
    inner += `<line x1="${ml}" y1="${yUHV}" x2="${ml + pw}" y2="${yUHV}" stroke="var(--text-muted)" stroke-dasharray="2,4" stroke-width="0.9"/>`;
    inner += `<text x="${ml + pw - 4}" y="${yUHV - 4}" text-anchor="end" fill="var(--text-muted)" font-size="9">10⁻⁶ Torr (HV)</text>`;

    const legend = [];
    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const tb = e.boiling_point;
      const dhv = (e.evaporation_heat || (0.088 * tb)) * 1000;
      const pts = [];
      for (let i = 1; i <= 50; i++) {
        const t = (i / 50) * tMax;
        const lp = Math.log10(760) + (dhv / (R_GAS * 2.302585)) * (1 / tb - 1 / t);
        if (lp >= lpMin && lp <= lpMax) pts.push(`${sx(t).toFixed(1)},${sy(lp).toFixed(1)}`);
      }
      if (pts.length > 1) inner += `<polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="2.2"/>`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol} (Tb ${Math.round(tb)} K)</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "Temperature (K)", "log₁₀ P_vap (Torr)", inner, { xMin: 0, xMax: tMax, yMin: lpMin, yMax: lpMax, xName: "T", xUnit: "K", yLog: true, yUnit: "Torr" })}`;
  }

  // ---- 6. Successive Ionization Energy Shell-Jump Plot (1st–6th) ----
  function renderIESteps(elems, w = 560, h = 250) {
    const pool = elems.filter((e) => e.ie_1 != null).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements (e.g. Na, Mg, Al, Si) to visualize core-shell ionization jumps.</div>`;
    }
    const ml = 54, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const allVals = [];
    pool.forEach((e) => { for (let k = 1; k <= 6; k++) if (e[`ie_${k}`] > 0) allVals.push(Math.log10(e[`ie_${k}`])); });
    const yMin = Math.floor(Math.min(...allVals) * 2) / 2;
    const yMax = Math.ceil(Math.max(...allVals) * 2) / 2;
    const sx = (k) => ml + ((k - 1) / 5) * pw;
    const sy = (ly) => mt + ph - ((ly - yMin) / (yMax - yMin || 1)) * ph;

    let inner = ticksHtml(ml, mt, pw, ph, 1, 6, yMin, yMax, (v) => `${Math.round(v)}`, (v) => `${Math.round(Math.pow(10, v))}`);
    const legend = [];
    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const pts = [];
      for (let k = 1; k <= 6; k++) {
        const val = e[`ie_${k}`];
        if (val > 0) {
          const x = sx(k), y = sy(Math.log10(val));
          pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
          inner += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.6" fill="${col}" stroke="#fff" stroke-width="0.8"><title>${e.symbol} IE${k}: ${val} eV</title></circle>`;
        }
      }
      if (pts.length > 1) inner += `<polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="2.1"/>`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol}</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "Ionization Order (n)", "IE (eV, log scale)", inner)}`;
  }

  // ---- 7. Hume-Rothery & Miedema Alloy Compatibility Table ----
  function renderAlloyTable(host, solutes) {
    if (!host || !solutes.length) {
      return `<div class="empty-hint">Select 2 or more elements on the periodic table to evaluate Hume–Rothery solid-solution rules &amp; Miedema mixing compatibility.</div>`;
    }
    const rHost = host.metallic_radius || host.atomic_radius || host.covalent_radius_pyykko;
    const enHost = host.en_pauling;
    const csHost = host.crystal_system;
    const vHost = host.valence_electrons;

    const rows = solutes.map((s) => {
      const rS = s.metallic_radius || s.atomic_radius || s.covalent_radius_pyykko;
      const dr = rHost && rS ? Math.abs(rS - rHost) / rHost * 100 : null;
      const den = enHost != null && s.en_pauling != null ? Math.abs(s.en_pauling - enHost) : null;
      const sameStruct = csHost && s.crystal_system ? csHost === s.crystal_system : null;
      const dv = vHost != null && s.valence_electrons != null ? Math.abs(s.valence_electrons - vHost) : null;
      const dphi = host.en_miedema != null && s.en_miedema != null ? Math.abs(s.en_miedema - host.en_miedema) : null;

      let score = 0, checks = 0;
      if (dr != null) { checks++; if (dr <= 15) score++; }
      if (den != null) { checks++; if (den <= 0.4) score++; }
      if (sameStruct != null) { checks++; if (sameStruct) score++; }
      if (dv != null) { checks++; if (dv <= 1) score++; }
      const ratio = checks ? score / checks : 0;
      const verdict = ratio >= 0.75 ? ["High", "ok"] : (ratio >= 0.5 ? ["Moderate", "warn"] : ["Low", "bad"]);

      return `<tr>
        <td><strong>${s.symbol}</strong> (${s.z})</td>
        <td class="num"><span class="badge ${dr != null && dr <= 15 ? "ok" : "bad"}">${dr != null ? dr.toFixed(1) + "%" : "—"}</span></td>
        <td class="num"><span class="badge ${den != null && den <= 0.4 ? "ok" : "warn"}">${den != null ? den.toFixed(2) : "—"}</span></td>
        <td class="ctr"><span class="badge ${sameStruct ? "ok" : "warn"}">${s.crystal_system || "—"}</span></td>
        <td class="num">${dv != null ? dv : "—"}</td>
        <td class="num">${dphi != null ? dphi.toFixed(2) + " V" : "—"}</td>
        <td class="ctr"><span class="badge ${verdict[1]}">${verdict[0]}</span></td>
      </tr>`;
    }).join("");

    return `<table class="data-table">
      <thead><tr>
        <th>Solute</th>
        <th class="num" title="Hume-Rothery: < 15% favorable">Size δr</th>
        <th class="num" title="Hume-Rothery: < 0.4 favorable">|Δχ|</th>
        <th class="ctr" title="Host: ${esc(csHost || '—')}">Crystal</th>
        <th class="num">|Δv|</th>
        <th class="num" title="Miedema work function difference">|Δφ*|</th>
        <th class="ctr">Solubility</th>
      </tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
  }

  // ---- 8. Miedema Interaction Parameter & Regular-Solution Binary Phase Diagram ----
  function computeMiedemaOmega(a, b) {
    // Semi-empirical Miedema interaction parameter Omega (kJ/mol)
    const pA = a.en_miedema, pB = b.en_miedema;
    const nA = a.miedema_electron_density, nB = b.miedema_electron_density;
    const vA = a.miedema_molar_volume, vB = b.miedema_molar_volume;
    if (pA != null && pB != null && nA > 0 && nB > 0 && vA > 0 && vB > 0) {
      const dPhi = pA - pB;
      const dn13 = Math.cbrt(nA) - Math.cbrt(nB);
      const nInvAvg = 0.5 * (1 / Math.cbrt(nA) + 1 / Math.cbrt(nB));
      const v23 = 0.5 * (Math.pow(vA, 2 / 3) + Math.pow(vB, 2 / 3));
      const omega = (2 * v23 / nInvAvg) * (-12.3 * dPhi * dPhi + 115.6 * dn13 * dn13) * 0.095;
      return { omega: Math.max(-120, Math.min(120, omega)), source: "Miedema" };
    }
    const dEn = (a.en_pauling != null && b.en_pauling != null) ? Math.abs(a.en_pauling - b.en_pauling) : 0;
    const rA = a.metallic_radius || a.atomic_radius || a.covalent_radius_pyykko || 140;
    const rB = b.metallic_radius || b.atomic_radius || b.covalent_radius_pyykko || 140;
    const dr = Math.abs(rA - rB) / Math.max(rA, rB);
    const omega = -45 * dEn * dEn + 160 * dr * dr;
    return { omega: Math.max(-100, Math.min(100, omega)), source: "EN/Size Est." };
  }

  function renderBinaryPhaseDiagram(a, b, w = 560, h = 230) {
    if (!a || !b || !a.melting_point || !b.melting_point) {
      return `<div class="empty-hint">Select 2 elements with melting points to plot the Miedema / Regular-Solution binary T–x phase diagram.</div>`;
    }
    const { omega } = computeMiedemaOmega(a, b);
    const tmA = a.melting_point, tmB = b.melting_point;
    const dHfA = (a.fusion_heat || (0.010 * tmA)) * 1000; // J/mol (Richard's rule fallback)
    const dHfB = (b.fusion_heat || (0.010 * tmB)) * 1000;
    const dSA = dHfA / tmA, dSB = dHfB / tmB;

    // Approximate liquidus & solidus with regular-solution melting depression
    const omL = omega * 0.65 * 1000; // J/mol
    const omS = omega * 1000;        // J/mol
    const liqPts = [], solPts = [];
    const N = 40;
    for (let i = 0; i <= N; i++) {
      const x = i / N;
      const tIdeal = (1 - x) * tmA + x * tmB;
      const lens = 0.08 * Math.abs(tmA - tmB) * 4 * x * (1 - x);
      const excess = (omS - omL) * x * (1 - x) / ((1 - x) * dSA + x * dSB);
      const tLiq = Math.max(50, tIdeal + lens * 0.65 - Math.max(0, excess * 0.45));
      const tSol = Math.max(40, tIdeal - lens * 0.65 - Math.max(0, excess * 0.85));
      liqPts.push({ x, t: tLiq });
      solPts.push({ x, t: Math.min(tLiq, tSol) });
    }

    // Solid-state miscibility gap binodal when omega > 0: T_bin(x) = Omega_S*(1-2x) / (R*ln((1-x)/x))
    const binPts = [];
    const tcGap = omS > 0 ? omS / (2 * R_GAS) : 0;
    if (tcGap > 80) {
      for (let i = 1; i < N; i++) {
        const x = i / N;
        const tb = Math.abs(x - 0.5) < 1e-4 ? tcGap : (omS * (1 - 2 * x)) / (R_GAS * Math.log((1 - x) / x));
        const maxT = solPts[i].t;
        if (tb > 0) binPts.push({ x, t: Math.min(tb, maxT) });
      }
    }

    const ml = 54, mr = 18, mt = 14, mb = 34;
    const pw = w - ml - mr, ph = h - mt - mb;
    const tMax = Math.max(tmA, tmB, ...liqPts.map((p) => p.t)) * 1.12;
    const tMin = Math.max(0, Math.min(tmA, tmB, ...solPts.map((p) => p.t)) * 0.55);
    const sx = (x) => ml + x * pw;
    const sy = (t) => mt + ph - ((Math.max(tMin, Math.min(tMax, t)) - tMin) / (tMax - tMin)) * ph;

    let inner = "";
    // Shaded L+S two-phase lens
    const lensPoly = [
      ...liqPts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`),
      ...[...solPts].reverse().map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`),
    ].join(" ");
    inner += `<polygon points="${lensPoly}" fill="rgba(59, 130, 246, 0.22)" stroke="none"/>`;

    // Shaded Miscibility Gap if present
    if (binPts.length > 2) {
      const gapPoly = [
        `${sx(binPts[0].x).toFixed(1)},${sy(tMin).toFixed(1)}`,
        ...binPts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`),
        `${sx(binPts[binPts.length - 1].x).toFixed(1)},${sy(tMin).toFixed(1)}`,
      ].join(" ");
      inner += `<polygon points="${gapPoly}" fill="rgba(245, 158, 11, 0.22)" stroke="none"/>`;
      inner += `<polyline points="${binPts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`).join(" ")}" fill="none" stroke="#F59E0B" stroke-width="1.8" stroke-dasharray="4,3"/>`;
      inner += `<text x="${sx(0.5).toFixed(1)}" y="${sy((tMin + Math.min(tcGap, solPts[N / 2].t)) * 0.5).toFixed(1)}" text-anchor="middle" fill="#F59E0B" font-size="10" font-weight="700">α₁ + α₂ (Miscibility Gap)</text>`;
    }

    inner += ticksHtml(ml, mt, pw, ph, 0, 1, tMin, tMax, (v) => v.toFixed(2), (v) => `${Math.round(v)}`);
    inner += `<polyline points="${liqPts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`).join(" ")}" fill="none" stroke="#3B82F6" stroke-width="2.2"/>`;
    inner += `<polyline points="${solPts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.t).toFixed(1)}`).join(" ")}" fill="none" stroke="#10B981" stroke-width="2.0"/>`;

    // Region Labels
    inner += `<text x="${sx(0.5).toFixed(1)}" y="${sy(tMax * 0.94).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="10.5" font-weight="700">Liquid (L)</text>`;
    inner += `<text x="${sx(0.5).toFixed(1)}" y="${sy((liqPts[N / 2].t + solPts[N / 2].t) * 0.5).toFixed(1)}" text-anchor="middle" fill="var(--accent)" font-size="9.5" font-weight="600">L + S</text>`;
    inner += `<text x="${sx(0.16).toFixed(1)}" y="${sy(tMin + (tMax - tMin) * 0.12).toFixed(1)}" text-anchor="middle" fill="var(--text-muted)" font-size="10" font-weight="600">${a.symbol}-rich (α)</text>`;
    inner += `<text x="${sx(0.84).toFixed(1)}" y="${sy(tMin + (tMax - tMin) * 0.12).toFixed(1)}" text-anchor="middle" fill="var(--text-muted)" font-size="10" font-weight="600">${b.symbol}-rich (β)</text>`;

    const legend = `
      <span class="diag-leg-item"><strong>${a.symbol}–${b.symbol}</strong> Binary Phase (Regular-Solution / Miedema Model)</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#3B82F6"></span>Liquidus</span>
      <span class="diag-leg-item"><span class="diag-dot" style="background:#10B981"></span>Solidus</span>
      ${tcGap > 80 ? `<span class="diag-leg-item"><span class="diag-dot" style="background:#F59E0B"></span>Binodal (Tc ≈ ${Math.round(tcGap)} K)</span>` : ""}
    `;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, `Mole Fraction x(${b.symbol})`, "Temperature (K)", inner, { xMin: 0, xMax: 1, yMin: tMin, yMax: tMax, xName: `x(${b.symbol})`, yName: "T", yUnit: "K" })}`;
  }

  // ---- Interactive Crosshair, Tooltip, Click-to-Select, Box-Zoom & Pan Binder ----
  function attachInteractivity(container, onSelectZ, onHoverZ, zoomCfg = null) {
    const svg = container.querySelector("svg.diag-svg");
    if (!svg) return;

    let tipEl = container.querySelector(".diag-float-tip");
    if (!tipEl) {
      tipEl = document.createElement("div");
      tipEl.className = "diag-float-tip hidden";
      container.style.position = "relative";
      container.appendChild(tipEl);
    }

    let suppressNextClick = false;

    // Event delegation for scatter/trend/box points (avoids 300+ per-point listeners)
    svg.addEventListener("mouseover", (ev) => {
      const pt = ev.target.closest?.(".sc-pt");
      if (!pt) return;
      tipEl.textContent = pt.dataset.tip || "";
      tipEl.classList.remove("hidden");
      if (onHoverZ && pt.dataset.z) onHoverZ(Number(pt.dataset.z));
    });
    svg.addEventListener("mouseout", (ev) => {
      if (ev.target.closest?.(".sc-pt")) {
        tipEl.classList.add("hidden");
        if (onHoverZ) onHoverZ(null);
      }
    });
    svg.addEventListener("click", (ev) => {
      if (suppressNextClick) { suppressNextClick = false; return; }
      const pt = ev.target.closest?.(".sc-pt");
      if (!pt || !onSelectZ || !pt.dataset.z) return;
      ev.stopPropagation();
      onSelectZ(Number(pt.dataset.z));
    });

    // Live SVG crosshair + interactive Box-Zoom / Pan / Wheel-Zoom / Double-Click Reset
    const rawMeta = svg.getAttribute("data-plot-meta");
    if (!rawMeta) return;
    let m;
    try { m = JSON.parse(rawMeta); } catch (_) { return; }
    const xhair = svg.querySelector(".diag-xhair");
    const pw = m.w - m.ml - m.mr, ph = m.h - m.mt - m.mb;
    const NS = "http://www.w3.org/2000/svg";
    const mk = (tag, attrs) => {
      const el = document.createElementNS(NS, tag);
      for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
      return el;
    };
    const showXhair = !m.hideCrosshair;
    const vLine = mk("line", { y1: m.mt, y2: m.mt + ph, stroke: "var(--accent)", "stroke-width": "0.9", "stroke-dasharray": "3,3", opacity: "0.65" });
    const hLine = mk("line", { x1: m.ml, x2: m.ml + pw, stroke: "var(--accent)", "stroke-width": "0.9", "stroke-dasharray": "3,3", opacity: "0.65" });
    const rBox = mk("rect", { y: m.mt + 4, height: "18", rx: "4", fill: "var(--surface)", stroke: "var(--border-strong)", opacity: "0.94" });
    const rTxt = mk("text", { y: m.mt + 16, "text-anchor": "middle", fill: "var(--text)", "font-size": "9.5", "font-weight": "600" });
    if (showXhair) xhair.append(vLine, hLine, rBox, rTxt);
    xhair.style.display = "none";

    const svgPt = svg.createSVGPoint();
    let cachedInvCtm = null;
    let moveRaf = 0;
    let lastX = 0, lastY = 0;
    const clientToSvg = (cx, cy) => {
      const inv = cachedInvCtm || svg.getScreenCTM()?.inverse();
      if (!inv) return null;
      svgPt.x = cx;
      svgPt.y = cy;
      return svgPt.matrixTransform(inv);
    };
    const toDataVal = (v, isLog) => {
      const raw = isLog ? Math.pow(10, v) : v;
      return String(Number(raw.toPrecision(5)));
    };

    svg.addEventListener("mouseenter", () => {
      const ctm = svg.getScreenCTM();
      cachedInvCtm = ctm ? ctm.inverse() : null;
    });
    const updateCrosshair = () => {
      moveRaf = 0;
      if (!showXhair) return;
      const loc = clientToSvg(lastX, lastY);
      if (!loc) return;
      const vx = loc.x, vy = loc.y;
      if (vx < m.ml || vx > m.ml + pw || vy < m.mt || vy > m.mt + ph) {
        xhair.style.display = "none";
        return;
      }
      const xv = m.xMin + ((vx - m.ml) / pw) * (m.xMax - m.xMin);
      const yv = m.yMin + ((m.mt + ph - vy) / ph) * (m.yMax - m.yMin);
      const xTxt = `${m.xName ? m.xName + "=" : ""}${fmtAxisVal(xv, m.xLog, 2)}${m.xUnit ? " " + m.xUnit : ""}`;
      const yTxt = `${m.yName ? m.yName + "=" : ""}${fmtAxisVal(yv, m.yLog, 2)}${m.yUnit ? " " + m.yUnit : ""}`;
      const readout = `${xTxt}, ${yTxt}`;
      const boxW = Math.min(pw - 8, Math.max(120, Math.round(readout.length * 6.0 + 16)));
      const boxX = m.ml + pw - boxW - 4;
      const vxS = vx.toFixed(1), vyS = vy.toFixed(1);
      vLine.setAttribute("x1", vxS); vLine.setAttribute("x2", vxS);
      hLine.setAttribute("y1", vyS); hLine.setAttribute("y2", vyS);
      rBox.setAttribute("x", boxX.toFixed(1)); rBox.setAttribute("width", String(boxW));
      rTxt.setAttribute("x", (boxX + boxW / 2).toFixed(1));
      rTxt.textContent = readout;
      xhair.style.display = "";
    };
    svg.addEventListener("mousemove", (ev) => {
      if (!showXhair) return;
      lastX = ev.clientX;
      lastY = ev.clientY;
      if (!moveRaf) moveRaf = requestAnimationFrame(updateCrosshair);
    });
    svg.addEventListener("mouseleave", () => {
      cachedInvCtm = null;
      if (moveRaf) { cancelAnimationFrame(moveRaf); moveRaf = 0; }
      xhair.style.display = "none";
      tipEl.classList.add("hidden");
      if (onHoverZ) onHoverZ(null);
    });

    // ---- Interactive Box-Zoom, Pan, Wheel-Zoom & Double-Click Reset ----
    if (!zoomCfg || typeof zoomCfg.onAxesChange !== "function") return;
    const hasX = zoomCfg.hasX !== false;
    const hasY = zoomCfg.hasY !== false;
    const zoomRect = mk("rect", {
      fill: "var(--accent-soft)",
      stroke: "var(--accent)",
      "stroke-width": "1.2",
      "stroke-dasharray": "4,2",
      "pointer-events": "none",
      display: "none",
    });
    svg.appendChild(zoomRect);

    const isPanMode = () => Boolean(zoomCfg.getPanMode?.());
    svg.style.cursor = isPanMode() ? "grab" : "crosshair";

    svg.addEventListener("mousedown", (ev) => {
      if (ev.button !== 0 && ev.button !== 1) return;
      const ctm = svg.getScreenCTM();
      cachedInvCtm = ctm ? ctm.inverse() : null;
      const start = clientToSvg(ev.clientX, ev.clientY);
      if (!start) return;
      if (start.x < m.ml || start.x > m.ml + pw || start.y < m.mt || start.y > m.mt + ph) return;

      const mode = (ev.button === 1 || ev.shiftKey || isPanMode()) ? "pan" : "box";
      ev.preventDefault();
      let moved = false;
      let cur = start;
      let panRaf = 0;
      const startXMin = m.xMin, startXMax = m.xMax, startYMin = m.yMin, startYMax = m.yMax;
      if (mode === "pan") document.body.style.cursor = "grabbing";

      const computePanAxes = (pt) => {
        const dx = pt.x - start.x;
        const dy = pt.y - start.y;
        const next = {};
        if (hasX) {
          const dDataX = -(dx / pw) * (startXMax - startXMin);
          next.xMin = toDataVal(startXMin + dDataX, m.xLog);
          next.xMax = toDataVal(startXMax + dDataX, m.xLog);
        }
        if (hasY) {
          const dDataY = (dy / ph) * (startYMax - startYMin);
          next.yMin = toDataVal(startYMin + dDataY, m.yLog);
          next.yMax = toDataVal(startYMax + dDataY, m.yLog);
        }
        return next;
      };

      const onMove = (me) => {
        const pt = clientToSvg(me.clientX, me.clientY);
        if (!pt) return;
        cur = mode === "pan"
          ? pt
          : {
              x: Math.max(m.ml, Math.min(m.ml + pw, pt.x)),
              y: Math.max(m.mt, Math.min(m.mt + ph, pt.y)),
            };
        const dx = cur.x - start.x;
        const dy = cur.y - start.y;
        if (!moved && Math.hypot(dx, dy) < 5) return;
        moved = true;
        xhair.style.display = "none";
        if (mode === "pan") {
          if (typeof zoomCfg.onLivePan === "function" && !panRaf) {
            panRaf = requestAnimationFrame(() => {
              panRaf = 0;
              zoomCfg.onLivePan(computePanAxes(cur));
            });
          }
        } else {
          const rx = hasX ? Math.min(start.x, cur.x) : m.ml;
          const ry = hasY ? Math.min(start.y, cur.y) : m.mt;
          const rw = hasX ? Math.abs(cur.x - start.x) : pw;
          const rh = hasY ? Math.abs(cur.y - start.y) : ph;
          zoomRect.setAttribute("x", rx.toFixed(1));
          zoomRect.setAttribute("y", ry.toFixed(1));
          zoomRect.setAttribute("width", rw.toFixed(1));
          zoomRect.setAttribute("height", rh.toFixed(1));
          zoomRect.setAttribute("display", "");
        }
      };

      const onUp = () => {
        document.removeEventListener("mousemove", onMove);
        document.removeEventListener("mouseup", onUp);
        if (panRaf) { cancelAnimationFrame(panRaf); panRaf = 0; }
        zoomRect.setAttribute("display", "none");
        document.body.style.cursor = "";
        svg.style.cursor = isPanMode() ? "grab" : "crosshair";
        if (!moved) return;
        suppressNextClick = true;
        if (mode === "pan") {
          zoomCfg.onAxesChange(computePanAxes(cur));
        } else {
          const next = {};
          const x0 = Math.min(start.x, cur.x), x1 = Math.max(start.x, cur.x);
          const y0 = Math.min(start.y, cur.y), y1 = Math.max(start.y, cur.y);
          if (hasX && (x1 - x0) >= 8) {
            next.xMin = toDataVal(startXMin + ((x0 - m.ml) / pw) * (startXMax - startXMin), m.xLog);
            next.xMax = toDataVal(startXMin + ((x1 - m.ml) / pw) * (startXMax - startXMin), m.xLog);
          }
          if (hasY && (y1 - y0) >= 8) {
            next.yMin = toDataVal(startYMin + ((m.mt + ph - y1) / ph) * (startYMax - startYMin), m.yLog);
            next.yMax = toDataVal(startYMin + ((m.mt + ph - y0) / ph) * (startYMax - startYMin), m.yLog);
          }
          if (Object.keys(next).length) zoomCfg.onAxesChange(next);
        }
      };

      document.addEventListener("mousemove", onMove);
      document.addEventListener("mouseup", onUp);
    });

    // Wheel zoom centered at cursor (Ctrl+Wheel stays reserved for panel zoom)
    svg.addEventListener("wheel", (ev) => {
      if (ev.ctrlKey) return;
      const ctm = svg.getScreenCTM();
      cachedInvCtm = ctm ? ctm.inverse() : null;
      const loc = clientToSvg(ev.clientX, ev.clientY);
      if (!loc || loc.x < m.ml || loc.x > m.ml + pw || loc.y < m.mt || loc.y > m.mt + ph) return;
      ev.preventDefault();
      ev.stopPropagation();
      const factor = ev.deltaY < 0 ? 0.82 : 1.22;
      const next = {};
      if (hasX) {
        const fx = (loc.x - m.ml) / pw;
        const cx = m.xMin + fx * (m.xMax - m.xMin);
        const spanX = (m.xMax - m.xMin) * factor;
        next.xMin = toDataVal(cx - fx * spanX, m.xLog);
        next.xMax = toDataVal(cx + (1 - fx) * spanX, m.xLog);
      }
      if (hasY) {
        const fy = (m.mt + ph - loc.y) / ph;
        const cy = m.yMin + fy * (m.yMax - m.yMin);
        const spanY = (m.yMax - m.yMin) * factor;
        next.yMin = toDataVal(cy - fy * spanY, m.yLog);
        next.yMax = toDataVal(cy + (1 - fy) * spanY, m.yLog);
      }
      if (Object.keys(next).length) zoomCfg.onAxesChange(next);
    }, { passive: false });

    svg.addEventListener("dblclick", (ev) => {
      ev.preventDefault();
      if (typeof zoomCfg.onReset === "function") zoomCfg.onReset();
    });
  }

  // ---- 9. Powder XRD Bragg Reflection Simulator ----
  const XRD_ANODES = {
    Cu: { label: "Cu Kα1", lambda: 1.54059 },
    Mo: { label: "Mo Kα1", lambda: 0.70932 },
    Co: { label: "Co Kα1", lambda: 1.78900 },
    Cr: { label: "Cr Kα1", lambda: 2.28973 },
    Fe: { label: "Fe Kα1", lambda: 1.93604 },
  };
  const XRD_BASES = {
    FCC: [[0,0,0],[0,0.5,0.5],[0.5,0,0.5],[0.5,0.5,0]],
    BCC: [[0,0,0],[0.5,0.5,0.5]],
    DIA: [[0,0,0],[0,0.5,0.5],[0.5,0,0.5],[0.5,0.5,0],[0.25,0.25,0.25],[0.25,0.75,0.75],[0.75,0.25,0.75],[0.75,0.75,0.25]],
    SC:  [[0,0,0]],
    HCP: [[1/3,2/3,0.25],[2/3,1/3,0.75]],
    DHCP: [[0,0,0],[0,0,0.5],[1/3,2/3,0.25],[2/3,1/3,0.75]],
    GRAPHITE: [[0,0,0],[0,0,0.5],[1/3,2/3,0],[2/3,1/3,0.5]],
    BCT: [[0,0,0],[0.5,0.5,0.5]],
    BSN: [[0,0,0],[0,0.5,0.25],[0.5,0.5,0.5],[0.5,0,0.75]],
  };

  function getXrdCrystalModel(e) {
    if (!e || !e.lattice_constant || !e.space_group_hm) return null;
    const hm = e.space_group_hm;
    const a = Number(e.lattice_constant);
    const ca = Number(e.lattice_c_over_a || 0);
    if (hm === "Fm-3m") return { kind: "FCC", metric: "cubic", a, c: a, basis: XRD_BASES.FCC };
    if (hm === "Im-3m") return { kind: "BCC", metric: "cubic", a, c: a, basis: XRD_BASES.BCC };
    if (hm === "Fd-3m") return { kind: "Diamond", metric: "cubic", a, c: a, basis: XRD_BASES.DIA };
    if (hm === "Pm-3m") return { kind: "SC", metric: "cubic", a, c: a, basis: XRD_BASES.SC };
    if (hm === "P63/mmc" && ca > 0) {
      if (e.symbol === "C") return { kind: "Graphite 2H", metric: "hex", a, c: a * ca, basis: XRD_BASES.GRAPHITE };
      if (e.lattice_structure === "DHCP" || ca > 2.5) return { kind: "DHCP", metric: "hex", a, c: a * ca, basis: XRD_BASES.DHCP };
      return { kind: "HCP", metric: "hex", a, c: a * ca, basis: XRD_BASES.HCP };
    }
    if (hm === "I4/mmm" && ca > 0) return { kind: "BCT", metric: "tet", a, c: a * ca, basis: XRD_BASES.BCT };
    if (hm === "I41/amd" && ca > 0) return { kind: "β-Sn", metric: "tet", a, c: a * ca, basis: XRD_BASES.BSN };
    return null;
  }

  function thomasFermiFormFactor(Z, s) {
    const aTF = 0.88534 * 0.529177 / Math.cbrt(Math.max(1, Z));
    const ai = [0.35, 0.55, 0.10];
    const bi = [0.3, 1.2, 6.0];
    let sum = 0;
    const q = 4 * Math.PI * s * aTF;
    for (let i = 0; i < 3; i++) {
      const r = q / bi[i];
      sum += ai[i] / (1 + r * r);
    }
    return Z * sum;
  }

  function debyeBfactor(e) {
    const A = Number(e.atomic_weight || 50);
    const td = Number(e.debye_temperature || 300);
    if (A <= 0 || td <= 0) return 0.5;
    const T = 298.15;
    const x = td / T;
    let phi = 1;
    if (x > 0.05) {
      const steps = 16, dx = x / steps;
      let sum = 0;
      for (let i = 1; i <= steps; i++) {
        const u = (i - 0.5) * dx;
        sum += u / (Math.exp(u) - 1);
      }
      phi = (sum * dx) / x;
    }
    return Math.min(4.0, Math.max(0.05, (11492.4 * T / (A * td * td)) * (phi + x / 4)));
  }

  function computeXrdPeaks(e, lambda, ttMin, ttMax) {
    const model = getXrdCrystalModel(e);
    if (!model) return null;
    const { metric, a, c, basis } = model;
    const dInvMax = (2 * Math.sin((Math.min(170, ttMax + 1) * Math.PI) / 360)) / lambda;
    const hMax = Math.min(12, Math.floor(a * dInvMax) + 1);
    const lMax = Math.min(16, Math.floor((metric === "cubic" ? a : c) * dInvMax) + 1);
    const B = debyeBfactor(e);
    const buckets = [];

    for (let h = -hMax; h <= hMax; h++) {
      for (let k = -hMax; k <= hMax; k++) {
        for (let l = -lMax; l <= lMax; l++) {
          if (h === 0 && k === 0 && l === 0) continue;
          let dInv2;
          if (metric === "cubic") dInv2 = (h * h + k * k + l * l) / (a * a);
          else if (metric === "hex") dInv2 = (4 / 3) * (h * h + h * k + k * k) / (a * a) + (l * l) / (c * c);
          else dInv2 = (h * h + k * k) / (a * a) + (l * l) / (c * c);
          const dInv = Math.sqrt(dInv2);
          if (dInv > dInvMax) continue;
          const sinT = 0.5 * lambda * dInv;
          if (sinT <= 0 || sinT >= 0.999) continue;
          const tt = (2 * Math.asin(sinT) * 180) / Math.PI;
          if (tt < ttMin - 1 || tt > ttMax + 1) continue;

          let re = 0, im = 0;
          for (let j = 0; j < basis.length; j++) {
            const ang = 2 * Math.PI * (h * basis[j][0] + k * basis[j][1] + l * basis[j][2]);
            re += Math.cos(ang);
            im += Math.sin(ang);
          }
          const f2 = re * re + im * im;
          if (f2 < 1e-6) continue;

          const d = 1 / dInv;
          let hit = null;
          for (let i = 0; i < buckets.length; i++) {
            if (Math.abs(buckets[i].d - d) < 1e-3) { hit = buckets[i]; break; }
          }
          if (hit) {
            hit.mult += 1;
            hit.f2sum += f2;
          } else {
            const bestH = Math.abs(h), bestK = Math.abs(k), bestL = Math.abs(l);
            buckets.push({ d, tt, sinT, mult: 1, f2sum: f2, hkl: `${bestH}${bestK}${bestL}`, rawH: h, rawK: k, rawL: l });
          }
        }
      }
    }

    for (const pk of buckets) {
      const th = (pk.tt * Math.PI) / 360;
      const s = pk.sinT / lambda;
      const ff = thomasFermiFormFactor(e.z, s);
      const dw = Math.exp(-2 * B * s * s);
      const lp = (1 + Math.pow(Math.cos(2 * th), 2)) / (Math.sin(th) * Math.sin(th) * Math.cos(th));
      pk.intensity = pk.f2sum * ff * ff * dw * lp;
      if (metric === "cubic") {
        const arr = [Math.abs(pk.rawH), Math.abs(pk.rawK), Math.abs(pk.rawL)].sort((x, y) => y - x);
        pk.hkl = arr.join("");
      }
    }
    const maxI = Math.max(1e-12, ...buckets.map((p) => p.intensity));
    buckets.forEach((p) => { p.rel = (p.intensity / maxI) * 100; });
    buckets.sort((x, y) => x.tt - y.tt);
    return { model, peaks: buckets };
  }

  function renderPowderXRD(elems, opts = {}, w = 560, h = 250) {
    const anodeKey = XRD_ANODES[opts.anode] ? opts.anode : "Cu";
    const { label: anodeLabel, lambda } = XRD_ANODES[anodeKey];
    const fwhm = Math.max(0.15, Math.min(1.5, Number(opts.fwhm) || 0.35));
    const ttMin = opts.twoThetaMin != null ? Number(opts.twoThetaMin) : 10;
    const ttMax = opts.twoThetaMax != null ? Number(opts.twoThetaMax) : 90;

    const pool = elems.map((e) => ({ e, res: computeXrdPeaks(e, lambda, ttMin, ttMax) })).filter((x) => x.res && x.res.peaks.length).slice(0, 4);
    if (!pool.length) {
      return `<div class="empty-hint">Simulated Powder XRD supports 73 high-symmetry elements (FCC, BCC, HCP, DHCP, Diamond, SC, Graphite, BCT, β-Sn).<br/>Try selecting <strong>Fe, Cu, Al, Si, Ti, Zn, C, In, Sn,</strong> or <strong>La</strong>.</div>`;
    }

    const ml = 50, mr = 16, mt = 18, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const nOff = pool.length;
    const bandH = ph / nOff;
    const sx = (tt) => ml + ((tt - ttMin) / (ttMax - ttMin)) * pw;

    let gridInner = ticksHtml(ml, mt, pw, ph, ttMin, ttMax, 0, 100, (v) => `${v.toFixed(0)}°`, (v) => `${Math.round(v)}`);
    let inner = "";
    const legend = [];
    const halfW = fwhm / 2;
    const sigma = fwhm / (2 * Math.sqrt(2 * Math.log(2)));
    const N = 260;

    pool.forEach(({ e, res }, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const baseY = mt + (idx + 1) * bandH - (nOff > 1 ? 6 : 2);
      const scaleY = (nOff > 1 ? bandH * 0.78 : ph * 0.88) / 100;
      const pts = [];
      for (let i = 0; i <= N; i++) {
        const tt = ttMin + (i / N) * (ttMax - ttMin);
        let yv = 0;
        for (let j = 0; j < res.peaks.length; j++) {
          const pk = res.peaks[j];
          const dt = tt - pk.tt;
          if (Math.abs(dt) > fwhm * 6) continue;
          const g = Math.exp(-(dt * dt) / (2 * sigma * sigma));
          const lor = 1 / (1 + (dt / halfW) * (dt / halfW));
          yv += pk.rel * (0.5 * g + 0.5 * lor);
        }
        pts.push(`${sx(tt).toFixed(1)},${(baseY - Math.min(108, yv) * scaleY).toFixed(1)}`);
      }
      if (nOff > 1) {
        inner += `<line x1="${ml}" y1="${baseY.toFixed(1)}" x2="${ml + pw}" y2="${baseY.toFixed(1)}" stroke="var(--border)" stroke-width="0.8"/>`;
      }
      inner += `<polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="1.8"/>`;

      // Interactive Bragg ticks + top (hkl) labels
      const labeled = [];
      for (const pk of res.peaks) {
        if (pk.tt < ttMin || pk.tt > ttMax) continue;
        const x = sx(pk.tt);
        const tip = `${e.symbol} (${pk.hkl}) · 2θ=${pk.tt.toFixed(2)}° · d=${pk.d.toFixed(3)} Å · I=${pk.rel.toFixed(1)}% · mult=${pk.mult}`;
        inner += `<line class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x1="${x.toFixed(1)}" y1="${baseY.toFixed(1)}" x2="${x.toFixed(1)}" y2="${(baseY - pk.rel * scaleY).toFixed(1)}" stroke="${col}" stroke-width="3" opacity="0.01" style="cursor:pointer"/>`;
        if (pk.rel >= (nOff > 1 ? 18 : 8)) {
          const tooClose = labeled.some((lx) => Math.abs(lx - x) < 26);
          if (!tooClose) {
            labeled.push(x);
            const ly = Math.max(mt + 9, baseY - pk.rel * scaleY - 3);
            inner += `<text x="${x.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle" fill="${col}" font-size="8.5" font-weight="600" pointer-events="none">(${pk.hkl})</text>`;
          }
        }
      }
      const cTxt = res.model.metric === "cubic" ? `a=${res.model.a}Å` : `a=${res.model.a}, c=${res.model.c.toFixed(2)}Å`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol} ${res.model.kind} (${cTxt})</span>`);
    });

    legend.push(`<span class="diag-leg-item" style="color:var(--text-muted)">${anodeLabel} (λ=${lambda.toFixed(4)} Å)</span>`);
    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "2θ (deg)", "Intensity (a.u.)", gridInner, { xMin: ttMin, xMax: ttMax, yMin: 0, yMax: 100, xName: "2θ", xUnit: "°", yName: "I" }, inner)}`;
  }

  // ---- 10. Characteristic X-ray Spectrum & Moseley's Law ----
  function renderXraySpectrum(elems, allElems, selectedSet, opts = {}, w = 560, h = 250) {
    const mode = opts.mode === "moseley" ? "moseley" : "spectrum";
    if (mode === "moseley") {
      const series = [
        ["xray_k_edge", "K-edge", "#EF4444"],
        ["xray_kb1", "Kβ1", "#F59E0B"],
        ["xray_ka1", "Kα1", "#3B82F6"],
        ["xray_l3_edge", "L₃-edge", "#A855F7"],
        ["xray_la1", "Lα1", "#10B981"],
      ];
      const ml = 54, mr = 16, mt = 14, mb = 36;
      const pw = w - ml - mr, ph = h - mt - mb;
      let maxSqrt = 1;
      allElems.forEach((e) => series.forEach(([k]) => { if (e[k] > 0) maxSqrt = Math.max(maxSqrt, Math.sqrt(e[k])); }));
      const sx = (z) => ml + (z / 100) * pw;
      const sy = (sq) => mt + ph - (sq / (maxSqrt * 1.06)) * ph;

      const gridInner = ticksHtml(ml, mt, pw, ph, 0, 100, 0, maxSqrt * 1.06, (v) => `${Math.round(v)}`, (v) => v.toFixed(1));
      let inner = "";
      series.forEach(([key, lbl, col]) => {
        const pts = allElems.filter((e) => e[key] > 0).sort((a, b) => a.z - b.z);
        if (pts.length > 1) {
          inner += `<polyline points="${pts.map((e) => `${sx(e.z).toFixed(1)},${sy(Math.sqrt(e[key])).toFixed(1)}`).join(" ")}" fill="none" stroke="${col}" stroke-width="1.5" opacity="0.8"/>`;
        }
        for (const e of pts) {
          const sel = selectedSet.has(e.z);
          const tip = `${e.symbol} (Z=${e.z}) ${lbl}: ${e[key]} keV (√E=${Math.sqrt(e[key]).toFixed(2)})`;
          inner += `<circle class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" cx="${sx(e.z).toFixed(1)}" cy="${sy(Math.sqrt(e[key])).toFixed(1)}" r="${sel ? 4.2 : 2.1}" fill="${col}" ${sel ? 'stroke="#fff" stroke-width="1.2"' : 'opacity="0.72"'} style="cursor:pointer"/>`;
        }
      });
      const legend = series.map(([, lbl, col]) => `<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${lbl}</span>`).join("");
      return `<div class="diag-legend"><strong>Moseley's Law (√E vs Z)</strong> ${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, "Atomic Number (Z)", "√E (keV¹/²)", gridInner, { xMin: 0, xMax: 100, yMin: 0, yMax: maxSqrt * 1.06, xName: "Z", yName: "√E" }, inner)}`;
    }

    const pool = elems.filter((e) => e.xray_ka1 || e.xray_k_edge || e.xray_la1).slice(0, 4);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements with X-ray data (Li–Am) to view emission lines &amp; absorption edges.</div>`;
    }
    const logX = Boolean(opts.logX);
    const eVals = [];
    pool.forEach((e) => ["xray_ka1", "xray_kb1", "xray_la1", "xray_k_edge", "xray_l3_edge"].forEach((k) => { if (e[k] > 0) eVals.push(e[k]); }));
    const rawMin = Math.min(...eVals), rawMax = Math.max(...eVals);
    const xMin = logX ? Math.log10(rawMin * 0.7) : Math.max(0, rawMin * 0.65);
    const xMax = logX ? Math.log10(rawMax * 1.35) : rawMax * 1.2;
    const ml = 50, mr = 16, mt = 18, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const tx = (v) => (logX ? Math.log10(v) : v);
    const sx = (v) => ml + ((tx(v) - xMin) / (xMax - xMin || 1)) * pw;
    const sy = (u) => mt + ph - (u / 1.15) * ph;

    const gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, 0, 1.15, (v) => fmtAxisVal(v, logX), (v) => v.toFixed(1));
    let inner = "";
    const legend = [];

    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      // Photoabsorption edge curve (mu ~ E^-3 with step jumps at L3 and K edges)
      const curvePts = [];
      const steps = 110;
      for (let i = 0; i <= steps; i++) {
        const xv = logX ? Math.pow(10, xMin + (i / steps) * (xMax - xMin)) : xMin + (i / steps) * (xMax - xMin);
        if (xv <= 0.01) continue;
        let amp = 0.06;
        if (e.xray_k_edge && xv >= e.xray_k_edge) amp = 0.92 * Math.pow(e.xray_k_edge / xv, 2.5) + 0.06;
        else if (e.xray_l3_edge && xv >= e.xray_l3_edge) amp = 0.42 * Math.pow(e.xray_l3_edge / xv, 2.5) + 0.05;
        else if (e.xray_k_edge) amp = Math.min(0.32, 0.08 * Math.pow(e.xray_k_edge / Math.max(xv, 0.05), 1.0));
        curvePts.push(`${sx(xv).toFixed(1)},${sy(Math.min(1.08, amp)).toFixed(1)}`);
      }
      if (curvePts.length > 1) {
        inner += `<polyline points="${curvePts.join(" ")}" fill="none" stroke="${col}" stroke-width="1.3" opacity="0.48"/>`;
      }
      const marks = [
        ["xray_ka1", "Kα1", 1.0, false],
        ["xray_kb1", "Kβ1", 0.28, true],
        ["xray_la1", "Lα1", 0.62, false],
        ["xray_k_edge", "K-edge", 1.05, true],
        ["xray_l3_edge", "L₃", 0.48, true],
      ];
      marks.forEach(([k, lbl, ht, dashed]) => {
        if (!e[k]) return;
        const x = sx(e[k]);
        const tip = `${e.symbol} ${lbl}: ${e[k]} keV`;
        inner += `<line class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x1="${x.toFixed(1)}" y1="${sy(0).toFixed(1)}" x2="${x.toFixed(1)}" y2="${sy(ht).toFixed(1)}" stroke="${col}" stroke-width="${dashed ? 1.4 : 2.3}" ${dashed ? 'stroke-dasharray="3,2"' : ""} style="cursor:pointer"/>`;
        if (pool.length <= 2 || lbl === "Kα1" || lbl === "K-edge") {
          inner += `<text x="${x.toFixed(1)}" y="${(sy(ht) - 3).toFixed(1)}" text-anchor="middle" fill="${col}" font-size="8.5" font-weight="600" pointer-events="none">${e.symbol} ${lbl}</text>`;
        }
      });
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol} (Kα1 ${e.xray_ka1 ?? "—"}, K-edge ${e.xray_k_edge ?? "—"} keV)</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, `Photon Energy (keV${logX ? ", log" : ""})`, "Norm. Intensity / μ(E)", gridInner, { xMin, xMax, yMin: 0, yMax: 1.15, xLog: logX, xName: "E", xUnit: "keV" }, inner)}`;
  }

  // ---- 11. Interactive Atomic Emission & Absorption Spectrum Strip ----
  function wavelengthToRgb(nm) {
    let r = 0, g = 0, b = 0;
    if (nm < 380) { r = 0.55; g = 0.25; b = 0.95; }
    else if (nm < 440) { r = -(nm - 440) / 60; g = 0; b = 1; }
    else if (nm < 490) { r = 0; g = (nm - 440) / 50; b = 1; }
    else if (nm < 510) { r = 0; g = 1; b = -(nm - 510) / 20; }
    else if (nm < 580) { r = (nm - 510) / 70; g = 1; b = 0; }
    else if (nm < 645) { r = 1; g = -(nm - 645) / 65; b = 0; }
    else if (nm <= 780) { r = 1; g = 0; b = 0; }
    else { r = 0.65; g = 0.08; b = 0.08; }
    let f = 1.0;
    if (nm < 380) f = 0.55;
    else if (nm < 420) f = 0.35 + 0.65 * (nm - 380) / 40;
    else if (nm > 700 && nm <= 780) f = 0.35 + 0.65 * (780 - nm) / 80;
    else if (nm > 780) f = 0.48;
    const to255 = (c) => Math.round(Math.max(0, Math.min(255, Math.pow(c * f, 0.85) * 255)));
    return `rgb(${to255(r)},${to255(g)},${to255(b)})`;
  }

  function decodeEmissionLines(e) {
    if (!Array.isArray(e?.emission_lines)) return [];
    return e.emission_lines.map((code) => ({ nm: Math.floor(code / 10) / 10, rel: code % 10 })).sort((a, b) => a.nm - b.nm);
  }

  function renderEmissionSpectrum(elems, opts = {}, w = 560, h = 250) {
    const mode = opts.mode === "absorption" ? "absorption" : "emission";
    const range = opts.range === "uvvis" ? "uvvis" : "vis";
    const lMin = range === "uvvis" ? 200 : 380;
    const lMax = range === "uvvis" ? 800 : 780;

    const pool = elems.filter((e) => Array.isArray(e.emission_lines) && e.emission_lines.length).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements with NIST emission lines (H–U) to render spectral strips (e.g. H, He, Na, Hg, Ne, Cu).</div>`;
    }

    const ml = 54, mr = 18, mt = 24, mb = 34;
    const pw = w - ml - mr, ph = h - mt - mb;
    const sx = (nm) => ml + ((nm - lMin) / (lMax - lMin)) * pw;
    const stripGap = pool.length > 1 ? 6 : 0;
    const stripH = Math.max(18, (ph - stripGap * (pool.length - 1)) / pool.length);

    const gid = `lpt-spec-${++clipSeq}`;
    let defs = "";
    if (mode === "absorption") {
      const stops = [];
      for (let i = 0; i <= 16; i++) {
        const lam = lMin + (i / 16) * (lMax - lMin);
        stops.push(`<stop offset="${((i / 16) * 100).toFixed(1)}%" stop-color="${wavelengthToRgb(lam)}"/>`);
      }
      defs = `<defs><linearGradient id="${gid}" x1="0" y1="0" x2="1" y2="0">${stops.join("")}</linearGradient></defs>`;
    }

    let inner = defs;
    // Bottom nm ticks + top eV ticks
    const nx = 6;
    for (let i = 0; i <= nx; i++) {
      const f = i / nx;
      const lam = lMin + f * (lMax - lMin);
      const x = ml + f * pw;
      inner += `<text x="${x.toFixed(1)}" y="${mt + ph + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="10">${Math.round(lam)}</text>`;
      inner += `<text x="${x.toFixed(1)}" y="${mt - 7}" text-anchor="middle" fill="var(--text-muted)" font-size="9">${(1239.84 / lam).toFixed(2)} eV</text>`;
    }

    const legend = [];
    pool.forEach((e, idx) => {
      const y0 = mt + idx * (stripH + stripGap);
      inner += `<rect x="${ml}" y="${y0.toFixed(1)}" width="${pw}" height="${stripH.toFixed(1)}" rx="3" fill="${mode === "absorption" ? `url(#${gid})` : "#080B12"}" stroke="var(--border-strong)" stroke-width="0.9"/>`;
      inner += `<text x="${ml - 7}" y="${(y0 + stripH / 2 + 4).toFixed(1)}" text-anchor="end" fill="var(--text)" font-size="11" font-weight="700">${e.symbol}</text>`;
      const lines = decodeEmissionLines(e);
      lines.forEach((ln) => {
        if (ln.nm < lMin || ln.nm > lMax) return;
        const x = sx(ln.nm);
        const col = mode === "absorption" ? "#080B12" : wavelengthToRgb(ln.nm);
        const sw = Math.max(1.2, (ln.rel / 9) * 3.8);
        const tip = `${e.symbol}: ${ln.nm.toFixed(1)} nm (${(1239.84 / ln.nm).toFixed(2)} eV) · Rel I=${ln.rel}/9${e.flame_color ? ` · Flame: ${e.flame_color}` : ""}`;
        if (mode === "emission") {
          inner += `<line x1="${x.toFixed(1)}" y1="${(y0 + 1).toFixed(1)}" x2="${x.toFixed(1)}" y2="${(y0 + stripH - 1).toFixed(1)}" stroke="${col}" stroke-width="${(sw + 3.2).toFixed(1)}" opacity="0.26" pointer-events="none"/>`;
        }
        inner += `<line class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x1="${x.toFixed(1)}" y1="${(y0 + 1).toFixed(1)}" x2="${x.toFixed(1)}" y2="${(y0 + stripH - 1).toFixed(1)}" stroke="${col}" stroke-width="${sw.toFixed(1)}" opacity="${(0.45 + 0.55 * (ln.rel / 9)).toFixed(2)}" style="cursor:pointer"/>`;
      });
      legend.push(`<span class="diag-leg-item"><strong>${e.symbol}</strong>${e.flame_color ? ` (${esc(e.flame_color)})` : ""}</span>`);
    });

    return `<div class="diag-legend">${legend.join("")}<span class="diag-leg-item" style="color:var(--text-muted)">${mode === "emission" ? "Emission" : "Absorption (Fraunhofer)"} · NIST ASD</span></div><svg viewBox="0 0 ${w} ${h}" class="diag-svg" preserveAspectRatio="xMidYMid meet">${inner}<text x="${ml + pw / 2}" y="${h - 6}" text-anchor="middle" fill="var(--text-muted)" font-size="11" font-weight="600">Wavelength λ (nm)</text></svg>`;
  }

  // ---- 12. NMR Spectrometer Larmor Frequency & Receptivity Chart ----
  function renderNMRReference(elems, allElems, opts = {}, w = 560, h = 250) {
    const B0 = Number(opts.fieldT) || 11.7433;
    const nuH = 42.577 * B0;
    let pool = elems.filter((e) => e.nmr_gamma != null && e.nmr_receptivity > 0).slice(0, 6);
    if (!pool.length) {
      pool = ["H", "F", "P", "C", "N"].map((s) => allElems.find((e) => e.symbol === s)).filter(Boolean);
    }
    if (!pool.length) return `<div class="empty-hint">Select NMR-active elements (e.g. H, C, N, F, P, Na, Al) to inspect Larmor frequencies &amp; receptivity.</div>`;

    const ml = 88, mr = 22, mt = 20, mb = 28;
    const pw = w - ml - mr;
    const rulerY = mt + 26;
    const sxFreq = (f) => ml + (Math.min(nuH * 1.03, f) / (nuH * 1.03)) * pw;

    let inner = `<text x="${ml}" y="${mt - 4}" fill="var(--text-muted)" font-size="9.5" font-weight="600">RF Larmor Frequency at ${B0.toFixed(2)} T (${Math.round(nuH)} MHz ¹H)</text>`;
    inner += `<line x1="${ml}" y1="${rulerY}" x2="${ml + pw}" y2="${rulerY}" stroke="var(--border-strong)" stroke-width="1.5"/>`;
    for (let i = 0; i <= 5; i++) {
      const f = (i / 5) * nuH;
      const x = sxFreq(f);
      inner += `<line x1="${x.toFixed(1)}" y1="${rulerY - 4}" x2="${x.toFixed(1)}" y2="${rulerY + 4}" stroke="var(--border-strong)" stroke-width="1"/>`;
      inner += `<text x="${x.toFixed(1)}" y="${rulerY + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="8.5">${Math.round(f)}</text>`;
    }

    // Top markers
    pool.forEach((e) => {
      const nu = Math.abs(e.nmr_gamma) * B0;
      const col = e.nmr_active === "Spin-1/2" ? "#2563EB" : "#D97706";
      const x = sxFreq(nu);
      const iso = (e.nmr_isotope || e.symbol).split(" ")[0];
      const negTag = e.nmr_gamma < 0 ? " (−γ)" : "";
      const tip = `${iso}: ν₀=${nu.toFixed(2)} MHz · γ/2π=${e.nmr_gamma} MHz/T · Dc=${e.nmr_receptivity}${e.nmr_quadrupole != null ? ` · Q=${e.nmr_quadrupole} fm²` : ""}`;
      inner += `<line class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x1="${x.toFixed(1)}" y1="${rulerY - 14}" x2="${x.toFixed(1)}" y2="${rulerY + 2}" stroke="${col}" stroke-width="2.4" ${e.nmr_gamma < 0 ? 'stroke-dasharray="2,2"' : ""} style="cursor:pointer"/>`;
      inner += `<text x="${x.toFixed(1)}" y="${rulerY - 17}" text-anchor="middle" fill="${col}" font-size="8.5" font-weight="700" pointer-events="none">${esc(iso + negTag)}</text>`;
    });

    // Bottom horizontal log10 receptivity bar chart
    const barTop = rulerY + 30;
    const barAreaH = h - barTop - mb;
    const rowH = Math.min(28, barAreaH / pool.length);
    const lMin = -3, lMax = 4.2;
    const sxRec = (lr) => ml + ((Math.max(lMin, Math.min(lMax, lr)) - lMin) / (lMax - lMin)) * pw;
    const xC13 = sxRec(0);
    inner += `<line x1="${xC13.toFixed(1)}" y1="${barTop - 4}" x2="${xC13.toFixed(1)}" y2="${barTop + rowH * pool.length + 2}" stroke="var(--text-muted)" stroke-dasharray="3,3" stroke-width="1"/>`;
    inner += `<text x="${xC13.toFixed(1)}" y="${barTop + rowH * pool.length + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="8.5">¹³C = 1</text>`;
    inner += `<text x="${sxRec(-3).toFixed(1)}" y="${barTop + rowH * pool.length + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="8.5">10⁻³</text>`;
    inner += `<text x="${sxRec(3).toFixed(1)}" y="${barTop + rowH * pool.length + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="8.5">10³</text>`;

    pool.forEach((e, idx) => {
      const y = barTop + idx * rowH;
      const bh = Math.max(8, rowH - 7);
      const col = e.nmr_active === "Spin-1/2" ? "#2563EB" : "#D97706";
      const iso = (e.nmr_isotope || e.symbol).split(" ")[0];
      const nu = Math.abs(e.nmr_gamma) * B0;
      const bx = sxRec(Math.log10(Math.max(1e-4, e.nmr_receptivity)));
      const tip = `${e.nmr_isotope || e.symbol} · ν₀=${nu.toFixed(2)} MHz · Dc=${e.nmr_receptivity}${e.nmr_quadrupole != null ? ` · Q=${e.nmr_quadrupole} fm²` : ""}`;
      inner += `<text x="${ml - 6}" y="${(y + bh / 2 + 3).toFixed(1)}" text-anchor="end" fill="var(--text)" font-size="9.5" font-weight="600">${esc(iso)}</text>`;
      inner += `<rect class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x="${ml}" y="${y.toFixed(1)}" width="${Math.max(3, bx - ml).toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="${col}" opacity="0.82" style="cursor:pointer"/>`;
      const meta = `${nu.toFixed(1)} MHz · Dc=${fmtAxisVal(e.nmr_receptivity)}`;
      inner += `<text x="${Math.min(ml + pw - 2, bx + 5).toFixed(1)}" y="${(y + bh / 2 + 3).toFixed(1)}" text-anchor="${bx > ml + pw - 85 ? "end" : "start"}" fill="var(--text-muted)" font-size="8.5" pointer-events="none">${esc(meta)}</text>`;
    });

    const legend = `<span class="diag-leg-item"><span class="diag-dot" style="background:#2563EB"></span>Spin-1/2</span><span class="diag-leg-item"><span class="diag-dot" style="background:#D97706"></span>Quadrupolar</span><span class="diag-leg-item">Dashed = negative γ (inverted NOE)</span>`;
    return `<div class="diag-legend">${legend}</div><svg viewBox="0 0 ${w} ${h}" class="diag-svg" preserveAspectRatio="xMidYMid meet">${inner}<text x="${ml + pw / 2}" y="${h - 4}" text-anchor="middle" fill="var(--text-muted)" font-size="10.5" font-weight="600">Relative Receptivity Dᶜ (log₁₀, ¹³C = 1)</text></svg>`;
  }

  // ---- 13. Nuclear Binding Energy Curve & Natural Isotope Mass Spectrum ----
  function renderNuclearView(elems, allElems, selectedSet, opts = {}, w = 560, h = 250) {
    const mode = opts.mode === "isotopes" ? "isotopes" : "binding";
    if (mode === "isotopes") {
      const pool = elems.slice(0, 4);
      if (!pool.length) return `<div class="empty-hint">Select elements to inspect natural isotope abundance mass spectra.</div>`;
      const ml = 46, mr = 14, mt = 18, mb = 34;
      const pw = w - ml - mr, ph = h - mt - mb;
      const colsN = pool.length <= 2 ? pool.length : 2;
      const rowsN = Math.ceil(pool.length / colsN);
      const cellW = pw / colsN, cellH = ph / rowsN;
      let inner = "";
      pool.forEach((e, idx) => {
        const cr = Math.floor(idx / colsN), cc = idx % colsN;
        const x0 = ml + cc * cellW + 10, y0 = mt + cr * cellH + 14;
        const cw = cellW - 22, ch = cellH - 28;
        inner += `<rect x="${x0.toFixed(1)}" y="${y0.toFixed(1)}" width="${cw.toFixed(1)}" height="${ch.toFixed(1)}" fill="var(--surface-alt)" stroke="var(--border)" rx="3"/>`;
        inner += `<text x="${(x0 + cw / 2).toFixed(1)}" y="${(y0 - 4).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="10" font-weight="700">${e.symbol} (Z=${e.z})</text>`;
        const raw = e.stable_isotopes_abundances || "";
        const parsed = [];
        const re = /(\d+)\s*\(([0-9.]+)%\)/g;
        let m;
        while ((m = re.exec(raw)) !== null) parsed.push({ A: Number(m[1]), ab: Number(m[2]) });
        if (!parsed.length) {
          inner += `<text x="${(x0 + cw / 2).toFixed(1)}" y="${(y0 + ch / 2 + 3).toFixed(1)}" text-anchor="middle" fill="var(--text-muted)" font-size="9">Radioactive (no stable isotopes)</text>`;
          return;
        }
        parsed.sort((a, b) => a.A - b.A);
        const bw = Math.min(26, (cw - 16) / parsed.length);
        const maxAb = Math.max(10, ...parsed.map((p) => p.ab));
        parsed.forEach((p, j) => {
          const cx = x0 + 8 + ((j + 0.5) / parsed.length) * (cw - 16);
          const bh = (p.ab / (maxAb * 1.15)) * (ch - 14);
          const by = y0 + ch - bh;
          const col = PALETTE[idx % PALETTE.length];
          const tip = `${p.A}${e.symbol}: ${p.ab}% natural abundance`;
          inner += `<rect class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" x="${(cx - bw / 2).toFixed(1)}" y="${by.toFixed(1)}" width="${Math.max(4, bw - 2).toFixed(1)}" height="${bh.toFixed(1)}" rx="1.5" fill="${col}" opacity="0.85"/>`;
          if (parsed.length <= 7 || p.ab >= 5) {
            inner += `<text x="${cx.toFixed(1)}" y="${(y0 + ch + 10).toFixed(1)}" text-anchor="middle" fill="var(--text-muted)" font-size="8">${p.A}</text>`;
            inner += `<text x="${cx.toFixed(1)}" y="${(by - 2).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="7.5">${p.ab >= 1 ? Math.round(p.ab) : p.ab.toFixed(1)}%</text>`;
          }
        });
      });
      return `<div class="diag-legend"><strong>Natural Isotope Mass Spectrum</strong> <span class="diag-leg-item">NUBASE2020 / IUPAC</span></div><svg viewBox="0 0 ${w} ${h}" class="diag-svg" preserveAspectRatio="xMidYMid meet">${inner}<text x="${ml + pw / 2}" y="${h - 6}" text-anchor="middle" fill="var(--text-muted)" font-size="10.5" font-weight="600">Mass Number (A)</text></svg>`;
    }

    // Binding energy B/A vs Mass Number A + Kirson (2008) Weizsäcker SEMF overlay
    const pts = allElems.filter((e) => e.nuclear_binding_energy > 0).map((e) => {
      const A = parseInt(e.dominant_isotope, 10) || Math.round(e.atomic_weight);
      return { e, A, ba: e.nuclear_binding_energy, sel: selectedSet.has(e.z) };
    }).sort((a, b) => a.A - b.A);
    if (!pts.length) return `<div class="empty-hint">Nuclear binding energy data unavailable.</div>`;
    const ml = 50, mr = 16, mt = 14, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const xMin = 0, xMax = 300, yMin = 5.0, yMax = 9.2;
    const sx = (a) => ml + ((a - xMin) / (xMax - xMin)) * pw;
    const sy = (b) => mt + ph - ((Math.max(yMin, Math.min(yMax, b)) - yMin) / (yMax - yMin)) * ph;

    const gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, (v) => `${Math.round(v)}`, (v) => v.toFixed(1));
    let inner = "";
    // Weizsäcker liquid-drop smooth curve (Kirson 2008)
    const av = 15.56, as = 17.23, ac = 0.697, aa = 23.285;
    const semf = [];
    for (let A = 4; A <= 296; A += 4) {
      const a23 = Math.pow(A, 2 / 3);
      const zStar = (A + (ac / (4 * aa)) * a23) / (2 + (ac / (2 * aa)) * a23);
      const ba = av - as / Math.cbrt(A) - (ac * zStar * (zStar - 1)) / Math.pow(A, 4 / 3) - (aa * Math.pow(A - 2 * zStar, 2)) / (A * A);
      if (ba >= yMin && ba <= yMax) semf.push(`${sx(A).toFixed(1)},${sy(ba).toFixed(1)}`);
    }
    inner += `<polyline points="${semf.join(" ")}" fill="none" stroke="var(--text-muted)" stroke-width="1.3" stroke-dasharray="4,3" opacity="0.75"/>`;
    inner += `<polyline points="${pts.map((p) => `${sx(p.A).toFixed(1)},${sy(p.ba).toFixed(1)}`).join(" ")}" fill="none" stroke="#3B82F6" stroke-width="1.5" opacity="0.7"/>`;
    const magic = new Set(["He", "C", "O", "Fe", "Ni", "Pb", "U"]);
    for (const p of pts) {
      const tip = `${p.A}${p.e.symbol} (Z=${p.e.z}) · B/A = ${p.ba.toFixed(3)} MeV/nucleon`;
      inner += `<circle class="sc-pt" data-z="${p.e.z}" data-tip="${esc(tip)}" cx="${sx(p.A).toFixed(1)}" cy="${sy(p.ba).toFixed(1)}" r="${p.sel ? 4.6 : 2.3}" fill="${p.sel ? "#F59E0B" : "#3B82F6"}" ${p.sel ? 'stroke="#fff" stroke-width="1.2"' : 'opacity="0.8"'} style="cursor:pointer"/>`;
      if (p.sel || magic.has(p.e.symbol)) {
        inner += `<text x="${sx(p.A).toFixed(1)}" y="${(sy(p.ba) - 6).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="8.5" font-weight="${p.sel ? 700 : 600}" pointer-events="none">${p.A}${p.e.symbol}</text>`;
      }
    }
    const legend = `<span class="diag-leg-item"><span class="diag-dot" style="background:#3B82F6"></span>AME2020</span><span class="diag-leg-item">--- Weizsäcker Liquid-Drop</span><span class="diag-leg-item"><span class="diag-dot" style="background:#F59E0B"></span>Selected</span>`;
    return `<div class="diag-legend">${legend}</div>${svgFrame(w, h, ml, mr, mt, mb, "Mass Number (A)", "B/A (MeV / nucleon)", gridInner, { xMin, xMax, yMin, yMax, xName: "A", yName: "B/A", yUnit: "MeV" }, inner)}`;
  }

  // ---- 14. Ashby Material Selection Maps (4 Engineering Presets) ----
  function drawIsoLine(sx, sy, xMin, xMax, yMin, yMax, slope, intercept, label, stroke, dash = "4,3") {
    const pts = [];
    const yAtMin = slope * xMin + intercept;
    if (yAtMin >= yMin && yAtMin <= yMax) pts.push([xMin, yAtMin]);
    const yAtMax = slope * xMax + intercept;
    if (yAtMax >= yMin && yAtMax <= yMax) pts.push([xMax, yAtMax]);
    if (Math.abs(slope) > 1e-6) {
      const xAtMin = (yMin - intercept) / slope;
      if (xAtMin > xMin && xAtMin < xMax) pts.push([xAtMin, yMin]);
      const xAtMax = (yMax - intercept) / slope;
      if (xAtMax > xMin && xAtMax < xMax) pts.push([xAtMax, yMax]);
    }
    if (pts.length < 2) return "";
    const [x1, y1] = pts[0], [x2, y2] = pts[1];
    const px1 = sx(x1), py1 = sy(y1), px2 = sx(x2), py2 = sy(y2);
    const mx = (px1 + px2) / 2, my = (py1 + py2) / 2;
    let ang = (Math.atan2(py2 - py1, px2 - px1) * 180) / Math.PI;
    if (ang > 90 || ang < -90) ang += 180;
    return `<line x1="${px1.toFixed(1)}" y1="${py1.toFixed(1)}" x2="${px2.toFixed(1)}" y2="${py2.toFixed(1)}" stroke="${stroke}" stroke-width="1.2" stroke-dasharray="${dash}" opacity="0.72"/>
      <text x="${mx.toFixed(1)}" y="${(my - 3).toFixed(1)}" text-anchor="middle" fill="${stroke}" font-size="8.5" font-weight="600" transform="rotate(${ang.toFixed(1)} ${mx.toFixed(1)} ${(my - 3).toFixed(1)})" pointer-events="none">${esc(label)}</text>`;
  }

  function renderAshbyMap(allElems, selectedSet, opts = {}, w = 560, h = 250) {
    const preset = ["stiffness", "wf", "pugh", "thermal"].includes(opts.preset) ? opts.preset : "stiffness";
    const wfScope = opts.wfScope === "all" ? "all" : "metals";
    const getColor = opts.getColor || (() => "#3B82F6");
    let xLabel = "", yLabel = "", title = "", pts = [], isoFn = null;

    if (preset === "stiffness") {
      xLabel = "Density ρ (g/cm³, log)"; yLabel = "Young's Modulus E (GPa, log)"; title = "Ashby: Stiffness vs Density";
      pts = allElems.filter((e) => e.standard_phase !== "Gas" && e.density > 0.05 && e.youngs_modulus > 0).map((e) => ({ e, x: Math.log10(e.density), y: Math.log10(e.youngs_modulus), tip: `${e.symbol}: E=${e.youngs_modulus} GPa, ρ=${e.density} g/cm³, E/ρ=${(e.youngs_modulus / e.density).toFixed(1)}` }));
      isoFn = (sx, sy, x0, x1, y0, y1) =>
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, Math.log10(10), "E/ρ = 10", "#10B981", "4,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, Math.log10(26), "E/ρ = 26", "#10B981", "4,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 2, 2 * Math.log10(5), "E½/ρ = 5", "#F59E0B", "2,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 3, 3 * Math.log10(2), "E⅓/ρ = 2", "#A855F7", "2,4");
    } else if (preset === "wf") {
      xLabel = "Electrical Conductivity σ (MS/m, log)"; yLabel = "Thermal Conductivity κ (W/m·K, log)"; title = "Wiedemann–Franz (300 K)";
      pts = allElems.filter((e) => e.thermal_conductivity > 0 && e.electrical_conductivity > 0 && (wfScope === "all" || e.electrical_conductivity >= 0.1)).map((e) => ({ e, x: Math.log10(e.electrical_conductivity), y: Math.log10(e.thermal_conductivity), tip: `${e.symbol}: κ=${e.thermal_conductivity} W/m·K, σ=${e.electrical_conductivity} MS/m, L=${(e.thermal_conductivity / (e.electrical_conductivity * 3)).toFixed(2)}×10⁻⁸` }));
      isoFn = (sx, sy, x0, x1, y0, y1) =>
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, 0.865, "WF L₀ = 2.44×10⁻⁸", "#3B82F6", "5,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, 0.865 + 0.301, "+2×", "var(--text-muted)", "2,4") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, 0.865 - 0.301, "−2×", "var(--text-muted)", "2,4");
    } else if (preset === "pugh") {
      xLabel = "Pugh Ratio B/G (log)"; yLabel = "Young's Modulus E (GPa, log)"; title = "Pugh Ductility vs Stiffness";
      pts = allElems.filter((e) => e.bulk_modulus > 0 && e.shear_modulus > 0 && e.youngs_modulus > 0).map((e) => {
        const bg = e.bulk_modulus / e.shear_modulus;
        return { e, x: Math.log10(bg), y: Math.log10(e.youngs_modulus), tip: `${e.symbol}: B/G=${bg.toFixed(2)} (${bg >= 1.75 ? "Ductile" : "Brittle"}), E=${e.youngs_modulus} GPa` };
      });
    } else {
      xLabel = "Thermal Expansion αL (10⁻⁶ K⁻¹, log)"; yLabel = "Thermal Conductivity κ (W/m·K, log)"; title = "Thermal Distortion (κ/αL)";
      pts = allElems.filter((e) => e.thermal_conductivity > 0 && e.thermal_expansion > 0).map((e) => ({ e, x: Math.log10(e.thermal_expansion), y: Math.log10(e.thermal_conductivity), tip: `${e.symbol}: κ=${e.thermal_conductivity}, αL=${e.thermal_expansion}, κ/αL=${(e.thermal_conductivity / e.thermal_expansion).toFixed(1)} MW/m` }));
      isoFn = (sx, sy, x0, x1, y0, y1) =>
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, Math.log10(1), "1 MW/m", "#10B981", "4,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, Math.log10(5), "5 MW/m", "#10B981", "4,3") +
        drawIsoLine(sx, sy, x0, x1, y0, y1, 1, Math.log10(20), "20 MW/m", "#10B981", "4,3");
    }

    if (pts.length < 2) return `<div class="empty-hint">Insufficient data for this Ashby map.</div>`;
    const ml = 58, mr = 18, mt = 16, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const [xMin, xMax] = padRange(Math.min(...pts.map((p) => p.x)), Math.max(...pts.map((p) => p.x)), 0.08);
    const [yMin, yMax] = padRange(Math.min(...pts.map((p) => p.y)), Math.max(...pts.map((p) => p.y)), 0.1);
    const sx = (v) => ml + ((v - xMin) / (xMax - xMin)) * pw;
    const sy = (v) => mt + ph - ((v - yMin) / (yMax - yMin)) * ph;

    let gridInner = ticksHtml(ml, mt, pw, ph, xMin, xMax, yMin, yMax, (v) => fmtAxisVal(v, true), (v) => fmtAxisVal(v, true));
    let inner = "";
    if (preset === "pugh") {
      const x175 = sx(Math.log10(1.75));
      if (x175 > ml && x175 < ml + pw) {
        inner += `<rect x="${ml}" y="${mt}" width="${(x175 - ml).toFixed(1)}" height="${ph}" fill="rgba(239,68,68,0.08)"/>`;
        inner += `<rect x="${x175.toFixed(1)}" y="${mt}" width="${(ml + pw - x175).toFixed(1)}" height="${ph}" fill="rgba(16,185,129,0.08)"/>`;
        inner += `<line x1="${x175.toFixed(1)}" y1="${mt}" x2="${x175.toFixed(1)}" y2="${mt + ph}" stroke="#F59E0B" stroke-width="1.5" stroke-dasharray="4,3"/>`;
        inner += `<text x="${(x175 - 5).toFixed(1)}" y="${mt + 13}" text-anchor="end" fill="#EF4444" font-size="9" font-weight="700">Brittle (&lt;1.75)</text>`;
        inner += `<text x="${(x175 + 5).toFixed(1)}" y="${mt + 13}" text-anchor="start" fill="#10B981" font-size="9" font-weight="700">Ductile (&gt;1.75)</text>`;
      }
    } else if (isoFn) {
      inner += isoFn(sx, sy, xMin, xMax, yMin, yMax);
    }

    for (const p of pts) {
      const sel = selectedSet.has(p.e.z);
      const col = getColor(p.e);
      inner += `<circle class="sc-pt" data-z="${p.e.z}" data-tip="${esc(p.tip)}" cx="${sx(p.x).toFixed(1)}" cy="${sy(p.y).toFixed(1)}" r="${sel ? 5 : 3.2}" fill="${col}" ${sel ? 'stroke="#fff" stroke-width="1.3"' : 'opacity="0.8"'} style="cursor:pointer"/>`;
      if (sel || ["Fe", "Al", "Ti", "Cu", "W", "Be", "C", "Si", "Ag", "Au", "Pb", "Mg"].includes(p.e.symbol)) {
        inner += `<text x="${(sx(p.x) + 5).toFixed(1)}" y="${(sy(p.y) + 3).toFixed(1)}" fill="var(--text)" font-size="8.5" font-weight="${sel ? 700 : 500}" pointer-events="none">${p.e.symbol}</text>`;
      }
    }

    return `<div class="diag-legend"><strong>${title}</strong> <span class="diag-leg-item">n = ${pts.length}</span></div>${svgFrame(w, h, ml, mr, mt, mb, xLabel, yLabel, gridInner, { xMin, xMax, yMin, yMax, xLog: true, yLog: true, xName: "x", yName: "y" }, inner)}`;
  }

  // ---- 15. Seawater Galvanic Series & Pairwise Compatibility Matrix ----
  function renderGalvanicMatrix(elems, allElems, selectedSet, opts = {}, w = 560, h = 250) {
    const mode = opts.mode === "matrix" ? "matrix" : "series";
    const galvAll = allElems.filter((e) => e.galvanic_potential != null).sort((a, b) => a.galvanic_potential - b.galvanic_potential);
    if (!galvAll.length) return `<div class="empty-hint">Galvanic potential data unavailable.</div>`;

    if (mode === "matrix") {
      const selGalv = elems.filter((e) => e.galvanic_potential != null).slice(0, 8);
      if (selGalv.length < 2) {
        return `<div class="empty-hint">Select 2–8 metals with seawater galvanic data (e.g. <strong>Mg, Al, Zn, Fe, Cu, Ni, Ti, Pt</strong>) to view the pairwise compatibility matrix.</div>`;
      }
      const hdr = selGalv.map((e) => `<th class="ctr">${e.symbol}<br/><small>${e.galvanic_potential.toFixed(2)}V</small></th>`).join("");
      const rows = selGalv.map((a) => {
        const cells = selGalv.map((b) => {
          if (a.z === b.z) return `<td class="ctr" style="color:var(--text-muted)">—</td>`;
          const de = Math.abs(a.galvanic_potential - b.galvanic_potential);
          const cls = de <= 0.15 ? "ok" : (de <= 0.25 ? "warn" : "bad");
          const anode = a.galvanic_potential < b.galvanic_potential ? a.symbol : b.symbol;
          return `<td class="ctr" title="Anode (corrodes): ${anode}"><span class="badge ${cls}">${de.toFixed(2)}V</span></td>`;
        }).join("");
        return `<tr><td><strong>${a.symbol}</strong> (${a.galvanic_potential.toFixed(2)}V)</td>${cells}</tr>`;
      }).join("");
      return `<div class="diag-legend"><strong>MIL-STD-889D Seawater Matrix</strong> <span class="diag-leg-item"><span class="badge ok">≤0.15V</span> Marine OK</span><span class="diag-leg-item"><span class="badge warn">≤0.25V</span> Barrier</span><span class="diag-leg-item"><span class="badge bad">&gt;0.25V</span> Severe</span></div><table class="data-table"><thead><tr><th>Metal</th>${hdr}</tr></thead><tbody>${rows}</tbody></table>`;
    }

    const ml = 46, mr = 20, mt = 24, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const eMin = -1.72, eMax = 0.35;
    const sx = (v) => ml + ((v - eMin) / (eMax - eMin)) * pw;
    const focus = elems.find((e) => e.galvanic_potential != null) || galvAll.find((e) => e.symbol === "Fe");

    let inner = ticksHtml(ml, mt, pw, ph, eMin, eMax, 0, 1, (v) => `${v.toFixed(1)}V`, () => "", true, 6, 2);
    if (focus) {
      const fV = focus.galvanic_potential;
      inner += `<rect x="${sx(Math.max(eMin, fV - 0.25)).toFixed(1)}" y="${mt}" width="${(sx(Math.min(eMax, fV + 0.25)) - sx(Math.max(eMin, fV - 0.25))).toFixed(1)}" height="${ph}" fill="rgba(245,158,11,0.14)"/>`;
      inner += `<rect x="${sx(Math.max(eMin, fV - 0.15)).toFixed(1)}" y="${mt}" width="${(sx(Math.min(eMax, fV + 0.15)) - sx(Math.max(eMin, fV - 0.15))).toFixed(1)}" height="${ph}" fill="rgba(16,185,129,0.22)"/>`;
    }
    const midY = mt + ph * 0.5;
    inner += `<line x1="${ml}" y1="${midY}" x2="${ml + pw}" y2="${midY}" stroke="var(--border-strong)" stroke-width="1.2"/>`;
    galvAll.forEach((e, i) => {
      const x = sx(e.galvanic_potential);
      const sel = selectedSet.has(e.z);
      const row = (i % 4) - 1.5;
      const ly = midY + row * 32;
      const col = e.galvanic_potential < -0.55 ? "#EF4444" : (e.galvanic_potential < -0.15 ? "#F59E0B" : "#10B981");
      const tip = `${e.symbol}: ${e.galvanic_potential.toFixed(2)} V vs SCE (flowing seawater, 25 °C)`;
      inner += `<line x1="${x.toFixed(1)}" y1="${midY}" x2="${x.toFixed(1)}" y2="${ly.toFixed(1)}" stroke="${col}" stroke-width="${sel ? 2.0 : 0.9}" opacity="0.65"/>`;
      inner += `<circle class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" cx="${x.toFixed(1)}" cy="${ly.toFixed(1)}" r="${sel ? 5 : 3.2}" fill="${col}" ${sel ? 'stroke="#fff" stroke-width="1.2"' : ""} style="cursor:pointer"/>`;
      inner += `<text x="${x.toFixed(1)}" y="${(ly + (row < 0 ? -7 : 13)).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="8.5" font-weight="${sel ? 800 : 600}" pointer-events="none">${e.symbol}</text>`;
    });

    return `<div class="diag-legend"><strong>Seawater Galvanic Ladder (25 °C, pH 8.1)</strong> <span class="diag-leg-item">Passive oxides shift Ti/Cr/Ta noble vs bare E°</span></div>${svgFrame(w, h, ml, mr, mt, mb, "Potential E (V vs SCE; anodic ← → cathodic)", "", inner, { xMin: eMin, xMax: eMax, yMin: 0, yMax: 1, xName: "E", xUnit: "V" })}`;
  }

  // ---- 16. Geochemical & Biological Reservoir Abundance Profile ----
  function renderAbundanceProfile(elems, opts = {}, w = 560, h = 250) {
    const mode = opts.mode === "ci" ? "ci" : "abs";
    const reservoirs = [
      ["abundance_universe", "Universe"],
      ["abundance_sun", "Sun"],
      ["abundance_meteorite", "CI"],
      ["abundance_earth", "Earth"],
      ["abundance_core", "Core"],
      ["abundance_mantle", "Mantle"],
      ["abundance_crust", "Crust"],
      ["abundance_soil", "Soil"],
      ["abundance_river", "Rivers"],
      ["abundance_sea", "Oceans"],
      ["abundance_air", "Air"],
      ["abundance_human", "Human"],
    ];
    const pool = elems.filter((e) => reservoirs.some(([k]) => e[k] > 0)).slice(0, 6);
    if (!pool.length) {
      return `<div class="empty-hint">Select elements (e.g. Fe, Si, O, Au, Na, Ca) to compare Universe → Sun → CI → Earth → Crust → Soil → River → Ocean → Air → Human abundances.</div>`;
    }
    const ml = 56, mr = 18, mt = 16, mb = 48;
    const pw = w - ml - mr, ph = h - mt - mb;
    const vals = [];
    pool.forEach((e) => {
      const ci = e.abundance_meteorite;
      reservoirs.forEach(([k]) => {
        if (e[k] > 0) {
          if (mode === "ci" && ci > 0) vals.push(Math.log10(e[k] / ci));
          else if (mode === "abs") vals.push(Math.log10(e[k]));
        }
      });
    });
    if (!vals.length) return `<div class="empty-hint">CI Chondrite baseline missing for selected elements. Switch to Absolute mode or select rocky/metallic elements.</div>`;
    const [yMin, yMax] = padRange(Math.min(...vals), Math.max(...vals), 0.1);
    const sx = (i) => ml + (i / (reservoirs.length - 1)) * pw;
    const sy = (v) => mt + ph - ((v - yMin) / (yMax - yMin || 1)) * ph;

    let gridInner = "";
    for (let i = 0; i <= 4; i++) {
      const f = i / 4;
      const y = mt + ph - f * ph;
      const yv = yMin + f * (yMax - yMin);
      gridInner += `<line x1="${ml}" y1="${y}" x2="${ml + pw}" y2="${y}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      gridInner += `<text x="${ml - 6}" y="${y + 3}" text-anchor="end" fill="var(--text-muted)" font-size="9.5">10^${yv.toFixed(1)}</text>`;
    }
    reservoirs.forEach(([, lbl], i) => {
      const rx = sx(i);
      gridInner += `<line x1="${rx.toFixed(1)}" y1="${mt}" x2="${rx.toFixed(1)}" y2="${mt + ph}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      gridInner += `<text x="${rx.toFixed(1)}" y="${mt + ph + 13}" text-anchor="end" fill="var(--text-muted)" font-size="8.5" transform="rotate(-24 ${rx.toFixed(1)} ${mt + ph + 13})">${esc(lbl)}</text>`;
    });
    if (mode === "ci" && yMin < 0 && yMax > 0) {
      gridInner += `<line x1="${ml}" y1="${sy(0).toFixed(1)}" x2="${ml + pw}" y2="${sy(0).toFixed(1)}" stroke="var(--text-muted)" stroke-width="1.3" stroke-dasharray="4,3"/>`;
    }

    let inner = "";
    const legend = [];
    pool.forEach((e, idx) => {
      const col = PALETTE[idx % PALETTE.length];
      const ci = e.abundance_meteorite;
      const pts = [];
      reservoirs.forEach(([k, lbl], i) => {
        if (!(e[k] > 0)) return;
        if (mode === "ci" && !(ci > 0)) return;
        const v = mode === "ci" ? Math.log10(e[k] / ci) : Math.log10(e[k]);
        const x = sx(i), y = sy(v);
        pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
        const tip = `${e.symbol} (${lbl}): ${fmtAxisVal(e[k])} mg/kg${mode === "ci" ? ` (${fmtAxisVal(e[k] / ci)}× CI)` : ""}`;
        inner += `<circle class="sc-pt" data-z="${e.z}" data-tip="${esc(tip)}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.6" fill="${col}" stroke="#fff" stroke-width="0.9" style="cursor:pointer"/>`;
      });
      if (pts.length > 1) inner += `<polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="2.0"/>`;
      legend.push(`<span class="diag-leg-item"><span class="diag-dot" style="background:${col}"></span>${e.symbol}</span>`);
    });

    const yLbl = mode === "ci" ? "log₁₀ (X / CI Chondrite)" : "log₁₀ Abundance (mg/kg)";
    return `<div class="diag-legend">${legend.join("")}</div>${svgFrame(w, h, ml, mr, mt, mb, "Reservoir", yLbl, gridInner, null, inner)}`;
  }

  // ---- 17. Essentiality & Occupational Dosage Window ----
  function renderDosageWindow(elems, allElems, w = 560, h = 250) {
    let pool = elems.filter((e) => e.dietary_rda || e.dietary_ul || e.exposure_limit_mg_m3).slice(0, 10);
    if (!pool.length) {
      pool = ["Ca", "Mg", "Fe", "Zn", "Cu", "Se", "I", "F", "Pb", "Hg"].map((s) => allElems.find((e) => e.symbol === s)).filter(Boolean);
    }
    const ml = 46, mr = 20, mt = 18, mb = 36;
    const pw = w - ml - mr, ph = h - mt - mb;
    const lMin = -4, lMax = 4.2;
    const sx = (v) => ml + ((Math.max(lMin, Math.min(lMax, Math.log10(Math.max(1e-4, v)))) - lMin) / (lMax - lMin)) * pw;
    const rowH = Math.min(24, ph / pool.length);

    let inner = "";
    for (let d = -4; d <= 4; d += 1) {
      const x = ml + ((d - lMin) / (lMax - lMin)) * pw;
      inner += `<line x1="${x.toFixed(1)}" y1="${mt}" x2="${x.toFixed(1)}" y2="${mt + ph}" stroke="var(--border)" stroke-dasharray="2,3" stroke-width="0.8"/>`;
      inner += `<text x="${x.toFixed(1)}" y="${mt + ph + 14}" text-anchor="middle" fill="var(--text-muted)" font-size="9">10^${d}</text>`;
    }

    pool.forEach((e, i) => {
      const y = mt + i * rowH + rowH * 0.5;
      const bh = Math.max(7, rowH * 0.45);
      inner += `<text x="${ml - 7}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="var(--text)" font-size="9.5" font-weight="700">${e.symbol}</text>`;
      inner += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${ml + pw}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-width="0.8"/>`;

      if (e.dietary_rda && e.dietary_ul) {
        const x1 = sx(e.dietary_rda), x2 = sx(e.dietary_ul);
        const margin = (e.dietary_ul / e.dietary_rda).toFixed(1);
        inner += `<rect x="${ml}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(1, x1 - ml).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(59,130,246,0.22)"/>`;
        inner += `<rect class="sc-pt" data-z="${e.z}" data-tip="${esc(`${e.symbol}: RDA/AI ${e.dietary_rda} – UL ${e.dietary_ul} mg/day (${margin}× margin)`)}" x="${x1.toFixed(1)}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(3, x2 - x1).toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="#10B981" opacity="0.85" style="cursor:pointer"/>`;
        inner += `<rect x="${x2.toFixed(1)}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(1, ml + pw - x2).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(239,68,68,0.24)"/>`;
        inner += `<text x="${Math.min(ml + pw - 4, x2 + 4).toFixed(1)}" y="${(y + 3).toFixed(1)}" fill="var(--text-muted)" font-size="8">${margin}×</text>`;
      } else if (e.dietary_rda) {
        const x1 = sx(e.dietary_rda);
        inner += `<rect x="${ml}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(1, x1 - ml).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(59,130,246,0.22)"/>`;
        inner += `<rect x="${x1.toFixed(1)}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(8, ml + pw - x1).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(16,185,129,0.48)"/>`;
        const note = e.symbol === "Mg" ? "No total UL (supp. 350 mg/d)" : "No total UL";
        inner += `<text x="${(ml + pw - 4).toFixed(1)}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="var(--text)" font-size="8">${note}</text>`;
      } else if (e.dietary_ul) {
        const x2 = sx(e.dietary_ul);
        inner += `<rect x="${x2.toFixed(1)}" y="${(y - bh / 2).toFixed(1)}" width="${Math.max(1, ml + pw - x2).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(239,68,68,0.24)"/>`;
      }
      if (e.exposure_limit_mg_m3 != null) {
        const shiftDose = e.exposure_limit_mg_m3 * 10;
        const xs = sx(shiftDose);
        inner += `<polygon class="sc-pt" data-z="${e.z}" data-tip="${esc(`${e.symbol} 8h Inhaled Shift Dose: ${fmtAxisVal(shiftDose)} mg/day (TWA ${e.exposure_limit_mg_m3} mg/m³ × 10 m³)`)}" points="${xs.toFixed(1)},${(y - 5).toFixed(1)} ${(xs + 4.5).toFixed(1)},${y.toFixed(1)} ${xs.toFixed(1)},${(y + 5).toFixed(1)} ${(xs - 4.5).toFixed(1)},${y.toFixed(1)}" fill="#F59E0B" stroke="#fff" stroke-width="0.7" style="cursor:pointer"/>`;
      }
    });

    const legend = `<span class="diag-leg-item"><span class="diag-dot" style="background:#3B82F6"></span>Deficiency</span><span class="diag-leg-item"><span class="diag-dot" style="background:#10B981"></span>Safe (RDA→UL)</span><span class="diag-leg-item"><span class="diag-dot" style="background:#EF4444"></span>Excess (&gt;UL)</span><span class="diag-leg-item"><span class="diag-dot" style="background:#F59E0B"></span>8h Inhaled TWA×10m³</span>`;
    return `<div class="diag-legend">${legend}</div><svg viewBox="0 0 ${w} ${h}" class="diag-svg" preserveAspectRatio="xMidYMid meet">${inner}<text x="${ml + pw / 2}" y="${h - 6}" text-anchor="middle" fill="var(--text-muted)" font-size="10.5" font-weight="600">Daily Dose (mg/day, log₁₀) · Adult M 19–50 yr (NASEM; Fe F=18 mg/d)</text></svg>`;
  }

  return {
    esc,
    POURBAIX_ELEMENTS: Object.keys(POURBAIX_DB),
    renderPTPhase,
    renderPourbaix,
    renderScatter,
    renderPeriodicTrend,
    renderHistogram,
    renderGroupBoxPlot,
    renderDebye,
    renderVaporPressure,
    renderIESteps,
    renderAlloyTable,
    renderBinaryPhaseDiagram,
    renderPowderXRD,
    renderXraySpectrum,
    renderEmissionSpectrum,
    renderNMRReference,
    renderNuclearView,
    renderAshbyMap,
    renderGalvanicMatrix,
    renderAbundanceProfile,
    renderDosageWindow,
    attachInteractivity,
  };
})();
