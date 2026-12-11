# Cyber Arena - Taktik Hayatta Kalma Oyunu

Python ve `pygame` (`pygame-ce`) kullanılarak geliştirilmiş, 60 FPS akıcılığında çalışan, üstten görünümlü (top-down) bir taktik aksiyon ve hayatta kalma oyunudur.

## Özellikler

- **4 Farklı Düşman Sınıfı:** Standart Piyade, hızlı Komando, enerji kalkanlı Ağır Zırhlı ve her 45 saniyede bir sahaya inen çoklu atış yapabilen Düşman Komutanı (Boss).
- **Seviye ve Geliştirme Sistemi:** Etkisiz hale getirilen düşmanlardan düşen enerji kristalleri toplanarak rütbe atlanır ve her rütbede 3 rastgele teçhizat kartından (Çoklu Namlu, Seri Tetik, Ağır Mühimmat, Hafif Zırh, Taktik Radar, Sağlık Kiti) biri seçilir.
- **Taktik Depar (Dash) ve Kombo Mekaniği:** `SPACE` tuşu ile kısa süreli dokunulmazlık sağlayan hızlı atılma hareketi yapılır; peş peşe düşman etkisiz hale getirildiğinde puan çarpanı artar.
- **Prosedürel Grafik ve Animasyon:** Harici resim dosyalarına ihtiyaç duymadan tüm karakter sprite'ları, yürüme animasyonları, namlu parlamaları ve taktik radar arka planı kodla çizilip önbelleğe alınmıştır.
- **Kalıcı Rekor Kaydı:** En yüksek skor, ulaşılan maksimum rütbe ve toplam etkisiz hale getirilen düşman sayısı `neon_rekorlar.json` dosyasında saklanır.

## Kontroller

- **W / A / S / D veya Yön Tuşları:** Karakter hareketi
- **Fare (Sol Tık Basılı):** Nişan alma ve ateş etme
- **SPACE (Boşluk):** Taktik Depar (Dash)
- **1 / 2 / 3 veya Fare Tıklaması:** Rütbe atlama ekranında geliştirme kartı seçimi
- **R:** Oyun bittiğinde yeniden başlatma

## Kurulum ve Çalıştırma

1. Depoyu bilgisayarınıza indirin veya klonlayın:
   ```bash
   git clone [https://github.com/KULLANICI_ADIN/cyber-arena-python.git](https://github.com/KULLANICI_ADIN/cyber-arena-python.git)
   cd cyber-arena-python
   ```
2. Gerekli kütüphaneyi yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
   *(Python 3.15+ sürümlerinde `pip install pygame-ce` kullanılması önerilir.)*
3. Oyunu başlatın:
   ```bash
   python neon_arena.py
   ```

## Yapay Zeka Kullanım Süreci

Bu proje geliştirilirken fikir aşamasından son testlere kadar yapay zeka desteğinden aktif olarak yararlanılmıştır:

1. **Fikir ve Mimari Tasarım:** Klasik konsol uygulamaları yerine Nesne Yönelimli Programlama (OOP) yapısını (`Oyuncu`, `Dusman`, `Mermi`, `XpKristali`, `ArkaPlan`, `Oyun` sınıfları) kullanmaya uygun bir oyun mimarisi planlandı.
2. **Matematik ve Fizik Hesaplamaları:** Fare konumuna göre nişan alma açısı (`math.atan2`), çapraz hareketlerde hız dengesini koruyan birim vektör normalizasyonu ve Öklid mesafesi (`math.hypot`) ile çarpışma kontrolleri kurgulandı.
3. **Performans İyileştirme ve Hata Ayıklama:** Her karede yeniden font oluşturulmasından kaynaklanan donma sorunu tespit edilerek fontlar ve prosedürel çizilen asker yüzeyleri (`pygame.Surface`) önbellek sözlüklerinde (`FONT_ONBELLEK`, `ASKER_ONBELLEK`) tutuldu ve 60 FPS akıcılık sağlandı.