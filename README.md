# super-ai-bot

Telegram komut botu. Bu sürümde yapay zekâ yanıt servisi, ödeme doğrulama ve ücretli üyelik bulunmaz. Eski fiyat/IBAN mesajı, olmayan bir üyeliğe ödeme istenmesini önlemek için devre dışıdır.

## Yerel başlatma

Python 3.10+ ile `pip install -r requirements.txt` çalıştırın.
Bu dosya doğrudan ve dolaylı bağımlılıkların sürümlerini ve SHA-256 değerlerini sabitler.
BotFather'dan aldığınız bot tokenını yerel `TELEGRAM_BOT_TOKEN` ortam değişkenine güvenli biçimde tanımlayın; tokenı koda, sohbete veya Git'e eklemeyin.
Ardından `python ai_bot.py` çalıştırın. Aynı token için tek polling süreci kullanın.

Komutlar: `/start`, `/help`, `/premium`. Diğer metinlere mevcut yetenek sınırı açıklanır.
Modülü import etmek ağı başlatmaz. Eksik/geçersiz yapılandırmada çıkış kodu 2 döner.

## Kontrol

`python -m unittest -v`

Testler sahte Telegram istemcisiyle çevrimdışı çalışır. Canlı Telegram bağlantısını veya AI kalitesini doğrulamaz.

## Kalan işler

- Gerçek AI yanıt servisi, kullanım sınırları ve hata yönetimi.
- Satıştan önce açık hizmet kapsamı, onaylanmış fiyatlar, ödeme sağlayıcısı ve doğrulanmış üyelik akışı.
- Test hesabında Telegram kabul testi ve yetkili ortamda tek süreç olarak çalıştırma.


## Güvenli hata davranışı

Token biçimi yerelde kontrol edilir; bu kontrol Telegram yetkisini doğrulamaz.
İstemci tek iş parçacığında çalışır. Telegram/API/yanıt hatasında işlem durur,
ham hata ve token yazdırılmaz; otomatik sonsuz yeniden deneme yapılmaz.
Çıkış kodları: 0 normal durma, 1 çalışma/kapatma hatası, 2 yerel yapılandırma/bağımlılık hatası.
Bu davranış için `polling(non_stop=False)` kullanılır; kütüphane bu API'yi kullanımdan kaldırılmış olarak işaretler.
Sürüm yükseltmelerinde hata davranışı yeniden doğrulanmalıdır.

Çevrimdışı testler için de bağımlılıkları yükleyin. Gerçek istemci testinde soket açılması
engellenir; sahte mesajlar dağıtılır ve API hatası enjekte edilir. Gerçek token kullanılmaz.
Üretime geçiş ayrıca insan onayı, test hesabında kabul, güvenli token saklama, tek süreç
yönetimi ve sınırlı yeniden başlatma politikası gerektirir.
