"""Unit tests for LitePT embedded dataset integrity, columnar schema, and metadata."""

from __future__ import annotations

import pytest

from litept.data import load_element_database, load_embedded_payload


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
