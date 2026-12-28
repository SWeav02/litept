"""Unit tests for LitePT dataset integrity, structural properties, colormaps, and CSV export."""

from __future__ import annotations

import pytest

from litept.data import (
    COLORMAP_STOPS,
    DATA_REFERENCES,
    PRESET_GROUPS,
    compute_scale_bounds,
    contrast_text_color,
    export_selection_csv,
    format_number,
    grid_coords_for_z,
    interpolate_cmap,
    load_element_database,
    normalize_value,
)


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


def test_references_catalog() -> None:
    assert len(DATA_REFERENCES) >= 6
    for ref in DATA_REFERENCES:
        assert ref["title"] and ref["citation"] and ref["url"].startswith("https://")


def test_grid_coords_unique_for_all_elements() -> None:
    coords = [grid_coords_for_z(z) for z in range(1, 119)]
    assert len(set(coords)) == 118
    assert grid_coords_for_z(1) == (0, 0)
    assert grid_coords_for_z(2) == (0, 17)
    assert grid_coords_for_z(57) == (8, 3)
    assert grid_coords_for_z(89) == (9, 3)


def test_colormaps_and_contrast() -> None:
    for cmap in COLORMAP_STOPS:
        c0 = interpolate_cmap(cmap, 0.0)
        c1 = interpolate_cmap(cmap, 1.0)
        assert c0.startswith("#") and len(c0) == 7
        assert c1.startswith("#") and len(c1) == 7
    assert contrast_text_color("#FFFFFF") == "#0F172A"
    assert contrast_text_color("#000000") == "#FFFFFF"


def test_scale_bounds_and_normalization() -> None:
    vmin, vmax = compute_scale_bounds([1.0, 10.0, 100.0], log_scale=True)
    assert vmin == pytest.approx(1.0)
    assert vmax == pytest.approx(100.0)
    assert normalize_value(10.0, vmin, vmax, log_scale=True) == pytest.approx(0.5)

    # Adjustable percentile clipping
    cmin, cmax = compute_scale_bounds(list(range(101)), clip_low=5.0, clip_high=95.0)
    assert cmin == pytest.approx(5.0)
    assert cmax == pytest.approx(95.0)

    smin, smax = compute_scale_bounds([-2.0, 5.0], symmetric_zero=True)
    assert smin == pytest.approx(-5.0)
    assert smax == pytest.approx(5.0)


def test_format_number() -> None:
    assert format_number(None) == "—"
    assert format_number(0.0) == "0"
    assert format_number(4.28) == "4.28"
    assert format_number(1500.0) == "1500"
    assert "e" in format_number(1.5e6)


def test_export_selection_csv() -> None:
    elements, properties = load_element_database()
    by_z = {e["z"]: e for e in elements}
    csv_text = export_selection_csv(PRESET_GROUPS["3d TM"], by_z, properties)
    lines = csv_text.strip().splitlines()
    assert len(lines) == 11
    assert lines[0].startswith("z,symbol,name,category,")
    assert any(",Fe,Iron," in line for line in lines)
