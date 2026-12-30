"""Unit tests for PeriLens embedded dataset integrity, columnar schema, and metadata."""

from __future__ import annotations

import pytest

from perilens.data import load_element_database, load_embedded_payload


def test_load_embedded_database() -> None:
    elements, properties = load_element_database()
    assert len(elements) == 118
    assert len(properties) >= 50

    by_z = {e["z"]: e for e in elements}
    by_key = {p["key"]: p for p in properties}
    assert by_z[1]["symbol"] == "H"
    assert by_z[26]["symbol"] == "Fe"
    assert by_z[118]["symbol"] == "Og"

    # Tier 1 (mendeleev tables) & Tier 2 (CRC/NIST/IUPAC) verification
    assert by_z[26]["cohesive_energy"] == pytest.approx(4.28)
    assert by_z[74]["melting_point"] == pytest.approx(3687.15)
    assert by_z[26]["ie_1"] == pytest.approx(7.902, abs=0.01)
    assert by_z[26]["ox_max"] == 3
    assert by_z[26]["electronic_configuration"]
    assert by_z[26]["z_eff"] > 0
    assert by_z[26]["stable_isotopes_count"] == 4
    assert by_z[6]["nmr_active"] == "Spin-1/2"
    assert by_z[26]["std_reduction_potential"] == pytest.approx(-0.44)
    assert by_z[6]["mohs_hardness"] == pytest.approx(10.0)
    assert by_z[41]["superconducting_tc"] == pytest.approx(9.25)
    assert by_z[29]["xray_ka1"] == pytest.approx(8.048)
    assert by_z[64]["neutron_cross_section"] == pytest.approx(49700.0)
    assert by_z[26]["ionic_radius"] > 0
    assert len(by_z[26]["ionic_radii"]) >= 5
    assert by_z[8]["ionic_radius"] == pytest.approx(140.0)
    assert by_key["ionic_radius"]["param_kind"] == "ionic"
    assert by_key["electronegativity"]["param_kind"] == "variant"
    assert by_key["ionization_energy"]["param_kind"] == "variant"
    assert by_key["phase_temp"]["param_kind"] == "variant"
    assert by_key["elastic_modulus"]["param_kind"] == "variant"
    assert by_key["xray_energy"]["param_kind"] == "variant"
    assert by_z[26]["space_group"] == "Im-3m (229)"
    assert by_z[26]["crystal_system"] == "Cubic"
    assert by_z[26]["magnetic_ordering"] == "Ferromagnetic"
    assert by_z[80]["standard_phase"] == "Liquid"
    assert by_z[92]["radioactivity"] == "Radioactive"

    # Expanded STEM properties & Round 1/2 scientific bug fixes
    assert by_z[26]["goldschmidt_class"] == "Siderophile"
    assert by_z[14]["goldschmidt_class"] == "Lithophile"
    assert by_z[29]["goldschmidt_class"] == "Chalcophile"
    assert by_z[2]["goldschmidt_class"] == "Atmophile"
    assert by_z[26]["nuclear_binding_energy"] == pytest.approx(8.790)
    assert by_z[14]["band_gap"] == pytest.approx(1.12)
    assert by_z[13]["oxide_character"] == "Amphoteric"
    assert by_z[22]["galvanic_potential"] == pytest.approx(-0.05)
    assert by_z[1]["nmr_gamma"] == pytest.approx(42.577)
    assert by_z[7]["nmr_gamma"] == pytest.approx(-4.317)
    assert by_z[29]["xray_k_edge"] == pytest.approx(8.979)
    assert by_z[1]["neutron_b_coh"] == pytest.approx(-3.739)
    assert by_z[30]["lattice_c_over_a"] == pytest.approx(1.856)
    assert by_z[26]["allotropes"][0] == [0, "α-BCC"]
    assert len(by_z[11]["emission_lines"]) == 5
    assert by_z[20]["dietary_rda"] == pytest.approx(1000.0)
    assert "dietary_ul" not in by_z[12]  # Mg has no total-food UL
    assert by_z[11]["ocean_residence_time"] > 1e7
    assert by_z[43]["medical_role"] == "Diagnostic Imaging"
    assert by_z[9]["en_allred_rochow"] == pytest.approx(4.10)
    assert by_z[29]["hydration_enthalpy"] == pytest.approx(-2100)
    assert by_z[29]["temp_coeff_resistance"] == pytest.approx(3.93)
    assert by_z[12]["abundance_mantle"] > 200000
    assert by_z[26]["abundance_meteorite"] == pytest.approx(185000)
    assert by_z[7]["abundance_air"] == pytest.approx(755200)
    assert by_z[8]["abundance_air"] == pytest.approx(231900)
    assert by_z[18]["abundance_air"] == pytest.approx(12880)
    assert by_z[1]["abundance_sun"] == pytest.approx(743800)
    assert by_z[26]["abundance_sun"] == pytest.approx(1190, rel=0.05)
    assert by_z[3]["abundance_sun"] < 1e-3
    assert by_z[26]["abundance_earth"] == pytest.approx(319000)
    assert by_z[26]["abundance_core"] == pytest.approx(855000)
    assert by_z[78]["abundance_core"] == pytest.approx(5.7)
    assert by_z[14]["abundance_soil"] == pytest.approx(300000)
    assert by_z[20]["abundance_river"] == pytest.approx(15.0)
    assert by_z[26]["abundance_river"] == pytest.approx(0.066)
    ab_opts = {o["value"] for o in by_key["abundance"]["params"][0]["options"]}
    assert len(ab_opts) == 12
    assert {"abundance_air", "abundance_sun", "abundance_earth", "abundance_core", "abundance_soil", "abundance_river"}.issubset(ab_opts)

    # Verified bug fixes
    assert by_z[49]["abundance_sea"] == pytest.approx(1.0e-7)
    assert "electron_affinity" not in by_z[2]
    assert "magnetic_transition_temp" not in by_z[91]
    assert by_z[49]["lattice_constant"] == pytest.approx(3.252)
    assert by_z[6]["lattice_constant"] == pytest.approx(2.464)
    assert by_z[6]["thermal_conductivity"] == pytest.approx(129.0)
    assert by_z[46]["brinell_hardness"] == pytest.approx(373.0)
    assert by_z[31]["youngs_modulus"] == pytest.approx(92.0)
    assert by_z[75]["ox_max"] == 7
    assert by_z[83]["toxicity_class"] == "Low"
    assert by_z[24]["biological_role"] == "Beneficial"
    assert len(properties) == 82


