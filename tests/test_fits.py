import pytest

from workshop.fits import Uncharacterised, clearance, hole_for, nut_pocket, pilot, process, shaft_for, slot_for


def test_numbers_match_the_parts_that_proved_them():
    assert hole_for(6.0, "running") == 6.5      # head frame v2 pivot
    assert hole_for(5.85, "slip") == 6.1        # LED caps v3
    assert hole_for(5.85, "press") == 6.0
    assert nut_pocket(5.2, 2.1, "press") == (5.35, 2.4)   # thin M3 nut, carrier v2
    assert pilot("M3") == 2.5
    assert clearance("M3") == 3.4


def test_unmeasured_process_refuses():
    with pytest.raises(Uncharacterised, match="abs"):
        process(material="abs")
    with pytest.raises(Uncharacterised, match="clearance"):
        nut_pocket(7.0, 3.2, "clearance", process(material="petg"))
    with pytest.raises(Uncharacterised, match="hole shrink"):
        hole_for(3.0, "slip", process(nozzle=0.2))
    with pytest.raises(Uncharacterised, match="interference"):
        hole_for(3.0, "interference")


def test_sheet_seat_adds_total_clearance():
    from workshop.fits import sheet_seat
    assert sheet_seat(70, 20) == (70.3, 20.3)


def test_petg_side_slot_numbers():
    petg = process(material="petg")
    assert nut_pocket(7.0, 3.2, "slot_tight", petg) == (7.1, 3.6)
    assert nut_pocket(7.0, 3.2, "slot", petg) == (7.3, 4.2)
    assert petg.hole_shrink == 0.15


def test_p3c_is_known_but_inherits_nothing_from_the_neptune():
    from workshop.fits import DEFAULT, sheet_seat
    p3c = process("bambulab-p3c", "pla", 0.4)
    with pytest.raises(Uncharacterised, match="hole shrink"):
        hole_for(6.0, "running", p=p3c)
    with pytest.raises(Uncharacterised, match="bambulab-p3c"):
        nut_pocket(5.2, 2.1, "press", p3c)
    with pytest.raises(Uncharacterised, match="bambulab-p3c"):
        pilot("M3", p3c)
    with pytest.raises(Uncharacterised, match="sheet seat"):
        sheet_seat(70, 20, p3c)
    with pytest.raises(Uncharacterised, match="abs"):
        process("bambulab-p3c", "abs", 0.4)
    with pytest.raises(Uncharacterised, match="slot shrink"):
        slot_for(6.0, p=p3c)

    assert DEFAULT[0] == "neptune-3-pro"      # until the P3C's PLA fits are measured


def test_p3c_petg_first_numbers():
    p = process("bambulab-p3c", "petg", 0.4)
    assert slot_for(6.0, 0.1, p) == 6.4      # 6 mm hex key
    assert shaft_for(8.75, p) == 9.05
    assert p.hole_shrink == 0.15
    with pytest.raises(Uncharacterised, match="running"):
        hole_for(6.0, "running", p)


def test_a_misspelt_machine_is_named_as_unknown():
    with pytest.raises(Uncharacterised, match="unknown machine 'bambu-p3c'"):
        process("bambu-p3c", "pla", 0.4)
