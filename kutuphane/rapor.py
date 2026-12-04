"""Rapor katmanı: sorgular, metin raporları ve JSON çıktısı.

Sorgu ve biçimlendirme fonksiyonları saftır (metin/sözlük DÖNDÜRÜR, ekrana
basmaz). Dosyaya yazan tek fonksiyon json_yaz'dır.
"""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from kutuphane.cekirdek import GUN_LIMITI, GUNLUK_CEZA, toplam_ceza
from kutuphane.model import Kitap, Odunc
from kutuphane.veri import KutuphaneVerisi


def geciken_oduncler(veri: KutuphaneVerisi, bugun: date) -> list[Odunc]:
    """Gecikmesi olan ödünçleri, en çok gecikenden başlayarak döndürür."""
    gecikenler = [o for o in veri.oduncler if o.gecikme(bugun) > 0]
    return sorted(gecikenler, key=lambda o: o.gecikme(bugun), reverse=True)


def uye_cezasi(veri: KutuphaneVerisi, uye_id: str, bugun: date) -> Decimal:
    """Bir üyenin tüm ödünçlerinden doğan toplam cezayı döndürür.

    Raises:
        ValueError: üye bulunamazsa.
    """
    if uye_id not in veri.uyeler:
        raise ValueError(f"Üye bulunamadı: {uye_id}")
    return toplam_ceza([o.ceza(bugun) for o in veri.oduncler if o.uye_id == uye_id])


def kitap_ara(veri: KutuphaneVerisi, aranan: str) -> list[Kitap]:
    """[Serbest ek] Başlığında aranan ifade geçen kitapları döndürür (büyük/küçük harf duyarsız)."""
    anahtar = aranan.strip().casefold()
    if not anahtar:
        return []
    return [k for k in veri.kitaplar.values() if anahtar in k.baslik.casefold()]


def oduncte_mi(veri: KutuphaneVerisi, kitap_id: str) -> bool:
    """Kitap şu an iade edilmemiş bir ödünçteyse True döndürür."""
    return any(o.kitap_id == kitap_id and not o.iade_edildi_mi() for o in veri.oduncler)


def gecikenler_metni(veri: KutuphaneVerisi, bugun: date) -> str:
    """Geciken ödünçlerin okunabilir metin raporunu döndürür."""
    gecikenler = geciken_oduncler(veri, bugun)
    if not gecikenler:
        return f"{bugun} itibarıyla geciken ödünç yok."
    satirlar = [f"Geciken ödünçler ({bugun}) — limit {GUN_LIMITI} gün:"]
    for o in gecikenler:
        uye = veri.uyeler[o.uye_id]
        kitap = veri.kitaplar[o.kitap_id]
        durum = f"iade {o.iade_tarihi}" if o.iade_edildi_mi() else "hâlâ üyede"
        satirlar.append(
            f"  {uye.uye_id} {uye.tam_ad():<18} | {kitap.etiket():<40} | "
            f"{o.gecikme(bugun):>3} gün | {o.ceza(bugun):>7} TL | {durum}"
        )
    return "\n".join(satirlar)


def ceza_metni(veri: KutuphaneVerisi, uye_id: str, bugun: date) -> str:
    """Bir üyenin ceza dökümünü metin olarak döndürür (üye yoksa ValueError)."""
    toplam = uye_cezasi(veri, uye_id, bugun)
    uye = veri.uyeler[uye_id]
    satirlar = [f"{uye.uye_id} — {uye.tam_ad()} ({bugun})"]
    for o in (o for o in veri.oduncler if o.uye_id == uye_id):
        satirlar.append(
            f"  {veri.kitaplar[o.kitap_id].etiket():<40} | "
            f"{o.gecikme(bugun):>3} gün | {o.ceza(bugun):>7} TL"
        )
    satirlar.append(f"  TOPLAM CEZA: {toplam} TL")
    return "\n".join(satirlar)


def arama_metni(veri: KutuphaneVerisi, aranan: str) -> str:
    """[Serbest ek] Kitap arama sonuçlarını metin olarak döndürür."""
    bulunanlar = kitap_ara(veri, aranan)
    if not bulunanlar:
        return f"'{aranan}' ile eşleşen kitap yok."
    satirlar = [f"'{aranan}' için {len(bulunanlar)} sonuç:"]
    for k in bulunanlar:
        durum = "ödünçte" if oduncte_mi(veri, k.kitap_id) else "rafta"
        satirlar.append(f"  {k.kitap_id} {k.etiket():<40} | {durum}")
    return "\n".join(satirlar)


def rapor_sozlugu(veri: KutuphaneVerisi, bugun: date) -> dict[str, Any]:
    """JSON'a yazılacak rapor sözlüğünü hazırlar (para değerleri metin olarak)."""
    gecikenler = geciken_oduncler(veri, bugun)
    return {
        "tarih": bugun.isoformat(),
        "kurallar": {"gun_limiti": GUN_LIMITI, "gunluk_ceza_tl": str(GUNLUK_CEZA)},
        "ozet": {
            "uye_sayisi": len(veri.uyeler),
            "kitap_sayisi": len(veri.kitaplar),
            "odunc_sayisi": len(veri.oduncler),
            "geciken_sayisi": len(gecikenler),
            "atlanan_bozuk_satir": veri.atlanan,
        },
        "gecikenler": [
            {
                "uye_id": o.uye_id,
                "kitap_id": o.kitap_id,
                "alis_tarihi": o.alis_tarihi.isoformat(),
                "iade_tarihi": o.iade_tarihi.isoformat() if o.iade_tarihi else None,
                "gecikme_gunu": o.gecikme(bugun),
                "ceza_tl": str(o.ceza(bugun)),
            }
            for o in gecikenler
        ],
        "uye_cezalari": {
            uye_id: str(uye_cezasi(veri, uye_id, bugun)) for uye_id in sorted(veri.uyeler)
        },
    }


def json_yaz(sozluk: dict[str, Any], yol: Path) -> None:
    """Sözlüğü UTF-8 ve girintili olarak JSON dosyasına yazar."""
    with yol.open("w", encoding="utf-8") as dosya:
        json.dump(sozluk, dosya, ensure_ascii=False, indent=2)