def test_columnar_schema_and_metadata() -> None:
    payload = load_embedded_payload()
    assert payload.get("schema_version") == 5
    assert isinstance(payload["elements"], dict)
    assert "c" in payload["elements"] and "r" in payload["elements"]
    assert len(payload["elements"]["r"]) == 118

    refs = payload.get("references", [])
    assert len(refs) >= 6
    for ref in refs:
        assert ref["title"] and ref["citation"] and ref["url"].startswith("https://")

    cmaps = payload.get("colormaps", {})
    assert "viridis" in cmaps and len(cmaps) >= 5
    for stops in cmaps.values():
        assert len(stops) >= 2
        assert stops[0][0] == 0.0 and stops[-1][0] == 1.0

    assert payload.get("propertySources", {}).get("electronegativity")


def test_grid_coords_unique_for_all_elements() -> None:
    elements, _ = load_element_database()
    by_z = {e["z"]: e for e in elements}
    coords = [(e["row"], e["col"]) for e in elements]
    assert len(set(coords)) == 118
    assert (by_z[1]["row"], by_z[1]["col"]) == (0, 0)
    assert (by_z[2]["row"], by_z[2]["col"]) == (0, 17)
    assert (by_z[57]["row"], by_z[57]["col"]) == (8, 3)
    assert (by_z[89]["row"], by_z[89]["col"]) == (9, 3)
