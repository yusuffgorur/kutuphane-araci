# Kütüphane Yönetim Aracı

Üye, kitap ve ödünç kayıtlarını CSV'den okuyan; gecikmeleri ve TL cezasını hesaplayan;
menüden kullanılabilen ve metin + JSON rapor üreten bir Python konsol uygulaması.
(Python · 9. Hafta Lab Projesi)

## Kurulum ve çalıştırma

```bash
python -m pip install -r requirements.txt   # sadece pytest gerekir

python -m kutuphane --gecikenler        # geciken ödünçler
python -m kutuphane --ceza U01          # bir üyenin toplam cezası
python -m kutuphane --json rapor.json   # JSON rapor
python -m kutuphane --ara ceza          # [serbest ek] kitap başlığında arama
python -m kutuphane                     # menülü mod
python -m kutuphane --veri baska_klasor # farklı veri klasörü
python -m pytest -q                     # testler
```

## Proje yapısı (katmanlar)

```
kutuphane/
  __main__.py   python -m kutuphane giriş noktası
  cli.py        argparse komutları, hataları yakalayıp anlamlı mesaj verir
  menu.py       menü döngüsü: seç → işlem → tekrar
  model.py      Uye, Kitap, Odunc sınıfları + metotları
  cekirdek.py   SAF iş mantığı: gecikme_gunu, ceza_hesapla (Decimal)
  veri.py       CSV okuma, başlık kontrolü, bozuk satır temizleme
  rapor.py      sorgular, metin raporları, JSON yazma
data/           uyeler.csv, kitaplar.csv, odunc.csv (bilerek bozuk satırlar içerir)
tests/          pytest testleri (parametrize + raises)
```

Bağımlılık yönü tek taraflıdır: `cli/menu → rapor → veri → model → cekirdek`.
`cekirdek` hiçbir şeyi import etmez; bu yüzden en kolay test edilen katmandır.

## Haftalar → projedeki karşılığı

| Hafta | Konu | Projede nerede? |
|---|---|---|
| 1–2 | koşul, döngü, girdi | `menu.py` → `menu_dongusu` (while + if/elif + input) |
| 3 | sınıflar | `model.py` → `Uye`, `Kitap`, `Odunc` (+ `tam_ad`, `etiket`, `gecikme`, `ceza`...) |
| 4 | modüller | `kutuphane/` paketi, 6 modüle bölünmüş |
| 5 | dosya / istisna / CLI | `veri.py` (csv, `VeriHatasi`), `cli.py` (argparse, try/except) |
| 6 | kalite | tüm imzalarda tip ipucu, docstring; `tests/` içinde 22 pytest testi |
| 7 | proje / Git | GitHub reposu, `.gitignore`, adım adım commit geçmişi |
| 8 | veri katmanı | bozuk satır atlanır ve sayılır · `Decimal` ile TL · `json_yaz` |

## Kurallar

```
gecikme_gunu = max(0, (bitis - alis_gunu) - 14)
ceza         = gecikme_gunu * 2.50 TL   (Decimal, 2 ondalık, ROUND_HALF_UP)
```

`bitis`: kitap iade edildiyse **iade tarihi**, edilmediyse **bugün**.

## Hata ve veri davranışı

- Dosya yoksa veya başlık yanlışsa program çökmez: `HATA: ...` yazar, çıkış kodu 1 olur.
- Bozuk satır (boş alan, hatalı tarih, olmayan üye/kitap, tekrarlanan id, iadesi alıştan önce)
  atlanır; kaç tanesinin atlandığı `Uyarı: 9 bozuk satır atlandı (...)` şeklinde bildirilir.
- Para hiçbir yerde float değildir; JSON'a da `"47.50"` gibi metin olarak yazılır
  (float'a çevirince hassasiyet kaybolmasın diye).

## Serbest ek özellik

**Kitap adına göre arama (`--ara` ve menüde 4):** başlıkta geçen ifadeyi büyük/küçük harf
duyarsız arar ve kitabın şu an rafta mı ödünçte mi olduğunu gösterir. Testi:
`test_kitap_ara_buyuk_kucuk_harf_duyarsiz`.

## Tasarım Günlüğü / Savunma

> ✍️ **Bu bölümü KENDİ cümlelerinle doldur.** Aşağıdaki sorular yol göstermek için.

1. **Neden bu katmanlara böldüm?** _(ör. cekirdek'i neden hiçbir şey import etmiyor?)_
2. **Neden Decimal?** _(float ile 0.1 + 0.2 denemesini kendin yapıp sonucu yaz)_
3. **İade edilmiş kitabın cezası neden iade tarihine göre?** _(kendi gerekçen)_
4. **Bozuk satırı neden atlıyorum da programı durdurmuyorum?**
5. **Zorlandığım yer ve nasıl çözdüm:**

## Yapay Zekâ Kullanımı

> ✍️ **Dürüstçe ve kendi cümlelerinle doldur.**

- **Nerede yardım aldım:** _..._
- **YZ'nin önerip DEĞİŞTİRDİĞİM / REDDETTİĞİM bir karar ve nedeni:** _..._
- **Kendim test edip doğruladığım şeyler:** _..._
