# Kredit kartları üzrə gecikmələr

[English](README.md) · [İnteraktiv hesabat](dashboard.html) · [SQL sorğuları](sql/03_analysis.sql)

Bank yalnız son ayın ödəniş statusuna baxanda hansı məlumatı gözdən qaçırır? Layihə bu sualı Tayvanda 30 000 kredit kartı müştərisinin 2005-ci ilin aprel–sentyabr aylarına aid məlumatları ilə araşdırır.

[SQLite sorğuları](sql/02_views.sql) aylıq ödəniş statusundakı dəyişiklikləri hesablayır. [Python skripti](build.py) nəticələri yoxlayır və interaktiv hesabatı hazırlayır.

## Əsas nəticə

Sentyabrda ödəniş kodu sıfır və ya mənfi olan 23 182 müştəri avqust tarixçəsinə görə iki qrupa ayrılır.

| Avqustda ödəniş kodu | Müştəri sayı | Növbəti ay defolt halları | Defolt faizi |
|---|---:|---:|---:|
| Sıfır və ya mənfi | 22 735 | 3 037 | 13,36% |
| 2 və ya daha yüksək | 447 | 170 | 38,03% |

İki qrup arasında **24,67 faiz bəndi** fərq var. Kiçik qrupda defolt faizi daha yüksəkdir. Defolt hallarının çoxu isə böyük qrupa aiddir. Buna görə bankın aylıq hesabatında faizlə yanaşı müştəri sayını və əvvəlki ayın statusunu da göstərmək faydalıdır.

## Niyə ehtiyatlı olmaq lazımdır?

Ən azı iki aylıq gecikmə kodu olanların sayı avqustda 4 410, sentyabrda 3 130 olub. Bu qrupdan çıxan 2 271 müştərinin 1 824-ü sentyabrda bir aylıq gecikmə qrupuna keçib. Bütün seçmədə bir aylıq gecikmə kodunun sayı 28-dən 3 688-ə yüksəlib. Azalmanın səbəbini izah etmək üçün əvvəlcə aylıq kodlaşdırma qaydalarını yoxlamaq lazımdır.

Mənbə −2 və 0 kodlarını tam izah etmir. Buna görə sıfır və mənfi kodlar borcun bağlandığını göstərmir. Defolt UCI məlumatındakı növbəti aya aid göstəricidir. Nəticələr hazırkı Azərbaycan bank sektoruna şamil edilmir.

## İstifadə

1. ZIP-i qovluğa çıxar, **dashboard.html** faylını brauzerdə aç və yuxarıda **AZ** düyməsinə bas.
2. Sentyabr üzrə hesab məbləğinin kredit limitinə nisbətini seç. Qrafik həmin müştərilərin altı aylıq tarixçəsini göstərir.
3. **Sətir üzrə pay** avqustdakı qrupun sentyabrda necə bölündüyünü göstərir. **Defolt faizi** seçilən xanadakı müştərilərin hansı hissəsinin növbəti ay defolt etdiyini göstərir.

Python 3.10+ və SQLite 3.25+ ilə yenidən hesablamaq üçün layihə qovluğunda bu əmrləri işə sal.

```sh
python build.py --db
python -m unittest discover -s tests -v
```

Mənbə — I-Cheng Yeh, [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Layihə üçün sütunlar seçilib, adları dəyişdirilib və göstəricilər hesablanıb.

**Mənbənin yoxlanması.** SHA-256 faylın məzmunundan hesablanan yoxlama dəyəridir. `prepare.py` bu dəyər dəyişəndə əvvəlki məlumatların üzərinə yazmır. Dəyişiklik yaranarsa, əvvəlcə mənbənin versiyası və sütunları yoxlanmalıdır.
