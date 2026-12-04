"""Komut satırı arayüzü (argparse). Argüman yoksa menülü moda geçer."""

import argparse
import sys
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.menu import menu_dongusu
from kutuphane.veri import VeriHatasi, veriyi_yukle

VARSAYILAN_VERI = Path(__file__).resolve().parent.parent / "data"


def arguman_ayristirici() -> argparse.ArgumentParser:
    """Programın komut satırı argümanlarını tanımlar."""
    ayristirici = argparse.ArgumentParser(
        prog="python -m kutuphane",
        description="Kütüphane Yönetim Aracı — gecikme, ceza ve rapor.",
    )
    grup = ayristirici.add_mutually_exclusive_group()
    grup.add_argument("--gecikenler", action="store_true", help="geciken ödünçleri listele")
    grup.add_argument("--ceza", metavar="UYE_ID", help="bir üyenin toplam cezasını göster")
    grup.add_argument("--json", metavar="DOSYA", help="JSON raporu dosyaya yaz")
    grup.add_argument("--ara", metavar="METIN", help="[ek] kitap başlığında ara")
    ayristirici.add_argument(
        "--veri", metavar="KLASOR", type=Path, default=VARSAYILAN_VERI,
        help="CSV dosyalarının bulunduğu klasör (varsayılan: data/)",
    )
    return ayristirici


def main(argv: list[str] | None = None) -> int:
    """Programı çalıştırır; başarıda 0, hatada 1 döndürür."""
    args = arguman_ayristirici().parse_args(argv)
    bugun = date.today()

    try:
        veri = veriyi_yukle(args.veri)
    except VeriHatasi as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1

    if veri.toplam_atlanan():
        ayrinti = ", ".join(f"{ad}: {sayi}" for ad, sayi in veri.atlanan.items() if sayi)
        print(f"Uyarı: {veri.toplam_atlanan()} bozuk satır atlandı ({ayrinti}).")

    try:
        if args.gecikenler:
            print(rapor.gecikenler_metni(veri, bugun))
        elif args.ceza:
            print(rapor.ceza_metni(veri, args.ceza.strip().upper(), bugun))
        elif args.json:
            rapor.json_yaz(rapor.rapor_sozlugu(veri, bugun), Path(args.json))
            print(f"Rapor yazıldı: {args.json}")
        elif args.ara:
            print(rapor.arama_metni(veri, args.ara))
        else:
            menu_dongusu(veri, bugun)
    except ValueError as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1
    except OSError as hata:
        print(f"HATA: dosya yazılamadı ({hata})", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nÇıkılıyor.")
    return 0
