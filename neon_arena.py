import pygame
import random
import math
import json
import os

# --- BAŞLATMA VE EKRAN AYARLARI ---
pygame.init()
GENISLIK, YUKSEKLIK = 1000, 700
FPS = 60
REKOR_DOSYASI = "neon_rekorlar.json"

# --- RENK PALETİ ---
ARKA_PLAN = (12, 15, 22)
BEYAZ = (245, 248, 255)
GRI = (140, 150, 175)
KOYU_METAL = (32, 38, 52)
SILAH_RENGI = (55, 62, 78)

NEON_MAVI = (0, 220, 255)
NEON_YESIL = (57, 255, 20)
NEON_PEMBE = (255, 45, 85)
NEON_TURUNCU = (255, 145, 0)
NEON_MOR = (185, 40, 255)
NEON_SARI = (255, 215, 0)
NEON_TURKUAZ = (0, 255, 190)

ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("CYBER ARENA - Taktik Asker Hayatta Kalma")
pygame.event.pump()
saat = pygame.time.Clock()

FONT_ONBELLEK = {}
GLOW_ONBELLEK = {}
ASKER_ONBELLEK = {}


def font_getir(boyut, kalin=False):
    anahtar = (boyut, kalin)
    if anahtar not in FONT_ONBELLEK:
        try:
            FONT_ONBELLEK[anahtar] = pygame.font.SysFont("segoeui", boyut, bold=kalin)
        except Exception:
            FONT_ONBELLEK[anahtar] = pygame.font.Font(None, boyut)
    return FONT_ONBELLEK[anahtar]


