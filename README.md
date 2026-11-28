# ascii-gallery

Ünlü tabloları terminalde renkli ASCII sanatına çeviren küçük bir proje.
Çalıştırdığında resmin ortasından yakın bir kesitle başlıyor, sonra
yavaşça uzaklaşıp (zoom-out) tüm tabloyu gösteriyor.

Aşağıda her proje klasöründe hangi tablonun olduğunu ve sonunda ekranda
neyin belirdiğini görebilirsin.

## project1_starry_night — Yıldızlı Gece (Van Gogh, 1889)

![Starry Night ASCII önizleme](project1_starry_night/assets/preview.png)

## project2_water_lilies — Water Lilies, Setting Sun (Monet, 1907)

![Water Lilies ASCII önizleme](project2_water_lilies/assets/preview.png)

## Nasıl çalıştırılır

Gereken tek şey Python 3 ve birkaç kütüphane.

```bash
pip install -r requirements.txt
python3 project1_starry_night/starry_night.py
python3 project2_water_lilies/water_lilies.py
```

Birkaç ipucu:

- Çalıştırmadan önce terminal penceresini olabildiğince büyük aç. Resim,
  terminal boyutuna göre ayarlanıyor; pencere ne kadar büyükse detay da o
  kadar fazla oluyor.
- Terminalinin karanlık bir tema kullanması ve "truecolor" desteklemesi
  gerekiyor (Mac'teki Terminal ve iTerm2 zaten destekliyor).
- Animasyonu erken durdurmak istersen Ctrl+C yeterli.

## Klasör yapısı

```
ascii-gallery/
  common/
    ascii_engine.py     # resmi ASCII ızgarasına çevirip zoom-out animasyonunu çalıştıran asıl motor
    render_preview.py   # README'deki önizleme görsellerini üretmek için kullanılan yardımcı script
    fetch_image.py      # yeni bir proje için internetten tablo indirmeye yarayan yardımcı script
  project1_starry_night/
    assets/
      starry_night.jpg  # orijinal tablo
      preview.png        # ASCII halinin ekran görüntüsü
    starry_night.py       # bu proje için çalıştırılacak dosya
  project2_water_lilies/
    assets/
      water_lilies.jpg  # orijinal tablo
      preview.png        # ASCII halinin ekran görüntüsü
    water_lilies.py       # bu proje için çalıştırılacak dosya
  project3_.../            # bir sonraki tablo, aynı yapıda
```

Her proje klasörü kendi içinde bağımsız: bir `assets/` klasörü ve
`common/ascii_engine.py` motorunu çağıran kısa bir script içeriyor.

## Yeni bir tablo eklemek istersen

1. Telif hakkı olmayan bir görsel bul (Wikimedia Commons iyi bir kaynak —
   dosyanın küçük kalması için `.../thumb/.../1280px-...jpg` gibi bir URL
   seç).
2. `mkdir -p projectN_isim/assets` komutuyla klasörü oluştur.
3. `python3 common/fetch_image.py <url> projectN_isim/assets/isim.jpg`
   komutuyla görseli indir.
4. `project1_starry_night/starry_night.py` dosyasını kopyala, içindeki
   `IMAGE` yolunu ve başlığı yeni tabloya göre güncelle.
5. İstersen önizleme görselini de şu komutla üret:
   `python3 common/render_preview.py projectN_isim/assets/isim.jpg projectN_isim/assets/preview.png`
   ve README'ye ekle.
