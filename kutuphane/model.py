"""Veri modelleri: Uye, Kitap ve Odunc sınıfları."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu


@dataclass(frozen=True)
class Uye:
    """Kütüphane üyesi."""

    uye_id: str
    ad: str
    soyad: str

    def tam_ad(self) -> str:
        """Üyenin ad ve soyadını birleştirip döndürür."""
        return f"{self.ad} {self.soyad}"


@dataclass(frozen=True)
class Kitap:
    """Kütüphanedeki bir kitap."""

    kitap_id: str
    baslik: str
    yazar: str

    def etiket(self) -> str:
        """Kitabı 'Başlık (Yazar)' biçiminde döndürür."""
        return f"{self.baslik} ({self.yazar})"


@dataclass(frozen=True)
class Odunc:
    """Bir üyenin bir kitabı ödünç alma kaydı."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date
    iade_tarihi: date | None = None

    def iade_edildi_mi(self) -> bool:
        """Kitap iade edildiyse True döndürür."""
        return self.iade_tarihi is not None

    def bitis_tarihi(self, bugun: date) -> date:
        """Hesapta kullanılacak bitiş: iade edildiyse iade tarihi, değilse bugün."""
        return self.iade_tarihi if self.iade_tarihi is not None else bugun

    def gecikme(self, bugun: date) -> int:
        """Bu ödüncün gecikme gün sayısını döndürür."""
        return gecikme_gunu(self.alis_tarihi, self.bitis_tarihi(bugun))

    def ceza(self, bugun: date) -> Decimal:
        """Bu ödüncün TL cezasını döndürür."""
        return ceza_hesapla(self.gecikme(bugun))
