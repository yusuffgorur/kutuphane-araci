"""Veri katmanı, rapor ve CLI testleri."""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from kutuphane import rapor
from kutuphane.cli import main
from kutuphane.menu import menu_dongusu
from kutuphane.veri import VeriHatasi, veriyi_yukle

BUGUN = date(2026, 12, 4)


@pytest.fixture
def veri_klasoru(tmp_path: Path) -> Path:
    """Geçici klasöre bir bozuk satır içeren küçük örnek veri yazar."""
    (tmp_path / "uyeler.csv").write_text("uye_id,ad,soyad\nU01,Ayşe,Yılmaz\n", encoding="utf-8")
    (tmp_path / "kitaplar.csv").write_text(
        "kitap_id,baslik,yazar\nK01,Suç ve Ceza,Dostoyevski\n", encoding="utf-8"
    )
    (tmp_path / "odunc.csv").write_text(
        "uye_id,kitap_id,alis_tarihi,iade_tarihi\n"
        "U01,K01,2026-11-01,\n"
        "U01,K01,bozuk-tarih,\n",
        encoding="utf-8",
    )
    return tmp_path


def test_bozuk_satir_atlanir_ve_sayilir(veri_klasoru: Path) -> None:
    veri = veriyi_yukle(veri_klasoru)
    assert len(veri.oduncler) == 1
    assert veri.atlanan["odunc"] == 1


def test_dosya_yoksa_veri_hatasi(tmp_path: Path) -> None:
    with pytest.raises(VeriHatasi, match="bulunamadı"):
        veriyi_yukle(tmp_path)


def test_yanlis_baslik_veri_hatasi(veri_klasoru: Path) -> None:
    (veri_klasoru / "uyeler.csv").write_text("id,isim\nU01,Ayşe\n", encoding="utf-8")
    with pytest.raises(VeriHatasi, match="başlığı hatalı"):
        veriyi_yukle(veri_klasoru)


def test_uye_cezasi(veri_klasoru: Path) -> None:
    veri = veriyi_yukle(veri_klasoru)
    # 2026-11-01 -> 2026-12-04 = 33 gün, 33 - 14 = 19 gün * 2.50 = 47.50
    assert rapor.uye_cezasi(veri, "U01", BUGUN) == Decimal("47.50")
    with pytest.raises(ValueError):
        rapor.uye_cezasi(veri, "U99", BUGUN)


def test_kitap_ara_buyuk_kucuk_harf_duyarsiz(veri_klasoru: Path) -> None:
    veri = veriyi_yukle(veri_klasoru)
    assert [k.kitap_id for k in rapor.kitap_ara(veri, "CEZA")] == ["K01"]
    assert rapor.kitap_ara(veri, "yok böyle kitap") == []
    assert rapor.kitap_ara(veri, "   ") == []


def test_json_rapor_yazilir(veri_klasoru: Path, tmp_path: Path) -> None:
    veri = veriyi_yukle(veri_klasoru)
    hedef = tmp_path / "rapor.json"
    rapor.json_yaz(rapor.rapor_sozlugu(veri, BUGUN), hedef)
    icerik = json.loads(hedef.read_text(encoding="utf-8"))
    assert icerik["uye_cezalari"]["U01"] == "47.50"
    assert icerik["ozet"]["atlanan_bozuk_satir"]["odunc"] == 1


def test_menu_cikis_ve_gecersiz_secim(veri_klasoru: Path) -> None:
    veri = veriyi_yukle(veri_klasoru)
    girdiler = iter(["9", "2", "U01", "0"])
    ciktilar: list[str] = []
    menu_dongusu(veri, BUGUN, girdi=lambda _: next(girdiler), yaz=ciktilar.append)
    assert any("Geçersiz" in c for c in ciktilar)
    assert any("TOPLAM CEZA" in c for c in ciktilar)
    assert ciktilar[-1] == "Güle güle!"


def test_cli_eksik_klasorde_cokmez(tmp_path: Path) -> None:
    assert main(["--gecikenler", "--veri", str(tmp_path / "yok")]) == 1


def test_cli_bilinmeyen_uye_cokmez(veri_klasoru: Path) -> None:
    assert main(["--ceza", "U99", "--veri", str(veri_klasoru)]) == 1
