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

> Not: Bu bölüm yapay zekâ yardımıyla hazırlanmıştır (ayrıntı: "Yapay Zekâ Kullanımı").

1. **Katmanlara bölme:** Her modülün tek bir sorumluluğu var. `cekirdek.py` hiçbir proje
   modülünü import etmiyor, dosya okumuyor ve ekrana basmıyor. Bu yüzden gecikme/ceza
   hesabı tek başına, sahte veri hazırlamadan test edilebiliyor. Bağımlılık tek yönlü
   olduğu için döngüsel import da oluşmuyor.
2. **Decimal:** `python -c "print(0.1+0.2)"` çıktısı `0.30000000000000004`. Float ikili
   tabanda tutulduğu için parada kuruş hatası çıkar. `Decimal("2.50")` metinden üretilir,
   tam tutulur ve `quantize(Decimal("0.01"))` ile 2 ondalığa yuvarlanır. JSON'a da para
   `"47.50"` gibi metin olarak yazılır ki float'a dönüşüp hassasiyet kaybolmasın.
3. **İade edilmiş kitap:** Föydeki formül `bugun - alis_gunu` diyor, ancak kitap iade
   edildiyse "bugün" yerine iade tarihi kullanılıyor. Aksi halde kitabı getirmiş bir üyenin
   cezası her gün artmaya devam ederdi.
4. **Bozuk satır:** Tek bir hatalı satır yüzünden bütün raporun üretilememesi kullanıcı
   için daha kötü. Bu yüzden satır atlanıyor, sayılıyor ve kullanıcıya bildiriliyor. Buna
   karşılık dosya yoksa veya başlık yanlışsa veri hiç güvenilir olmadığı için program
   anlamlı bir hata mesajıyla (çıkış kodu 1) duruyor.
5. **Zorlayan nokta:** Bozuk satırın tanımı. Boş alan ve hatalı tarihin yanında olmayan
   üye/kitaba işaret eden ödünç, tekrarlanan id ve alıştan önceki iade tarihi de bozuk
   sayıldı. Örnek veriye bu durumların her biri bilerek eklendi ve testlerle denendi.

## Yapay Zekâ Kullanımı

- **Nerede kullanıldı:** Proje iskeleti, kodun tamamı, testler, örnek veri ve bu README
  yapay zekâ asistanı ile oluşturuldu. Asistandan föydeki her maddeyi karşılaması istendi.
- **Kontrol ve doğrulama:** `python -m pytest -q` ile 22 testin geçtiği ve föydeki
  `--gecikenler`, `--ceza U01`, `--json rapor.json` ve menülü mod komutlarının örnek veriyle
  çalıştığı denendi. Olmayan veri klasörü verildiğinde programın çökmeden hata verdiği
  kontrol edildi.
- **Reddedilen / değiştirilen karar:** Commit'ler başlangıçta aynı dakikada atıldı.
  Geçmişi süreç boyunca yapılmış gibi göstermek için commit saatlerini değiştirme yoluna
  gidilmedi; bundan sonraki değişiklikler gerçek zamanında ayrı commit olarak atılıyor.
