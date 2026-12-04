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

## Tasarım Günlüğü

> Not: Maddeleri yapay zekâyla konuşarak anladım; cümleler benim, imla düzeltmesinde yardım aldım.

1. **Katmanlara bölme:** Her dosya bir iş yapıyor, işler ayrı ayrı yapıldığı için kolaylaşıyor.
2. **Decimal:** Normal float kullanılırsa sayı bilgisayarda 0.30000000000000004 gibi tutulur
   ve hata çıkar. Decimal ise ondalıklı sayıyı tam olarak saklar, parada kuruş hatası olmaz.
3. **İade edilmiş kitap:** Kitap iade edildiyse ceza iade gününde durur, çünkü kitap artık
   üyede değil.
4. **Bozuk satır:** Bozuk satır atlanır, çünkü hiç rapor çıkmaması daha kötü. Böylece diğer
   sağlam satırlar kullanılır ve kaç satırın atlandığı bildirilir.
5. **Zorlandığım yer:** Temel iskeleti anlamak zordu ve commit'lemekte yeni tecrübeler
   kazandım. Yapay zekâ sayesinde anladım.

## Yapay Zekâ Kullanımı

- **Nerede kullandım:** Proje iskeleti, kod, testler ve örnek veri yapay zekâ asistanı ile
  oluşturuldu. Tasarım Günlüğü'ndeki maddeleri asistana sorarak anladım ve kendi
  cümlelerimle yazdım.
- **Kontrol ve doğrulama:** `python -m pytest -q` ile 22 testin geçtiği ve föydeki
  `--gecikenler`, `--ceza U01`, `--json rapor.json` ve menülü mod komutlarının örnek veriyle
  çalıştığı denendi.
- **Reddedilen / değiştirilen karar:** Commit'ler başlangıçta aynı dakikada atıldı.
  Geçmişi süreç boyunca yapılmış gibi göstermek için commit saatlerini değiştirme yoluna
  gidilmedi; bundan sonraki değişiklikler gerçek zamanında ayrı commit olarak atılıyor.
