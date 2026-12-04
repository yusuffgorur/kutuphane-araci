"""Veri katmanı: CSV dosyalarını okur, bozuk satırları temizler.

Dosya yoksa ya da başlık yanlışsa VeriHatasi fırlatılır (program çökmez,
üst katman anlamlı bir mesaj basar). Bozuk satırlar ise atlanır ve sayılır.
"""

import csv
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from kutuphane.model import Kitap, Odunc, Uye

UYE_BASLIK: list[str] = ["uye_id", "ad", "soyad"]
KITAP_BASLIK: list[str] = ["kitap_id", "baslik", "yazar"]
ODUNC_BASLIK: list[str] = ["uye_id", "kitap_id", "alis_tarihi", "iade_tarihi"]


class VeriHatasi(Exception):
    """Veri dosyası okunamadığında fırlatılan hata."""


@dataclass
class KutuphaneVerisi:
    """Okunan tüm kayıtlar ve atlanan bozuk satır sayıları."""

    uyeler: dict[str, Uye] = field(default_factory=dict)
    kitaplar: dict[str, Kitap] = field(default_factory=dict)
    oduncler: list[Odunc] = field(default_factory=list)
    atlanan: dict[str, int] = field(default_factory=dict)

    def toplam_atlanan(self) -> int:
        """Tüm dosyalarda atlanan bozuk satırların toplamını döndürür."""
        return sum(self.atlanan.values())


def tarih_coz(metin: str) -> date:
    """'YYYY-AA-GG' biçimindeki metni date'e çevirir; hatalıysa ValueError."""
    return date.fromisoformat(metin.strip())


def _satirlari_oku(yol: Path, beklenen_baslik: list[str]) -> list[dict[str, str]]:
    """CSV dosyasını açar, başlığı doğrular ve satırları sözlük listesi döndürür."""
    if not yol.exists():
        raise VeriHatasi(f"Dosya bulunamadı: {yol}")
    try:
        with yol.open(encoding="utf-8", newline="") as dosya:
            okuyucu = csv.DictReader(dosya)
            baslik = [b.strip() for b in (okuyucu.fieldnames or [])]
            if baslik != beklenen_baslik:
                raise VeriHatasi(
                    f"{yol.name} başlığı hatalı. Beklenen: {','.join(beklenen_baslik)} "
                    f"| Bulunan: {','.join(baslik) or '(boş)'}"
                )
            okuyucu.fieldnames = baslik
            return list(okuyucu)
    except (OSError, UnicodeDecodeError, csv.Error) as hata:
        raise VeriHatasi(f"{yol.name} okunamadı: {hata}") from hata


def _alan(satir: dict[str, str], ad: str, zorunlu: bool = True) -> str:
    """Satırdan bir alanı temizleyip alır; zorunlu alan boşsa ValueError."""
    deger = (satir.get(ad) or "").strip()
    if zorunlu and not deger:
        raise ValueError(f"'{ad}' alanı boş")
    return deger


def uyeleri_oku(yol: Path) -> tuple[dict[str, Uye], int]:
    """uyeler.csv'yi okur; (üye sözlüğü, atlanan satır sayısı) döndürür."""
    uyeler: dict[str, Uye] = {}
    atlanan = 0
    for satir in _satirlari_oku(yol, UYE_BASLIK):
        try:
            uye = Uye(_alan(satir, "uye_id"), _alan(satir, "ad"), _alan(satir, "soyad"))
            if uye.uye_id in uyeler:
                raise ValueError("tekrarlanan uye_id")
        except ValueError:
            atlanan += 1
            continue
        uyeler[uye.uye_id] = uye
    return uyeler, atlanan


def kitaplari_oku(yol: Path) -> tuple[dict[str, Kitap], int]:
    """kitaplar.csv'yi okur; (kitap sözlüğü, atlanan satır sayısı) döndürür."""
    kitaplar: dict[str, Kitap] = {}
    atlanan = 0
    for satir in _satirlari_oku(yol, KITAP_BASLIK):
        try:
            kitap = Kitap(_alan(satir, "kitap_id"), _alan(satir, "baslik"), _alan(satir, "yazar"))
            if kitap.kitap_id in kitaplar:
                raise ValueError("tekrarlanan kitap_id")
        except ValueError:
            atlanan += 1
            continue
        kitaplar[kitap.kitap_id] = kitap
    return kitaplar, atlanan


def odunc_satiri_coz(
    satir: dict[str, str], uyeler: dict[str, Uye], kitaplar: dict[str, Kitap]
) -> Odunc:
    """Tek bir ödünç satırını doğrulayıp Odunc nesnesine çevirir; bozuksa ValueError."""
    uye_id = _alan(satir, "uye_id")
    kitap_id = _alan(satir, "kitap_id")
    if uye_id not in uyeler:
        raise ValueError(f"bilinmeyen üye: {uye_id}")
    if kitap_id not in kitaplar:
        raise ValueError(f"bilinmeyen kitap: {kitap_id}")
    alis = tarih_coz(_alan(satir, "alis_tarihi"))
    iade_metni = _alan(satir, "iade_tarihi", zorunlu=False)
    iade = tarih_coz(iade_metni) if iade_metni else None
    if iade is not None and iade < alis:
        raise ValueError("iade tarihi alış tarihinden önce")
    return Odunc(uye_id, kitap_id, alis, iade)


def oduncleri_oku(
    yol: Path, uyeler: dict[str, Uye], kitaplar: dict[str, Kitap]
) -> tuple[list[Odunc], int]:
    """odunc.csv'yi okur; (ödünç listesi, atlanan satır sayısı) döndürür."""
    oduncler: list[Odunc] = []
    atlanan = 0
    for satir in _satirlari_oku(yol, ODUNC_BASLIK):
        try:
            oduncler.append(odunc_satiri_coz(satir, uyeler, kitaplar))
        except ValueError:
            atlanan += 1
    return oduncler, atlanan


def veriyi_yukle(klasor: Path) -> KutuphaneVerisi:
    """Klasördeki üç CSV dosyasını okuyup KutuphaneVerisi döndürür."""
    uyeler, uye_atlanan = uyeleri_oku(klasor / "uyeler.csv")
    kitaplar, kitap_atlanan = kitaplari_oku(klasor / "kitaplar.csv")
    oduncler, odunc_atlanan = oduncleri_oku(klasor / "odunc.csv", uyeler, kitaplar)
    return KutuphaneVerisi(
        uyeler=uyeler,
        kitaplar=kitaplar,
        oduncler=oduncler,
        atlanan={"uyeler": uye_atlanan, "kitaplar": kitap_atlanan, "odunc": odunc_atlanan},
    )
