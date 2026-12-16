# Berwise web sitesi (www.berwise.com.tr)

Paperwork işlerinden bağımsız, kişisel proje.

## Klasörler

| Klasör | İçerik |
|---|---|
| `site/` | Yayına giden statik site (Cloudflare Pages'e bu klasör yüklenir) |
| `src/content.json` | Tüm metinler, TR + EN. **İçerik değişikliği yalnız burada yapılır** |
| `src/template.html` | Sayfa şablonu (iki dil ortak) |
| `site/assets/css/style.css` | Tasarım |
| `tools/build.py` | `src` → `site/index.html` + `site/en/index.html` |
| `tools/make_logo.py` | Logoyu SVG olarak yeniden üretir |
| `logo-dosyalari/` | Logo: SVG + saydam PNG (sosyal medya, antetli kâğıt vb.) |
| `_work/` | Geçici çalışma dosyaları; silinebilir (make_logo.py yazı tiplerini buradan okur) |

## Güncelleme

```powershell
python C:\Muhammet\berwise-web\tools\build.py
# önizleme:
python -m http.server 8765 --directory C:\Muhammet\berwise-web\site
# tarayıcı: http://127.0.0.1:8765/
```

## Bekleyenler

- İletişim bilgileri (e-posta, telefon, adres): `src/content.json` → `contact`; şablonda `Yakında` yazan alanlar.
- MERSİS / ticaret sicil no: alt bilgiye eklenecek.
- İletişim formu ya da analitik eklenirse KVKK aydınlatma metni + çerez politikası gerekir.
- Sosyal paylaşım görseli (og:image) eklenebilir.
