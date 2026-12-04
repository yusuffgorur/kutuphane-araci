"""Çekirdek iş mantığı: gecikme ve ceza hesabı.

Bu modüldeki fonksiyonlar SAF fonksiyonlardır: dosya okumaz, ekrana basmaz,
aynı girdiye her zaman aynı çıktıyı verir. Bu yüzden kolayca test edilirler.
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

GUN_LIMITI: int = 14
GUNLUK_CEZA: Decimal = Decimal("2.50")
KURUS: Decimal = Decimal("0.01")


def gecikme_gunu(alis_gunu: date, bugun: date, gun_limiti: int = GUN_LIMITI) -> int:
    """Gecikme gün sayısını döndürür: max(0, (bugun - alis_gunu) - gun_limiti).

    Raises:
        ValueError: bugun, alis_gunu'nden önceyse ya da gun_limiti negatifse.
    """
    if gun_limiti < 0:
        raise ValueError("Gün limiti negatif olamaz.")
    if bugun < alis_gunu:
        raise ValueError(f"Bugün ({bugun}) alış gününden ({alis_gunu}) önce olamaz.")
    gecen_gun = (bugun - alis_gunu).days
    return max(0, gecen_gun - gun_limiti)


def ceza_hesapla(gecikme: int, gunluk_ceza: Decimal = GUNLUK_CEZA) -> Decimal:
    """Gecikme gününe göre TL cezasını Decimal olarak (2 ondalık) döndürür.

    Raises:
        ValueError: gecikme negatifse.
    """
    if gecikme < 0:
        raise ValueError("Gecikme günü negatif olamaz.")
    return (Decimal(gecikme) * gunluk_ceza).quantize(KURUS, rounding=ROUND_HALF_UP)


def toplam_ceza(cezalar: list[Decimal]) -> Decimal:
    """Ceza listesinin toplamını 2 ondalık Decimal olarak döndürür."""
    return sum(cezalar, Decimal("0")).quantize(KURUS, rounding=ROUND_HALF_UP)
