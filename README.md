# Word'den PDF'e

Word belgelerini toplu hâlde PDF'e çeviren, pembe piksel temalı küçük bir Windows programı.
Dönüştürmeyi bilgisayardaki Microsoft Word yapar; dosyalar internete gönderilmez.

![Program penceresi](ekran.png)

## Özellikler

- Tek tek dosya ya da bütün bir klasör eklenebilir (`.docx`, `.doc`, `.docm`, `.rtf`).
- Word dosyaları salt okunur açılır, değiştirilmez.
- Var olan bir PDF'in üstüne yazılmaz; yenisi `ad (1).pdf` olarak kaydedilir.
- Hatalı ya da parolalı bir dosya diğerlerini durdurmaz.

## Gereksinimler

- Windows ve kurulu Microsoft Word
- Python 3.10 veya üstü

## Kurulum ve çalıştırma

```
py -m pip install -r requirements.txt
py word_pdf.pyw
```

Kurulumdan sonra `word_pdf.pyw` dosyasına çift tıklamak da yeterlidir.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `word_pdf.pyw` | Programı başlatır, parçaları bağlar |
| `arayuz.py` | Pencere ve düğmeler |
| `donusturme.py` | Word ile PDF'e dönüştürme |
| `tema.py` | Renkler, yazı tipi, piksel parçalar |

## Yazı tipi

`piksel.ttf`, [Pixelify Sans](https://github.com/eifetx/Pixelify-Sans) yazı tipinin Latin harflerini içerir.
SIL Open Font License 1.1 ile dağıtılır; lisans metni `piksel-lisans.txt` dosyasındadır.
