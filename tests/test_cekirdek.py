"""Çekirdek saf fonksiyonların testleri (gecikme ve ceza)."""

from datetime import date
from decimal import Decimal

import pytest

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu, toplam_ceza
from kutuphane.model import Odunc


@pytest.mark.parametrize(
    ("alis", "bugun", "beklenen"),
    [
        (date(2026, 11, 1), date(2026, 11, 1), 0),    # aynı gün
        (date(2026, 11, 1), date(2026, 11, 15), 0),   # tam 14 gün: gecikme yok
        (date(2026, 11, 1), date(2026, 11, 16), 1),   # 15. gün: 1 gün gecikme
        (date(2026, 11, 1), date(2026, 12, 4), 19),   # ay geçişi
        (date(2024, 2, 20), date(2024, 3, 10), 5),    # artık yıl (29 Şubat)
    ],
)
def test_gecikme_gunu(alis: date, bugun: date, beklenen: int) -> None:
    assert gecikme_gunu(alis, bugun) == beklenen


@pytest.mark.parametrize(
    ("gecikme", "beklenen"),
    [
        (0, Decimal("0.00")),
        (1, Decimal("2.50")),
        (3, Decimal("7.50")),
        (19, Decimal("47.50")),
    ],
)
def test_ceza_hesapla(gecikme: int, beklenen: Decimal) -> None:
    sonuc = ceza_hesapla(gecikme)
    assert sonuc == beklenen
    assert isinstance(sonuc, Decimal)
    assert sonuc.as_tuple().exponent == -2  # her zaman 2 ondalık


def test_gecikme_bugun_alistan_once_hata_verir() -> None:
    with pytest.raises(ValueError):
        gecikme_gunu(date(2026, 11, 10), date(2026, 11, 1))


def test_negatif_gecikme_cezasi_hata_verir() -> None:
    with pytest.raises(ValueError, match="negatif"):
        ceza_hesapla(-1)


def test_toplam_ceza_float_hatasi_yok() -> None:
    # float ile 0.1+0.2 != 0.3 olurdu; Decimal ile kuruşu kuruşuna tutar.
    assert toplam_ceza([Decimal("0.10"), Decimal("0.20")]) == Decimal("0.30")
    assert toplam_ceza([]) == Decimal("0.00")


def test_iade_edilmis_odunc_iade_tarihine_gore_hesaplanir() -> None:
    odunc = Odunc("U01", "K01", date(2026, 10, 1), iade_tarihi=date(2026, 10, 20))
    # bugün çok ileride olsa da ceza iade gününde durur: 19 - 14 = 5 gün
    assert odunc.gecikme(date(2026, 12, 4)) == 5
    assert odunc.ceza(date(2026, 12, 4)) == Decimal("12.50")
