# Cep Haber Video

Canlanmış bir cep telefonunun sunduğu, dikey (1080x1920), Türkçe seslendirmeli haber videoları üreten bir Claude becerisi. YouTube Shorts, Reels ve TikTok için.

![Önizleme](gorseller/onizleme.jpg)

*A Claude skill that makes vertical, Turkish-voiced news shorts hosted by a talking 3D phone. Brand name, colour, logo and slogan are configurable.*

## Ne yapar

- Konuyu araştırır, rakamları en az üç kaynaktan doğrular, metni yazar.
- 3B karakteri, sesi, müziği ve efektleri birleştirip MP4 çıkarır.
- 12 hazır sahne türü var: rakam fırlatma, kule karşılaştırması, altın yağmuru, ciddi haberler için sakin anlatım ve diğerleri.
- Kendi kanal adın, rengin, logon ve sloganınla çalışır.

## Kurulum

1. [cep-haber-video.skill](cep-haber-video.skill) dosyasını aç ve indirme düğmesine bas.
2. Claude'da becerilerine ekle. Becerilerin açık olduğu bir plan ve kod çalıştırma gerekir.
3. Yeni sohbette yaz: "Altın fiyatları hakkında haber videosu yap." Claude ilk seferde kanal adını ve rengini sorar.

## Elle kullanım

Python 3, FFmpeg (libx265, rubberband) ve Chrome ya da Chromium gerekir. Eksik Python paketlerini kendisi kurar, ses modelini ilk çalıştırmada indirir.

```bash
cp cep-haber-video/assets/marka.json .      # kanal adı, renk, logo
cp cep-haber-video/assets/ornek.json video.json
python3 cep-haber-video/scripts/uret.py video.json kare    # önizleme
python3 cep-haber-video/scripts/uret.py video.json video   # MP4
```

Ekran kartı gerekmez. Bir dakikalık video, iki çekirdekli bir makinede yaklaşık 10-15 dakika sürer.

## Sorumluluk

Yayınladığın haberin doğruluğundan sen sorumlusun. Yayından önce rakamları ve kaynakları kontrol et. Videonun sonundaki yapay zekâ notunu kaldırma: kullanılan ses modelinin lisansı ve birçok platform bunu istiyor. `ornek.json` içindeki rakamlar Aralık 2026 tarihli bir örnektir.

## Lisans

Kod ve karakter: MIT, `LICENSE` dosyasına bak. Üçüncü taraf parçalar: `UCUNCU_TARAF.md`.