def glow_ciz(yuzey, renk, merkez, yaricap, alfa=45):
    r = max(4, int(yaricap))
    anahtar = (renk, r, alfa)
    if anahtar not in GLOW_ONBELLEK:
        if len(GLOW_ONBELLEK) > 400:
            GLOW_ONBELLEK.clear()
        boyut = r * 4
        surf = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        for katman in range(3, 0, -1):
            katman_r = int(r * (0.7 + katman * 0.4))
            katman_alfa = max(6, alfa // katman)
            pygame.draw.circle(surf, (*renk, katman_alfa), (boyut // 2, boyut // 2), katman_r)
        GLOW_ONBELLEK[anahtar] = surf

    glow_surf = GLOW_ONBELLEK[anahtar]
    yuzey.blit(glow_surf, (int(merkez[0] - glow_surf.get_width() // 2), int(merkez[1] - glow_surf.get_height() // 2)))


def asker_yuzeyi_getir(tur):
    """Üstten görünümlü asker karakterlerini kodla çizer ve önbelleğe alır."""
    if tur in ASKER_ONBELLEK:
        return ASKER_ONBELLEK[tur]

    if tur == "oyuncu":
        boyut = 76
        m = boyut // 2
        s = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        zirh = (25, 110, 175)
        omuz = (40, 155, 225)
        vizor = NEON_MAVI

        # Taktik sırt çantası
        pygame.draw.rect(s, (20, 35, 55), (m - 17, m - 10, 9, 20), border_radius=3)
        pygame.draw.rect(s, omuz, (m - 17, m - 10, 9, 20), 1, border_radius=3)

        # Gövde ve omuz zırhları
        pygame.draw.ellipse(s, zirh, (m - 11, m - 16, 22, 32))
        pygame.draw.circle(s, omuz, (m - 1, m - 14), 7)
        pygame.draw.circle(s, omuz, (m - 1, m + 14), 7)

        # Kollar ve Plazma Tüfeği
        pygame.draw.line(s, omuz, (m, m + 13), (m + 14, m + 5), 5)
        pygame.draw.line(s, omuz, (m + 2, m - 12), (m + 18, m + 3), 5)
        pygame.draw.rect(s, (25, 30, 40), (m + 4, m + 1, 24, 6), border_radius=2)
        pygame.draw.rect(s, vizor, (m + 20, m + 2, 9, 4))  # Parlayan namlu ucu

        # Kask ve parlayan vizör
        pygame.draw.circle(s, (18, 28, 42), (m + 1, m), 10)
        pygame.draw.circle(s, omuz, (m + 1, m), 10, 2)
        pygame.draw.rect(s, vizor, (m + 6, m - 5, 5, 10), border_radius=2)

    elif tur == "takipci":
        boyut = 72
        m = boyut // 2
        s = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        zirh = (150, 25, 45)
        omuz = (210, 45, 75)
        vizor = NEON_PEMBE

        pygame.draw.rect(s, (50, 15, 22), (m - 15, m - 9, 8, 18), border_radius=2)
        pygame.draw.ellipse(s, zirh, (m - 10, m - 15, 20, 30))
        pygame.draw.circle(s, omuz, (m, m - 13), 6)
        pygame.draw.circle(s, omuz, (m, m + 13), 6)

        # Tüfek
        pygame.draw.line(s, omuz, (m, m + 12), (m + 13, m + 4), 4)
        pygame.draw.line(s, omuz, (m + 2, m - 11), (m + 16, m + 3), 4)
        pygame.draw.rect(s, (30, 25, 30), (m + 5, m + 1, 20, 5))
        pygame.draw.rect(s, vizor, (m + 21, m + 2, 5, 3))

        # Kask
        pygame.draw.circle(s, (40, 15, 20), (m + 1, m), 9)
        pygame.draw.circle(s, omuz, (m + 1, m), 9, 2)
        pygame.draw.rect(s, vizor, (m + 6, m - 4, 4, 8), border_radius=2)

    elif tur == "hizli":
        boyut = 66
        m = boyut // 2
        s = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        zirh = (175, 85, 10)
        omuz = (240, 130, 20)
        vizor = NEON_TURUNCU

        # İnce çevik gövde ve çift enerji bıçağı
        pygame.draw.ellipse(s, zirh, (m - 9, m - 13, 18, 26))
        pygame.draw.circle(s, omuz, (m, m - 11), 5)
        pygame.draw.circle(s, omuz, (m, m + 11), 5)

        # İleri uzanan bıçaklar
        pygame.draw.polygon(s, vizor, [(m + 8, m - 12), (m + 24, m - 9), (m + 8, m - 7)])
        pygame.draw.polygon(s, vizor, [(m + 8, m + 12), (m + 24, m + 9), (m + 8, m + 7)])

        # Komando beresi/kaskı
        pygame.draw.circle(s, (45, 25, 10), (m + 1, m), 8)
        pygame.draw.rect(s, vizor, (m + 5, m - 4, 4, 8))

    elif tur == "tank":
        boyut = 96
        m = boyut // 2
        s = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        zirh = (95, 25, 145)
        omuz = (150, 50, 220)
        vizor = NEON_MOR

        # Ağır zırhlı omuzlar ve gövde
        pygame.draw.rect(s, (45, 15, 65), (m - 22, m - 14, 11, 28), border_radius=4)
        pygame.draw.ellipse(s, zirh, (m - 15, m - 22, 30, 44))
        pygame.draw.circle(s, omuz, (m - 2, m - 20), 9)
        pygame.draw.circle(s, omuz, (m - 2, m + 20), 9)

        # Ön tarafta enerji kalkanı
        kalkan_rect = pygame.Rect(m + 8, m - 24, 16, 48)
        pygame.draw.arc(s, vizor, kalkan_rect, -math.pi / 2, math.pi / 2, 5)
        pygame.draw.arc(s, BEYAZ, kalkan_rect, -math.pi / 3, math.pi / 3, 2)

        # Ağır kask
        pygame.draw.circle(s, (30, 12, 45), (m + 2, m), 12)
        pygame.draw.circle(s, omuz, (m + 2, m), 12, 2)
        pygame.draw.rect(s, vizor, (m + 9, m - 6, 5, 12), border_radius=2)

    elif tur == "boss":
        boyut = 136
        m = boyut // 2
        s = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
        zirh = (165, 125, 15)
        omuz = (235, 185, 30)
        vizor = NEON_PEMBE

        # Dev exo-suit sırt reaktörü
        pygame.draw.rect(s, (60, 45, 10), (m - 34, m - 24, 16, 48), border_radius=5)
        pygame.draw.circle(s, NEON_SARI, (m - 28, m - 12), 4)
        pygame.draw.circle(s, NEON_SARI, (m - 28, m + 12), 4)

        # Ana zırhlı gövde
        pygame.draw.ellipse(s, zirh, (m - 24, m - 34, 48, 68))
        pygame.draw.ellipse(s, omuz, (m - 24, m - 34, 48, 68), 3)

        # Çift omuz topu
        pygame.draw.rect(s, (35, 35, 45), (m - 8, m - 42, 38, 12), border_radius=3)
        pygame.draw.rect(s, NEON_SARI, (m + 24, m - 40, 8, 8))

        pygame.draw.rect(s, (35, 35, 45), (m - 8, m + 30, 38, 12), border_radius=3)
        pygame.draw.rect(s, NEON_SARI, (m + 24, m + 32, 8, 8))

        # Merkez ağır top
        pygame.draw.rect(s, (25, 25, 32), (m + 10, m - 6, 36, 12), border_radius=2)
        pygame.draw.rect(s, vizor, (m + 40, m - 4, 8, 8))

        # Komutan kaskı
        pygame.draw.circle(s, (40, 32, 12), (m + 4, m), 17)
        pygame.draw.circle(s, omuz, (m + 4, m), 17, 3)
        pygame.draw.rect(s, vizor, (m + 14, m - 8, 6, 16), border_radius=2)

    ASKER_ONBELLEK[tur] = s
    return s


def rekorlari_oku():
    if os.path.exists(REKOR_DOSYASI):
        try:
            with open(REKOR_DOSYASI, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"en_yuksek_skor": 0, "en_yuksek_seviye": 1, "toplam_yok_edilen": 0}


def rekorlari_kaydet(veriler):
    with open(REKOR_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(veriler, f, ensure_ascii=False, indent=4)


# --- ANİMASYONLU TAKTİK ÜS ARKA PLANI ---
class ArkaPlan:
    def __init__(self):
        self.zaman = 0.0
        self.radar_acisi = 0.0
        self.parcaciklar = []
        renkler = [NEON_MAVI, NEON_TURKUAZ, NEON_SARI, GRI]
        for _ in range(55):
            self.parcaciklar.append({
                "x": random.uniform(0, GENISLIK),
                "y": random.uniform(0, YUKSEKLIK),
                "vx": random.uniform(-0.3, 0.3),
                "vy": random.uniform(0.2, 0.7),
                "boyut": random.choice([1, 2]),
                "renk": random.choice(renkler),
                "faz": random.uniform(0, math.pi * 2)
            })

    def guncelle(self):
        self.zaman += 0.03
        self.radar_acisi += 0.015
        for p in self.parcaciklar:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["y"] > YUKSEKLIK:
                p["y"] = 0
                p["x"] = random.uniform(0, GENISLIK)
            if p["x"] < 0:
                p["x"] = GENISLIK
            elif p["x"] > GENISLIK:
                p["x"] = 0

    def ciz(self, yuzey):
        yuzey.fill(ARKA_PLAN)

        # Kayan metalik zemin karoları
        kayma = int((self.zaman * 12) % 60)
        cizgi_renk = (20, 26, 38)
        for x in range(kayma - 60, GENISLIK + 60, 60):
            pygame.draw.line(yuzey, cizgi_renk, (x, 0), (x, YUKSEKLIK))
        for y in range(kayma - 60, YUKSEKLIK + 60, 60):
            pygame.draw.line(yuzey, cizgi_renk, (0, y), (GENISLIK, y))

        # Merkezdeki büyük taktik radar halkaları ve dönen tarayıcı çizgi
        merkez = (GENISLIK // 2, YUKSEKLIK // 2)
        for r in (130, 250, 370):
            pygame.draw.circle(yuzey, (18, 32, 44), merkez, r, 1)

        tarama_x = merkez[0] + math.cos(self.radar_acisi) * 420
        tarama_y = merkez[1] + math.sin(self.radar_acisi) * 420
        pygame.draw.line(yuzey, (16, 48, 62), merkez, (int(tarama_x), int(tarama_y)), 2)

        # Uçuşan kıvılcım/toz parçacıkları
        for p in self.parcaciklar:
            parlaklik = 0.5 + 0.5 * math.sin(self.zaman * 2 + p["faz"])
            renk = tuple(int(c * parlaklik) for c in p["renk"])
            pygame.draw.circle(yuzey, renk, (int(p["x"]), int(p["y"])), p["boyut"])


# --- EKRANDA SÜZÜLEN YAZI ---
class UcusanYazi:
    def __init__(self, x, y, metin, renk):
        self.x = x
        self.y = y
        self.metin = metin
        self.renk = renk
        self.omur = 40

    def guncelle(self):
        self.y -= 1.1
        self.omur -= 1

    def ciz(self, yuzey):
        if self.omur > 0:
            yazi = font_getir(14, True).render(self.metin, True, self.renk)
            yuzey.blit(yazi, (int(self.x - yazi.get_width() // 2), int(self.y)))


# --- PARÇACIK EFEKTİ ---
class Parcacik:
    def __init__(self, x, y, renk, hiz_carpani=1.0, boyut_aralik=(3, 6)):
        self.x = x
        self.y = y
        aci = random.uniform(0, 2 * math.pi)
        hiz = random.uniform(1.5, 5.8) * hiz_carpani
        self.vx = math.cos(aci) * hiz
        self.vy = math.sin(aci) * hiz
        self.omur = random.randint(16, 32)
        self.max_omur = self.omur
        self.renk = renk
        self.boyut = random.randint(*boyut_aralik)

    def guncelle(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.93
        self.vy *= 0.93
        self.omur -= 1

    def ciz(self, yuzey):
        if self.omur > 0:
            oran = self.omur / self.max_omur
            mevcut_boyut = max(1, int(self.boyut * oran))
            pygame.draw.circle(yuzey, self.renk, (int(self.x), int(self.y)), mevcut_boyut)


# --- ENERJİ PAKETİ / KÜNYE (XP) ---
class XpKristali:
    def __init__(self, x, y, deger=15):
        self.x = x
        self.y = y
        self.deger = deger
        self.yaricap = 7 if deger < 40 else 10
        self.renk = NEON_YESIL if deger < 40 else NEON_SARI
        self.aci = random.uniform(0, math.pi)

    def guncelle(self, oyuncu):
        self.aci += 0.08
        dx = oyuncu.x - self.x
        dy = oyuncu.y - self.y
        mesafe = math.hypot(dx, dy)

        if mesafe < oyuncu.cekim_yaricapi and mesafe > 0:
            hiz = 8.0
            self.x += (dx / mesafe) * hiz
            self.y += (dy / mesafe) * hiz

    def ciz(self, yuzey):
        glow_ciz(yuzey, self.renk, (self.x, self.y), self.yaricap, alfa=40)
        noktalar = []
        for i in range(4):
            a = self.aci + i * (math.pi / 2)
            r = self.yaricap * (1.2 if i % 2 == 0 else 0.75)
            noktalar.append((self.x + math.cos(a) * r, self.y + math.sin(a) * r))
        pygame.draw.polygon(yuzey, self.renk, noktalar)
        pygame.draw.polygon(yuzey, BEYAZ, noktalar, 1)


# --- MERMİ SINIFI ---
class Mermi:
    def __init__(self, x, y, aci, hiz, hasar, renk, dusman_mermisi=False):
        self.x = x
        self.y = y
        self.aci = aci
        self.vx = math.cos(aci) * hiz
        self.vy = math.sin(aci) * hiz
        self.hasar = hasar
        self.renk = renk
        self.dusman_mermisi = dusman_mermisi
        self.yaricap = 6 if dusman_mermisi else 5

    def guncelle(self):
        self.x += self.vx
        self.y += self.vy

    def ekran_disinda_mi(self):
        return (
            self.x < -30 or self.x > GENISLIK + 30 or
            self.y < -30 or self.y > YUKSEKLIK + 30
        )

    def ciz(self, yuzey):
        kuyruk_x = self.x - self.vx * 1.8
        kuyruk_y = self.y - self.vy * 1.8
        pygame.draw.line(yuzey, self.renk, (int(kuyruk_x), int(kuyruk_y)), (int(self.x), int(self.y)), 4)
        glow_ciz(yuzey, self.renk, (self.x, self.y), self.yaricap, alfa=45)
        pygame.draw.circle(yuzey, BEYAZ, (int(self.x), int(self.y)), max(2, self.yaricap - 2))


# --- OYUNCU ASKER SINIFI ---
class Oyuncu:
    def __init__(self):
        self.x = GENISLIK // 2
        self.y = YUKSEKLIK // 2
        self.yaricap = 18
        self.hiz = 4.6
        self.max_can = 100
        self.can = 100

        self.ates_bekleme = 14
        self.ates_sayaci = 0
        self.namlu_atesi = 0
        self.mermi_hasari = 25
        self.mermi_sayisi = 1
        self.cekim_yaricapi = 115

        self.dash_suresi = 0
        self.dash_bekleme = 0
        self.dash_max_bekleme = 90
        self.dash_izleri = []

        self.adim_fazi = 0.0
        self.hareket_ediyor = False

        self.seviye = 1
        self.xp = 0
        self.gereken_xp = 100
        self.hasar_koruma = 0

    def guncelle(self, tuslar, parcaciklar):
        if self.ates_sayaci > 0:
            self.ates_sayaci -= 1
        if self.namlu_atesi > 0:
            self.namlu_atesi -= 1
        if self.dash_bekleme > 0:
            self.dash_bekleme -= 1
        if self.hasar_koruma > 0:
            self.hasar_koruma -= 1

        dx, dy = 0, 0
        if tuslar[pygame.K_w] or tuslar[pygame.K_UP]:
            dy -= 1
        if tuslar[pygame.K_s] or tuslar[pygame.K_DOWN]:
            dy += 1
        if tuslar[pygame.K_a] or tuslar[pygame.K_LEFT]:
            dx -= 1
        if tuslar[pygame.K_d] or tuslar[pygame.K_RIGHT]:
            dx += 1

        uzunluk = math.hypot(dx, dy)
        self.hareket_ediyor = uzunluk > 0
        if uzunluk > 0:
            dx /= uzunluk
            dy /= uzunluk
            self.adim_fazi += 0.28
            if random.random() < 0.45:
                parcaciklar.append(
                    Parcacik(self.x, self.y, (90, 105, 130), hiz_carpani=0.25, boyut_aralik=(2, 3))
                )

        if self.dash_suresi > 0:
            self.dash_izleri.append((self.x, self.y, 10))
            self.dash_suresi -= 1

        self.dash_izleri = [(ix, iy, omur - 1) for (ix, iy, omur) in self.dash_izleri if omur > 1]

        aktif_hiz = self.hiz * 2.7 if self.dash_suresi > 0 else self.hiz
        self.x += dx * aktif_hiz
        self.y += dy * aktif_hiz

        self.x = max(self.yaricap, min(GENISLIK - self.yaricap, self.x))
        self.y = max(self.yaricap, min(YUKSEKLIK - self.yaricap, self.y))

    def dash_yap(self):
        if self.dash_bekleme == 0:
            self.dash_suresi = 10
            self.dash_bekleme = self.dash_max_bekleme
            self.hasar_koruma = 15
            return True
        return False

    def ates_et(self, hedef_x, hedef_y):
        if self.ates_sayaci > 0:
            return []

        self.ates_sayaci = self.ates_bekleme
        self.namlu_atesi = 3
        ana_aci = math.atan2(hedef_y - self.y, hedef_x - self.x)
        mermiler = []

        # Mermiyi tüfeğin ucundan çıkar
        namlu_x = self.x + math.cos(ana_aci) * 26
        namlu_y = self.y + math.sin(ana_aci) * 26

        yayilim = 0.14
        baslangic_acisi = ana_aci - (yayilim * (self.mermi_sayisi - 1)) / 2

        for i in range(self.mermi_sayisi):
            aci = baslangic_acisi + i * yayilim
            mermiler.append(Mermi(namlu_x, namlu_y, aci, 11.5, self.mermi_hasari, NEON_MAVI))

        return mermiler

    def ciz(self, yuzey, fare_x, fare_y):
        aci = math.atan2(fare_y - self.y, fare_x - self.x)

        for ix, iy, omur in self.dash_izleri:
            glow_ciz(yuzey, NEON_MAVI, (ix, iy), 14, alfa=omur * 6)

        # Mıknatıs çekim alanı halkası
        pygame.draw.circle(yuzey, (22, 48, 62), (int(self.x), int(self.y)), int(self.cekim_yaricapi), 1)

        # Yürüyen botlar (gövdenin altında hareket eder)
        adim = math.sin(self.adim_fazi) * 6 if self.hareket_ediyor else 0
        dik_aci = aci + math.pi / 2
        for taraf, carpan in ((-1, 1), (1, -1)):
            ayak_x = self.x + math.cos(dik_aci) * (8 * taraf) + math.cos(aci) * (adim * carpan)
            ayak_y = self.y + math.sin(dik_aci) * (8 * taraf) + math.sin(aci) * (adim * carpan)
            pygame.draw.circle(yuzey, (18, 22, 30), (int(ayak_x), int(ayak_y)), 5)

        glow_ciz(yuzey, NEON_MAVI, (self.x, self.y), 20, alfa=50)

        # Döndürülmüş asker görseli
        temel_surf = asker_yuzeyi_getir("oyuncu")
        donmus = pygame.transform.rotate(temel_surf, -math.degrees(aci))
        rect = donmus.get_rect(center=(int(self.x), int(self.y)))
        yuzey.blit(donmus, rect)

        # Ateş edildiğinde namlu ucu parlaması (Muzzle Flash)
        if self.namlu_atesi > 0:
            uc_x = self.x + math.cos(aci) * 31
            uc_y = self.y + math.sin(aci) * 31
            pygame.draw.circle(yuzey, NEON_SARI, (int(uc_x), int(uc_y)), 7)
            pygame.draw.circle(yuzey, BEYAZ, (int(uc_x), int(uc_y)), 4)


# --- DÜŞMAN ASKER SINIFI ---
class Dusman:
    def __init__(self, tur, zorluk_carpani=1.0):
        kenar = random.choice(["ust", "alt", "sol", "sag"])
        if kenar == "ust":
            self.x, self.y = random.randint(0, GENISLIK), -35
        elif kenar == "alt":
            self.x, self.y = random.randint(0, GENISLIK), YUKSEKLIK + 35
        elif kenar == "sol":
            self.x, self.y = -35, random.randint(0, YUKSEKLIK)
        else:
            self.x, self.y = GENISLIK + 35, random.randint(0, YUKSEKLIK)

        self.tur = tur
        self.ates_sayaci = 90
        self.bakis_acisi = 0.0
        self.adim_fazi = random.uniform(0, math.pi * 2)

        if tur == "takipci":
            self.yaricap = 17
            self.hiz = random.uniform(2.1, 2.8)
            self.max_can = int(45 * zorluk_carpani)
            self.renk = NEON_PEMBE
            self.skor_degeri = 10
            self.xp_degeri = 20
        elif tur == "hizli":
            self.yaricap = 14
            self.hiz = random.uniform(3.8, 4.5)
            self.max_can = int(25 * zorluk_carpani)
            self.renk = NEON_TURUNCU
            self.skor_degeri = 15
            self.xp_degeri = 25
        elif tur == "tank":
            self.yaricap = 26
            self.hiz = 1.4
            self.max_can = int(140 * zorluk_carpani)
            self.renk = NEON_MOR
            self.skor_degeri = 30
            self.xp_degeri = 50
        elif tur == "boss":
            self.yaricap = 45
            self.hiz = 1.1
            self.max_can = int(650 * zorluk_carpani)
            self.renk = NEON_SARI
            self.skor_degeri = 150
            self.xp_degeri = 150

        self.can = self.max_can

    def guncelle(self, oyuncu):
        dx = oyuncu.x - self.x
        dy = oyuncu.y - self.y
        mesafe = math.hypot(dx, dy)
        if mesafe > 0:
            self.x += (dx / mesafe) * self.hiz
            self.y += (dy / mesafe) * self.hiz
            self.bakis_acisi = math.atan2(dy, dx)
            self.adim_fazi += 0.14 * self.hiz

        yeni_mermiler = []
        if self.tur == "boss":
            self.ates_sayaci -= 1
            if self.ates_sayaci <= 0:
                self.ates_sayaci = 75
                aci = self.bakis_acisi
                namlu_x = self.x + math.cos(aci) * 42
                namlu_y = self.y + math.sin(aci) * 42
                for sapma in (-0.22, 0, 0.22):
                    yeni_mermiler.append(
                        Mermi(namlu_x, namlu_y, aci + sapma, 5.5, 15, NEON_SARI, dusman_mermisi=True)
                    )
        return yeni_mermiler

    def ciz(self, yuzey):
        glow_ciz(yuzey, self.renk, (self.x, self.y), self.yaricap, alfa=35)

        # Yürüme ayak animasyonu
        adim = math.sin(self.adim_fazi) * (7 if self.tur == "boss" else 5)
        dik_aci = self.bakis_acisi + math.pi / 2
        ayak_mesafe = self.yaricap * 0.55
        for taraf, carpan in ((-1, 1), (1, -1)):
            ayak_x = self.x + math.cos(dik_aci) * (ayak_mesafe * taraf) + math.cos(self.bakis_acisi) * (adim * carpan)
            ayak_y = self.y + math.sin(dik_aci) * (ayak_mesafe * taraf) + math.sin(self.bakis_acisi) * (adim * carpan)
            pygame.draw.circle(yuzey, (20, 18, 25), (int(ayak_x), int(ayak_y)), 7 if self.tur == "boss" else 4)

        # Döndürülmüş düşman asker görseli
        temel_surf = asker_yuzeyi_getir(self.tur)
        donmus = pygame.transform.rotate(temel_surf, -math.degrees(self.bakis_acisi))
        rect = donmus.get_rect(center=(int(self.x), int(self.y)))
        yuzey.blit(donmus, rect)

        if self.tur in ("tank", "boss") and self.can < self.max_can:
            bar_gen = self.yaricap * 2
            oran = max(0, self.can / self.max_can)
            pygame.draw.rect(yuzey, (40, 40, 60), (self.x - self.yaricap, self.y - self.yaricap - 14, bar_gen, 5))
            pygame.draw.rect(yuzey, self.renk, (self.x - self.yaricap, self.y - self.yaricap - 14, bar_gen * oran, 5))


# --- ANA OYUN YÖNETİCİSİ ---
class Oyun:
    def __init__(self):
        self.durum = "MENU"
        self.arka_plan = ArkaPlan()
        self.rekorlar = rekorlari_oku()
        self.sifirla()

    def sifirla(self):
        self.oyuncu = Oyuncu()
        self.mermiler = []
        self.dusman_mermileri = []
        self.dusmanlar = []
        self.xp_kristalleri = []
        self.parcaciklar = []
        self.ucusan_yazilar = []

        self.skor = 0
        self.yok_edilen = 0
        self.gecen_kare = 0
        self.dogma_sayaci = 55
        self.boss_sayaci = 0
        self.ekran_sarsintisi = 0
        self.yeni_rekor = False
        self.secenek_kartlari = []

        self.kombo = 0
        self.kombo_sayaci = 0
        self.kombo_max_sure = 150

    def seviye_kartlari_hazirla(self):
        tum_kartlar = [
            {"id": "coklu", "baslik": "ÇOKLU NAMLU", "aciklama": "+1 Ekstra Plazma Mermisi", "renk": NEON_MAVI},
            {"id": "hizli_ates", "baslik": "SERİ TETİK", "aciklama": "Atış hızını %20 artırır", "renk": NEON_SARI},
            {"id": "hasar", "baslik": "AĞIR MÜHİMMAT", "aciklama": "Mermi hasarını +15 artırır", "renk": NEON_PEMBE},
            {"id": "hareket", "baslik": "HAFİF ZIRH", "aciklama": "Koşu hızını %15 artırır", "renk": NEON_TURUNCU},
            {"id": "miknatis", "baslik": "TAKTİK RADAR", "aciklama": "Enerji toplama alanını +45 büyütür", "renk": NEON_YESIL},
            {"id": "tamir", "baslik": "SAĞLIK KİTİ", "aciklama": "+35 Can yeniler & +10 Maks Can", "renk": NEON_MOR},
        ]
        self.secenek_kartlari = random.sample(tum_kartlar, 3)

    def kart_uygula(self, kart_id):
        if kart_id == "coklu":
            self.oyuncu.mermi_sayisi = min(7, self.oyuncu.mermi_sayisi + 1)
        elif kart_id == "hizli_ates":
            self.oyuncu.ates_bekleme = max(4, int(self.oyuncu.ates_bekleme * 0.8))
        elif kart_id == "hasar":
            self.oyuncu.mermi_hasari += 15
        elif kart_id == "hareket":
            self.oyuncu.hiz = min(9.0, self.oyuncu.hiz * 1.15)
        elif kart_id == "miknatis":
            self.oyuncu.cekim_yaricapi += 45
        elif kart_id == "tamir":
            self.oyuncu.max_can += 10
            self.oyuncu.can = min(self.oyuncu.max_can, self.oyuncu.can + 35)

        self.durum = "OYUN"

    def patlama_olustur(self, x, y, renk, adet=16):
        for _ in range(adet):
            self.parcaciklar.append(Parcacik(x, y, renk))

    def dusman_uret(self):
        saniye = self.gecen_kare // FPS
        zorluk = 1.0 + (saniye * 0.015)

        if saniye > 0 and saniye % 45 == 0 and self.boss_sayaci != saniye:
            self.boss_sayaci = saniye
            self.dusmanlar.append(Dusman("boss", zorluk))
            self.ucusan_yazilar.append(UcusanYazi(GENISLIK // 2, 120, "⚠ DÜŞMAN KOMUTANI SAHADA! ⚠", NEON_SARI))
            return

        sans = random.randint(1, 100)
        if saniye > 25 and sans <= 20:
            tur = "tank"
        elif saniye > 10 and sans <= 50:
            tur = "hizli"
        else:
            tur = "takipci"

        self.dusmanlar.append(Dusman(tur, zorluk))

    def guncelle(self):
        self.arka_plan.guncelle()

        if self.durum != "OYUN":
            return

        self.gecen_kare += 1
        saniye = self.gecen_kare // FPS

        if self.ekran_sarsintisi > 0:
            self.ekran_sarsintisi -= 1

        if self.kombo_sayaci > 0:
            self.kombo_sayaci -= 1
            if self.kombo_sayaci == 0:
                self.kombo = 0

        tuslar = pygame.key.get_pressed()
        fare_x, fare_y = pygame.mouse.get_pos()
        fare_basili = pygame.mouse.get_pressed()[0]

        self.oyuncu.guncelle(tuslar, self.parcaciklar)

        if fare_basili:
            yeni_mermiler = self.oyuncu.ates_et(fare_x, fare_y)
            self.mermiler.extend(yeni_mermiler)

        dogma_araligi = max(18, 65 - saniye // 2)
        self.dogma_sayaci += 1
        if self.dogma_sayaci >= dogma_araligi:
            self.dogma_sayaci = 0
            self.dusman_uret()

        for m in self.mermiler[:]:
            m.guncelle()
            if m.ekran_disinda_mi():
                self.mermiler.remove(m)

        for dm in self.dusman_mermileri[:]:
            dm.guncelle()
            if dm.ekran_disinda_mi():
                self.dusman_mermileri.remove(dm)
                continue
            if math.hypot(dm.x - self.oyuncu.x, dm.y - self.oyuncu.y) < dm.yaricap + self.oyuncu.yaricap:
                if self.oyuncu.hasar_koruma == 0:
                    self.oyuncu.can -= dm.hasar
                    self.oyuncu.hasar_koruma = 25
                    self.ekran_sarsintisi = 8
                self.dusman_mermileri.remove(dm)

        for d in self.dusmanlar[:]:
            boss_mermileri = d.guncelle(self.oyuncu)
            self.dusman_mermileri.extend(boss_mermileri)

            for m in self.mermiler[:]:
                if math.hypot(d.x - m.x, d.y - m.y) < d.yaricap + m.yaricap:
                    d.can -= m.hasar
                    self.patlama_olustur(m.x, m.y, m.renk, adet=5)
                    if m in self.mermiler:
                        self.mermiler.remove(m)
                    if d.can <= 0:
                        break

            if d.can <= 0:
                self.kombo += 1
                self.kombo_sayaci = self.kombo_max_sure
                carpan = 1 + (self.kombo // 5)
                kazanilan_skor = d.skor_degeri * carpan

                self.skor += kazanilan_skor
                self.yok_edilen += 1
                self.patlama_olustur(d.x, d.y, d.renk, adet=20)
                self.xp_kristalleri.append(XpKristali(d.x, d.y, d.xp_degeri))
                self.ucusan_yazilar.append(UcusanYazi(d.x, d.y - 10, f"+{kazanilan_skor}", d.renk))

                if d in self.dusmanlar:
                    self.dusmanlar.remove(d)
                continue

            if math.hypot(d.x - self.oyuncu.x, d.y - self.oyuncu.y) < d.yaricap + self.oyuncu.yaricap:
                if self.oyuncu.hasar_koruma == 0:
                    self.oyuncu.can -= 20 if d.tur == "boss" else 12
                    self.oyuncu.hasar_koruma = 30
                    self.ekran_sarsintisi = 10
                    self.patlama_olustur(self.oyuncu.x, self.oyuncu.y, NEON_PEMBE, adet=12)

        for xp in self.xp_kristalleri[:]:
            xp.guncelle(self.oyuncu)
            if math.hypot(xp.x - self.oyuncu.x, xp.y - self.oyuncu.y) < xp.yaricap + self.oyuncu.yaricap:
                self.oyuncu.xp += xp.deger
                self.xp_kristalleri.remove(xp)

                if self.oyuncu.xp >= self.oyuncu.gereken_xp:
                    self.oyuncu.xp -= self.oyuncu.gereken_xp
                    self.oyuncu.seviye += 1
                    self.oyuncu.gereken_xp = int(self.oyuncu.gereken_xp * 1.25)
                    self.seviye_kartlari_hazirla()
                    self.durum = "SEVIYE_ATLA"

        for p in self.parcaciklar[:]:
            p.guncelle()
            if p.omur <= 0:
                self.parcaciklar.remove(p)

        for y in self.ucusan_yazilar[:]:
            y.guncelle()
            if y.omur <= 0:
                self.ucusan_yazilar.remove(y)

        if self.oyuncu.can <= 0:
            self.oyuncu.can = 0
            self.durum = "OYUN_BITTI"
            if self.skor > self.rekorlar["en_yuksek_skor"]:
                self.rekorlar["en_yuksek_skor"] = self.skor
                self.yeni_rekor = True
            if self.oyuncu.seviye > self.rekorlar["en_yuksek_seviye"]:
                self.rekorlar["en_yuksek_seviye"] = self.oyuncu.seviye
            self.rekorlar["toplam_yok_edilen"] += self.yok_edilen
            rekorlari_kaydet(self.rekorlar)

    def hud_ciz(self, yuzey):
        xp_oran = min(1.0, self.oyuncu.xp / self.oyuncu.gereken_xp)
        pygame.draw.rect(yuzey, (25, 30, 48), (0, 0, GENISLIK, 10))
        pygame.draw.rect(yuzey, NEON_YESIL, (0, 0, int(GENISLIK * xp_oran), 10))

        can_oran = max(0, self.oyuncu.can / self.oyuncu.max_can)
        pygame.draw.rect(yuzey, (40, 20, 30), (20, 22, 200, 18), border_radius=4)
        pygame.draw.rect(yuzey, NEON_PEMBE, (20, 22, int(200 * can_oran), 18), border_radius=4)
        can_yazi = font_getir(13, True).render(f"ZIRH / CAN: {self.oyuncu.can}/{self.oyuncu.max_can}", True, BEYAZ)
        yuzey.blit(can_yazi, (28, 22))

        dash_oran = 1.0 - (self.oyuncu.dash_bekleme / self.oyuncu.dash_max_bekleme)
        pygame.draw.rect(yuzey, (20, 35, 50), (20, 46, 140, 10), border_radius=3)
        pygame.draw.rect(yuzey, NEON_MAVI, (20, 46, int(140 * dash_oran), 10), border_radius=3)
        dash_yazi = font_getir(11).render("DEPAR (SPACE)", True, GRI)
        yuzey.blit(dash_yazi, (168, 43))

        saniye = self.gecen_kare // FPS
        dakika, sn = divmod(saniye, 60)
        sure_yazi = font_getir(20, True).render(f"{dakika:02d}:{sn:02d}  |  RÜTBE {self.oyuncu.seviye}", True, BEYAZ)
        yuzey.blit(sure_yazi, (GENISLIK // 2 - sure_yazi.get_width() // 2, 18))

        skor_yazi = font_getir(18, True).render(f"SKOR: {self.skor}", True, NEON_SARI)
        rekor_yazi = font_getir(13).render(f"REKOR: {max(self.skor, self.rekorlar['en_yuksek_skor'])}", True, GRI)
        yuzey.blit(skor_yazi, (GENISLIK - skor_yazi.get_width() - 20, 18))
        yuzey.blit(rekor_yazi, (GENISLIK - rekor_yazi.get_width() - 20, 42))

        if self.kombo >= 2:
            carpan = 1 + (self.kombo // 5)
            kombo_yazi = font_getir(16, True).render(f"SERİ x{carpan} ({self.kombo})", True, NEON_TURUNCU)
            yuzey.blit(kombo_yazi, (GENISLIK - kombo_yazi.get_width() - 20, 64))

    def ciz(self):
        self.arka_plan.ciz(ekran)

        if self.durum == "MENU":
            glow_ciz(ekran, NEON_MAVI, (GENISLIK // 2, 195), 65, alfa=45)
            baslik = font_getir(56, True).render("CYBER ARENA", True, NEON_MAVI)
            alt_baslik = font_getir(18).render("WASD: Hareket  |  Fare: Nişan & Ateş  |  SPACE: Taktik Depar (Dash)", True, BEYAZ)

            # Menüde asker sınıflarını önizleme olarak göster
            onizleme = [
                ("oyuncu", "SEN (Özel Kuvvet)", NEON_MAVI),
                ("takipci", "Piyade", NEON_PEMBE),
                ("hizli", "Komando", NEON_TURUNCU),
                ("tank", "Kalkanlı", NEON_MOR),
            ]
            bas_x = GENISLIK // 2 - 270
            for i, (tur, etiket, renk) in enumerate(onizleme):
                px = bas_x + i * 180
                py = 330
                surf = asker_yuzeyi_getir(tur)
                donmus = pygame.transform.rotate(surf, 90)
                ekran.blit(donmus, donmus.get_rect(center=(px, py)))
                yazi = font_getir(13, True).render(etiket, True, renk)
                ekran.blit(yazi, (px - yazi.get_width() // 2, py + 42))

            nabiz = int(170 + 85 * math.sin(self.arka_plan.zaman * 2.5))
            basla = font_getir(24, True).render("Operasyona başlamak için BOŞLUK (SPACE) tuşuna bas", True, (57, nabiz, 20))

            rekor_bilgi = font_getir(15).render(
                f"En Yüksek Skor: {self.rekorlar['en_yuksek_skor']}   |   "
                f"En Yüksek Rütbe: {self.rekorlar['en_yuksek_seviye']}   |   "
                f"Etkisiz Hale Getirilen: {self.rekorlar['toplam_yok_edilen']}",
                True, NEON_SARI
            )

            ekran.blit(baslik, (GENISLIK // 2 - baslik.get_width() // 2, 160))
            ekran.blit(alt_baslik, (GENISLIK // 2 - alt_baslik.get_width() // 2, 240))
            ekran.blit(basla, (GENISLIK // 2 - basla.get_width() // 2, 435))
            ekran.blit(rekor_bilgi, (GENISLIK // 2 - rekor_bilgi.get_width() // 2, 505))

        else:
            fare_x, fare_y = pygame.mouse.get_pos()

            for xp in self.xp_kristalleri:
                xp.ciz(ekran)
            for p in self.parcaciklar:
                p.ciz(ekran)
            for m in self.mermiler:
                m.ciz(ekran)
            for dm in self.dusman_mermileri:
                dm.ciz(ekran)
            for d in self.dusmanlar:
                d.ciz(ekran)

            self.oyuncu.ciz(ekran, fare_x, fare_y)

            for y in self.ucusan_yazilar:
                y.ciz(ekran)

            self.hud_ciz(ekran)

            if self.durum == "SEVIYE_ATLA":
                karartma = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
                karartma.fill((5, 6, 12, 195))
                ekran.blit(karartma, (0, 0))

                baslik = font_getir(34, True).render(f"RÜTBE {self.oyuncu.seviye}! TEÇHİZAT GELİŞTİRMESİ SEÇ", True, NEON_YESIL)
                ekran.blit(baslik, (GENISLIK // 2 - baslik.get_width() // 2, 140))

                kart_gen, kart_yuk = 250, 260
                bosluk = 40
                baslangic_x = (GENISLIK - (3 * kart_gen + 2 * bosluk)) // 2

                for i, kart in enumerate(self.secenek_kartlari):
                    kx = baslangic_x + i * (kart_gen + bosluk)
                    ky = 230
                    dikdortgen = pygame.Rect(kx, ky, kart_gen, kart_yuk)
                    kart["rect"] = dikdortgen

                    fare_ustunde = dikdortgen.collidepoint(fare_x, fare_y)
                    dolgu = (32, 38, 62) if fare_ustunde else (20, 24, 40)

                    pygame.draw.rect(ekran, dolgu, dikdortgen, border_radius=12)
                    pygame.draw.rect(ekran, kart["renk"], dikdortgen, 3, border_radius=12)

                    tus_no = font_getir(16, True).render(f"[{i + 1}]", True, GRI)
                    k_baslik = font_getir(20, True).render(kart["baslik"], True, kart["renk"])
                    k_aciklama = font_getir(14).render(kart["aciklama"], True, BEYAZ)

                    ekran.blit(tus_no, (kx + kart_gen // 2 - tus_no.get_width() // 2, ky + 25))
                    ekran.blit(k_baslik, (kx + kart_gen // 2 - k_baslik.get_width() // 2, ky + 95))
                    ekran.blit(k_aciklama, (kx + kart_gen // 2 - k_aciklama.get_width() // 2, ky + 150))

            elif self.durum == "OYUN_BITTI":
                karartma = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
                karartma.fill((10, 5, 10, 200))
                ekran.blit(karartma, (0, 0))

                bitti = font_getir(48, True).render("OPERASYON BAŞARISIZ", True, NEON_PEMBE)
                ekran.blit(bitti, (GENISLIK // 2 - bitti.get_width() // 2, 190))

                if self.yeni_rekor:
                    rekor_yazisi = font_getir(24, True).render("★ YENİ REKOR SKOR! ★", True, NEON_SARI)
                    ekran.blit(rekor_yazisi, (GENISLIK // 2 - rekor_yazisi.get_width() // 2, 255))

                ozet = font_getir(22).render(
                    f"Skor: {self.skor}   |   Rütbe: {self.oyuncu.seviye}   |   Etkisiz Hale Getirilen: {self.yok_edilen}",
                    True, BEYAZ
                )
                tekrar = font_getir(20, True).render("Yeni operasyon için R tuşuna bas", True, NEON_MAVI)

                ekran.blit(ozet, (GENISLIK // 2 - ozet.get_width() // 2, 315))
                ekran.blit(tekrar, (GENISLIK // 2 - tekrar.get_width() // 2, 390))

        if self.ekran_sarsintisi > 0:
            ofset_x = random.randint(-self.ekran_sarsintisi, self.ekran_sarsintisi)
            ofset_y = random.randint(-self.ekran_sarsintisi, self.ekran_sarsintisi)
            kopya = ekran.copy()
            ekran.fill(ARKA_PLAN)
            ekran.blit(kopya, (ofset_x, ofset_y))

        pygame.display.flip()


def ana_dongu():
    oyun = Oyun()
    calisiyor = True

    while calisiyor:
        saat.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                calisiyor = False

            elif event.type == pygame.KEYDOWN:
                if oyun.durum == "MENU" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    oyun.durum = "OYUN"

                elif oyun.durum == "OYUN" and event.key == pygame.K_SPACE:
                    if oyun.oyuncu.dash_yap():
                        oyun.patlama_olustur(oyun.oyuncu.x, oyun.oyuncu.y, NEON_MAVI, adet=12)

                elif oyun.durum == "SEVIYE_ATLA":
                    if event.key == pygame.K_1 and len(oyun.secenek_kartlari) >= 1:
                        oyun.kart_uygula(oyun.secenek_kartlari[0]["id"])
                    elif event.key == pygame.K_2 and len(oyun.secenek_kartlari) >= 2:
                        oyun.kart_uygula(oyun.secenek_kartlari[1]["id"])
                    elif event.key == pygame.K_3 and len(oyun.secenek_kartlari) >= 3:
                        oyun.kart_uygula(oyun.secenek_kartlari[2]["id"])

                elif oyun.durum == "OYUN_BITTI" and event.key == pygame.K_r:
                    oyun.sifirla()
                    oyun.durum = "OYUN"

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if oyun.durum == "MENU":
                    oyun.durum = "OYUN"
                elif oyun.durum == "SEVIYE_ATLA":
                    fare_pos = pygame.mouse.get_pos()
                    for kart in oyun.secenek_kartlari:
                        if "rect" in kart and kart["rect"].collidepoint(fare_pos):
                            oyun.kart_uygula(kart["id"])
                            break

        oyun.guncelle()
        oyun.ciz()

    pygame.quit()


if __name__ == "__main__":
    ana_dongu()