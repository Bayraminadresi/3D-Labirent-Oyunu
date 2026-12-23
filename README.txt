3D Labirent Oyunu

3D Labirent Oyunu, birinci şahıs bakış açısıyla oynanan, zorluk seviyesine göre
üretilmiş labirentleri keşfetmenizi sağlayan bir Python oyunudur. Oyunda,
labirentin içinde ilerleyerek çıkış noktasına ulaşmaya çalışırsınız. Her oyun
başlangıcında görsel tema ve müzik rastgele seçilir, böylece her deneyim farklı
hissettirir.


Özellikler

- 3D birinci şahıs kamera
- 3 farklı zorluk seviyesi (Kolay 10x10, Orta 15x15, Zor 20x20)
- Her seviyede rastgele seçilen labirent varyasyonu
- 10 farklı görsel tema (renk paletleri, zemin desenleri, duvar desenleri)
- Müzik desteği (menü müziği ve oyun müziği)
- Minimap ile konum takibi
- Fare ve klavye ile tam kontrollü hareket


Kullanılan Kütüphaneler

- GLFW (pencere yönetimi ve girdi işleme)
- PyOpenGL (3D grafik render)
- NumPy (matematiksel işlemler)
- Ses için Windows winmm API kullanılır, harici kütüphane gerekmez.


Kurulum ve Çalıştırma

1. Gereksinimleri yükleyin

Proje klasöründe aşağıdaki komutu çalıştırarak gerekli Python paketlerini kurun:

pip install glfw PyOpenGL numpy



2. Ses dosyalarını hazırlayın

Oyunun düzgün çalışması için aşağıdaki .wav dosyalarını labirent.py ile aynı
klasöre koyun:

- fon.wav (Menü ve zorluk seçimi ekranlarında çalacak fon müziği)
- 1.wav (Labirent oynanırken çalacak müzik)



3. Oyunu başlatın

python labirent.py


Kontrol Tuşları

W veya Yukarı Ok       : İleri yürü
S veya Aşağı Ok        : Geri yürü
A                      : Sola kay (strafe)
D                      : Sağa kay (strafe)
Sol Ok                 : Sola dön
Sağ Ok                 : Sağa dön
Fare hareketi (oyun içinde) : Bakış açısını değiştir
Esc                    : Oyundan çık (pencere kapanır)
Enter (menüde)         : Seçimi onayla
Yukarı/Aşağı Ok (menüde) : Seçenekler arasında gezin




Proje Dosyaları

labirent.py : Ana oyun döngüsü, 3D çizim, oyun durumu yönetimi
options.py  : Zorluk seviyelerine göre labirent haritaları (0: yol, 1: duvar, 2: çıkış)
texture.py  : 10 görsel tema tanımı ve yardımcı fonksiyonlar
sounds.py   : Windows winmm ile müzik çalma/durdurma işlevleri


Geliştirme Notları

- Tüm labirentler başlangıç noktası olarak (1,1) kabul eder.
- Çıkış hücresi 2 ile işaretlenmiştir.
- Oyun kazanıldığında 3 saniye sonra otomatik olarak ana menüye dönülür.
- Tema ve müzik her yeni oyun başlangıcında rastgele seçilir.



Lisans

Kod MIT lisanslıdır (LICENSE dosyası).
fon.wav ve 1.wav bu lisansın kapsamında değildir: kaynakları bilinmiyor, hakları
sahiplerine aittir. Oyunu paylaşırken ya da değiştirirken kendi müziklerinizi koyun.

The code is under the MIT License. The music files fon.wav and 1.wav are not
covered by it; their origin is unknown and all rights stay with their owners.



İyi eğlenceler!