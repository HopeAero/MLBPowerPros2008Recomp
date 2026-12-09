# SPDX-License-Identifier: GPL-3.0-or-later
"""dolphin_roster.py without game data: roster inputs (.dat, PowerUp+ zip, mod folder) and the Riivolution XML."""
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dolphin_roster as dr

DAT = b"\x01\x02save"
TOML = 'name = "Liga & Co"\nroster_ids = "2008"\n'


def test_roster_inputs():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        mod = d / "Liga"
        (mod / "roster").mkdir(parents=True)
        (mod / "roster" / "Liga.dat").write_bytes(DAT)
        (mod / "mod.toml").write_text(TOML, encoding="utf-8")
        assert dr.read_roster(mod) == ("Liga & Co", DAT, True)
        assert dr.read_roster(mod / "roster" / "Liga.dat") == ("Liga", DAT, True)
        with zipfile.ZipFile(d / "export.zip", "w") as z:  # PowerUp+'s "MLB Power Pros 2008 Mod" export
            z.writestr("Liga/mod.toml", TOML)
            z.writestr("Liga/roster/Liga.dat", DAT)
        assert dr.read_roster(d / "export.zip") == ("Liga & Co", DAT, True)
        (d / "plain.dat").write_bytes(DAT)
        assert dr.read_roster(d / "plain.dat") == ("plain", DAT, False)


def test_riivolution_xml():
    root = ET.fromstring(dr.riivolution_xml('Liga & "Co"', dr.safe('Liga & "Co"'), 0x892B800))
    assert root.find("id").get("game") == "RL8E"
    option = root.find("options/section/option")
    patch = root.find("patch")
    assert option.get("name") == 'Liga & "Co"'
    assert option.find("choice/patch").get("id") == patch.get("id") == "Liga & _Co_"
    assert patch.get("root") == "/MLBPP2008Roster/Liga & _Co_"
    file = patch.find("file")
    assert (file.get("disc"), file.get("external"), file.get("offset"), file.get("resize")) == \
        ("/project.bin", "game_data.pack", "0x892B800", "false")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
