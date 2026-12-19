"""workshop-print preview: the first layer that prints a big area over air, from a synthetic Bambu Studio G-code."""
import json
import math

from workshop.printing import cli, overhang

# Three layers in Bambu Studio's markers (02.09.02.65; M73 R, minutes left, comes just before each layer). Layer 2 has 20 mm of 0.45 mm overhang wall (9 mm²);
# layer 3 has a 100 mm bridge at 0.5 mm (50 mm²), a semicircle of overhang wall (r 50 mm, 0.45 mm) and a
# retraction and a travel inside the bridge feature, which add nothing.
GCODE = """; HEADER_BLOCK_START
; total layer number: 3
; HEADER_BLOCK_END
M73 P0 R30
G90
M83
M73 P5 R25
; CHANGE_LAYER
; Z_HEIGHT: 0.2
; LAYER_HEIGHT: 0.2
M73 L1
; FEATURE: Outer wall
; LINE_WIDTH: 0.42
G1 X10 Y10
G1 X50 Y10 E2.0
M73 P40 R15
; CHANGE_LAYER
; Z_HEIGHT: 0.4
; FEATURE: Overhang wall
; LINE_WIDTH: 0.45
G1 X0 Y0
G1 X20 Y0 E1.0
M73 P70 R7
; CHANGE_LAYER
; Z_HEIGHT: 0.6
; FEATURE: Bridge
; LINE_WIDTH: 0.5
G1 X0 Y0
G1 X100 Y0 E5.0 ; a comment
G1 E-0.8
G1 X0 Y5
; FEATURE: Overhang wall
; LINE_WIDTH: 0.45
G1 X0 Y0
G3 X100 Y0 I50 J0 E3.0
"""


def test_layers_sum_overhang_area_per_layer():
    got = overhang.layers(GCODE.splitlines())
    assert [(L["layer"], L["z"], L["remaining_min"]) for L in got] == [(1, 0.2, 25), (2, 0.4, 15), (3, 0.6, 7)]
    assert got[0]["mm2"] == 0 and math.isclose(got[1]["mm2"], 9.0)
    assert math.isclose(got[2]["mm2"], 100 * 0.5 + math.pi * 50 * 0.45, rel_tol=1e-9)


def test_first_big_names_layer_height_and_time(tmp_path):
    (tmp_path / "plate_1.gcode").write_text(GCODE)
    o = overhang.first_big(tmp_path / "plate_1.gcode")
    assert o["first"]["layer"] == 3 and o["largest"]["layer"] == 3 and o["minutes_in"] == 18   # R25 − R7
    assert overhang.first_big(tmp_path / "plate_1.gcode", threshold=5)["first"]["layer"] == 2


def test_preview_flags_the_overhang_and_says_what_the_threshold_means(tmp_path, capsys):
    (tmp_path / "result.json").write_text(json.dumps({"sliced_plates": [{
        "id": 1, "main_predication": 1800, "total_predication": 2200, "filaments": [{"total_used_g": 3.0}],
        "warning_message": ""}]}))
    (tmp_path / "plate_1.gcode").write_text(GCODE)
    cli._preview(tmp_path)
    out = capsys.readouterr().out
    assert "OVERHANG: layer 3 at Z 0.6 mm is the first with 121 mm² over air, about 18 min into the print (about 23 min after Send)" in out
    assert "10 × 10 mm patch" in out


def test_preview_says_when_nothing_prints_over_air(tmp_path, capsys):
    (tmp_path / "plate_1.gcode").write_text("; CHANGE_LAYER\n; Z_HEIGHT: 0.2\n; FEATURE: Outer wall\nG1 X5 E1\n")
    cli._overhang(tmp_path / "plate_1.gcode")
    assert "nothing printed over air" in capsys.readouterr().out
