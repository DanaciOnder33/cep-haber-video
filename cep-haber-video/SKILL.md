---
name: cep-haber-video
description: Konuşan 3B cep telefonu karakteriyle dikey, Türkçe seslendirmeli haber videosu (Shorts, Reels, TikTok) hazırlar. Haber videosu, gündem videosu ya da telefon karakterli video istendiğinde kullan.
---

# Telefon karakterli haber videosu

Çıktı: 1080x1920, 25-50 saniyelik, Türkçe seslendirmeli MP4. Sunucu, canlanmış bir cep telefonu. Kullanıcı konuyu verir ya da sen seçersin; gerisini sen yaparsın. Ona bir şey yazdırma.

## 0. Marka

Çalışma klasöründe `marka.json` yoksa kullanıcıya kanal adını ve ana rengini sor, `assets/marka.json` dosyasını örnek alıp çalışma klasörüne yaz. `logo` boşsa kanal adından otomatik tabela çizilir; kullanıcının logosu varsa kare PNG yolunu yaz. Başka bir kanalın adını, logosunu ya da kimliğini taklit etme.

## 1. Konu seç (kullanıcı vermediyse)

- Bugünün haberlerini web'de tara. **Ölçüt: izleyicinin cebini ilgilendirmeli.** Maaş, zam, vergi, altın, döviz, akaryakıt, kira, fatura, market, faiz, emekli, destekler. Savaş ve dış haberleri, cebe etkisi (petrol, altın, fiyatlar) üzerinden ele al.
- Kanalda yakın zamanda işlenen konuyu tekrar etme: YouTube Studio'daki son videolara bak.
- Son 24 saatte gerçekten yeni bir gelişme yoksa ya da doğrulanamıyorsa video yapma, nedenini söyle.

## 2. Doğrula

- Her rakam, tarih ve karar için **en az üç bağımsız haber kaynağı** bul; varsa resmî kaynağı da aç (bakanlık, TÜİK, Merkez Bankası, Resmî Gazete). Aynı ajans metnini kopyalayan siteler tek kaynak sayılır.
- Kaynaklar çelişiyorsa o bilgiyi kullanma. "Belli oldu mu", "ne kadar olacak" başlıklarını kesin haber sanma. Tahmini kesinmiş gibi verme.
- Haberin tarihini kontrol et. Altın ve döviz gibi anlık fiyatlarda saati seslendirmede söyle.
- Farkları ve yüzdeleri kodla hesapla.
- Yatırım tavsiyesi verme: "al", "sat", "kaçırma", "yükselecek" deme.
- Siyasi konularda taraf tutma; iddiayı sahibine bağla, soruyu tarafsız sor. Gerçek kişilere söylemedikleri söz yazma.
- Ölüm, savaş, afet: yalnız `giris`, `sakin`, `kule`, `soru` ve `kapanis` sahnelerini kullan. Şaka, altın yağmuru ve ezilme yok. Can kaybını eğlence malzemesi yapma; öyle bir haberi cebe etkisi yoksa hiç işleme.

## 3. JSON yaz

Örnek: `assets/ornek.json`. İlk sahne `giris`: sabah "Bugünkü ilk gündemimiz, <konu>.", sonraki videolarda "Sıradaki gündemimiz, <konu>.". Sondan bir önceki sahne `soru`, son sahne `kapanis`. Toplam 7-11 sahne.

`ses`: 1-2 kısa, konuşma dilinde cümle. Sayıları yazıyla yaz ("otuz altı bin"). Ekrandaki yazı tek bilgi olsun, tekrar etme.

| tip | alanlar | hareket |
|---|---|---|
| giris | konu (en çok 18 harf) | gökten düşer, konuyu fırlatır |
| firlat | buyuk, [ust], [para:false] | rakamı ağzından püskürtür |
| dusen | buyuk, [ilk] | eski rakam gider, yenisi tepesine düşer |
| altin | buyuk, [ust] | zıplar, altın saçar (kazanç, altın) |
| parmak | buyuk, [ust] | parmağında para çevirir |
| kule | a, b (sayı), a_yazi, b_yazi, b_ad, [a_ad] | iki sayıyı oranlı kulelerle karşılaştırır |
| fark | buyuk, [ust] | yalnız `kule`den hemen sonra; yetişmeye çalışır |
| sisme | ilk, buyuk, [ust], iki cümle | şişip yeni rakamı patlatır |
| carpan | buyuk, [ust] | tarih ya da tek bilgi, döner |
| sakin | buyuk, [ust] | hareketsiz, ciddi anlatım |
| soru | buyuk (en çok 13 harf) | kameraya yaklaşır, yoruma çağırır |
| kapanis | yok; ses: kanal adı ve slogan | logo |

`buyuk` en çok 9, `ust` en çok 15, `a_yazi`/`b_yazi` en çok 8 harf.

## 4. Üret

Çalışma klasöründe:

1. `python3 -W ignore <beceri>/scripts/uret.py video.json kare` → `kareler.jpg`. Aç ve bak: taşan, kesilen, üst üste binen yazı ve yanlış rakam var mı? Düzelt.
2. `python3 -W ignore <beceri>/scripts/uret.py video.json video` → tam kalite MP4 ve `... yukle.mp4` (3,6 MB altı). Saniye başına yaklaşık 12 saniye sürer; uzun videoda arka planda çalıştırıp bekle.
3. Tam kalite MP4'ü kullanıcıya gönder.

## 5. YouTube'a yükle (yalnız kullanıcı isterse)

Tarayıcı aracı varsa kullanıcının açık oturumundan yükle.

1. `https://studio.youtube.com/channel/<youtube_kanal_kimligi>/videos/upload?d=ud` aç, sol üstteki kanal adını kontrol et. Kimlik boşsa kullanıcıya kanalını sor.
2. `yukle.mp4` dosyasını yükle. Başlık en çok 70 harf, açıklamada özet, soru, kaynak adları ve 4-5 etiket.
3. "Çocuklara özel" ve "ücretli tanıtım" sorularını kullanıcının verdiği bilgiye göre yanıtla. "Yapay zekâ kullanımı": **Evet**.
4. Görünürlük: **Gizli**. Kullanıcı o videoyu açıkça onaylamadan herkese açma.

Oturum kapalıysa ya da doğrulama çıkarsa dur ve söyle. Şifre girme, doğrulama çözme. Mevcut videoları silme ya da değiştirme.

## Değişmeyenler

Kapanıştaki "Ses ve animasyon yapay zekâ ile üretildi." notunu kaldırma. Karakterin kaynağı `scripts/kaynak/`; değiştirirsen `three@0.188` ve `opentype.js@2` ile esbuild'den geçirip `assets/film.b.js` dosyasını yenile.
