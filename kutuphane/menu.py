"""Menü katmanı: kullanıcıyla etkileşimli konsol döngüsü (seç → işlem → tekrar)."""

from collections.abc import Callable
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.veri import KutuphaneVerisi

MENU_METNI = """
===== KÜTÜPHANE YÖNETİM ARACI =====
1) Geciken ödünçleri listele
2) Üye cezası sorgula
3) JSON rapor yaz
4) Kitap ara (başlığa göre)
5) Üyeleri listele
0) Çıkış
"""


def uyeleri_metni(veri: KutuphaneVerisi) -> str:
    """Üye listesini metin olarak döndürür."""
    return "\n".join(f"  {u.uye_id} {u.tam_ad()}" for u in veri.uyeler.values())


def menu_dongusu(
    veri: KutuphaneVerisi,
    bugun: date,
    girdi: Callable[[str], str] = input,
    yaz: Callable[[str], None] = print,
) -> None:
    """Kullanıcı 0 seçene kadar menüyü gösterir ve seçilen işlemi yapar.

    girdi/yaz parametreleri test sırasında sahte fonksiyon verebilmek içindir.
    """
    while True:
        yaz(MENU_METNI)
        secim = girdi("Seçiminiz: ").strip()
        if secim == "0":
            yaz("Güle güle!")
            break
        elif secim == "1":
            yaz(rapor.gecikenler_metni(veri, bugun))
        elif secim == "2":
            uye_id = girdi("Üye no (ör. U01): ").strip().upper()
            try:
                yaz(rapor.ceza_metni(veri, uye_id, bugun))
            except ValueError as hata:
                yaz(f"Hata: {hata}")
        elif secim == "3":
            yol = girdi("Dosya adı [rapor.json]: ").strip() or "rapor.json"
            try:
                rapor.json_yaz(rapor.rapor_sozlugu(veri, bugun), Path(yol))
                yaz(f"Rapor yazıldı: {yol}")
            except OSError as hata:
                yaz(f"Hata: dosya yazılamadı ({hata})")
        elif secim == "4":
            yaz(rapor.arama_metni(veri, girdi("Aranacak başlık: ")))
        elif secim == "5":
            yaz(uyeleri_metni(veri))
        else:
            yaz("Geçersiz seçim, lütfen 0-5 arası bir sayı girin.")
