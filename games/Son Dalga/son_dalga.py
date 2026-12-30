 # -*- coding: utf-8 -*-
"""
Son Dalga - Tepeden Görünümlü (Top-Down) Uzay Hayatta Kalma Oyunu
Tek dosya, ekstra resim veya ses dosyası gerektirmez.
Python 3.9.6 ve üzeri sürümlerle uyumludur.
"""

import array
import json
import math
import os
import random
import sys
from typing import Dict, List, Optional, Tuple
import pygame

# ==============================================================================
# OYUN AYARLARI
# Bu sabit değişkenleri değiştirerek oyunu kolaylaştırabilir veya zorlaştırabilirsin.
# ==============================================================================

# Pencere ve FPS ayarları
EKRAN_GENISLIGI = 960
EKRAN_YUKSEKLIGI = 640
FPS = 60
OYUN_BASLIGI = "Son Dalga"

# Neon uzay renk paleti (R, G, B)
UZAY_SIYAHI = (8, 10, 22)
PANEL_ARKA_PLAN = (12, 16, 34)
NEON_CAMGOBEGI = (0, 235, 255)
NEON_MAVI = (60, 150, 255)
NEON_SARI = (255, 230, 70)
NEON_TURUNCU = (255, 140, 40)
NEON_PEMBE = (255, 55, 145)
NEON_KIRMIZI = (255, 65, 85)
NEON_MOR = (185, 80, 255)
NEON_YESIL = (65, 245, 145)
BEYAZ = (240, 245, 255)
ACIK_GRI = (175, 185, 210)
KOYU_GRI = (55, 65, 95)

# Oyuncu ayarları
OYUNCU_YARICAP = 20
OYUNCU_BOYUT = (56, 42)         # Oyuncu uzay gemisi görsel boyutu (~56 piksel)
OYUNCU_HIZI = 260               # Saniyedeki piksel hızı
OYUNCU_BASLANGIC_CAN = 5        # Başlangıç ve maksimum can (kalp sayısı)
DOKUNULMAZLIK_SURESI = 1.5      # Hasar sonrası dokunulmazlık (saniye)

# Mermi ve silah ayarları
MERMI_YARICAP = 5
MERMI_HIZI = 620                # Saniyedeki piksel hızı
ATES_BEKLEME_SURESI = 0.20      # İki atış arasındaki süre (saniye)
CIFT_ATIS_PUAN = 100            # 2. seviye silah (çift atış) için gereken puan
UCLU_ATIS_PUAN = 300            # 3. seviye silah (üçlü yelpaze) için gereken puan
YELPAZE_ACISI_DERECE = 12       # Üçlü atışta yan mermilerin açısı (derece)

# Düşman ve dalga ayarları
DUSMAN_BOYUT = 28
DUSMAN_BASLANGIC_HIZI = 118
DUSMAN_HIZ_DALGA_ARTISI = 22
DUSMAN_PUAN = 10
ZIRHLI_DUSMAN_CAN = 3           # Yavaş ama 3 vuruşta ölen düşmanın canı
ZIRHLI_DUSMAN_PUAN = 30
BOSS_DALGA_ARALIGI = 5          # Kaç dalgada bir boss geleceği
BOSS_BASLANGIC_CAN = 34         # 5. dalgadaki boss canı
BOSS_DALGA_CAN_ARTISI = 20      # Sonraki bossların ek canı
BOSS_PUAN = 100
BOSS_FAN_ARALIGI = 1.55         # Yelpaze saldırıları arasındaki süre
BOSS_CAGIRMA_ARALIGI = 3.0      # Takviye çağırma süresi
BOSS_HUCUM_ARALIGI = 2.8        # Dalma saldırıları arasındaki süre
BOSS_HUCUM_UYARI = 0.75         # Dalma öncesi uyarı süresi
BOSS_HUCUM_SURESI = 0.55        # Boss'un ileri atıldığı süre
BOSS_ENRAGE_CARPANI = 1.45      # Yarı can altında boss hızı
BOSS_MERMI_HIZI = 275.0
BOSS_MERMI_YARICAP = 7.0
KALKANLI_DUSMAN_ILK_DALGA = 6
KAMIKAZE_DUSMAN_ILK_DALGA = 8
IYILESTIRICI_DUSMAN_ILK_DALGA = 10
KAMIKAZE_UYARI_MESAFE = 125.0
KAMIKAZE_PATLAMA_MESAFE = 62.0
KAMIKAZE_FITIL_SURESI = 0.85
IYILESTIRICI_ARALIGI = 2.8
IYILESTIRICI_MESAFE = 145.0
DALGA_BASLANGIC_DUSMAN = 7
DALGA_DUSMAN_ARTIS = 4
DALGA_HIZ_ARTISI = 20
DUSMAN_HIZ_ARTISI_SONRAKI_DALGALAR = 0.04
DOGMA_ARALIGI_BASLANGIC = 0.78
DOGMA_ARALIGI_MIN = 0.18
DOGMA_ARALIGI_DALGA_AZALMA = 0.055
DALGA_YAZI_SURESI = 2.0

# Güçlendirme ayarları
GUC_YARICAP = 13
GUC_OMUR = 10.0                 # Alınmayan güçlendirmelerin kaybolma süresi (saniye)
GUC_DUSME_OLASILIGI = 0.10      # Normal düşmanlardan güçlendirme düşme ihtimali
ZORLUK_CARPANLARI = {
    "Kolay": (0.82, 0.88, 1.20),
    "Normal": (1.0, 1.0, 1.0),
    "Zor": (1.18, 1.18, 0.78),
}
OZEL_SALDIRI_DOLDURMA = 100
OZEL_SALDIRI_NORMAL_PUAN = 12
OZEL_SALDIRI_BOSS_PUAN = 40
OZEL_SALDIRI_HASAR = 3
OZEL_SALDIRI_BOSS_HASAR = 3
KART_LAZER_HASARI = 1
KART_ZINCIR_HEDEF = 1
KART_DRONE_ATIS_ARALIGI = 0.85
KART_YAVASLAT_CARPANI = 0.08
KART_KRITIK_IHTIMAL = 0.15
DALGA_OLAY_IHTIMALI = 0.32
DALGA_OLAY_SURESI = 9.0
SON_DALGA = 20
KALKAN_SURESI = 6.0             # Kalkan güçlendirmesi süresi (saniye)
HIZLI_ATES_SURESI = 8.0         # Hızlı ateş güçlendirmesi süresi (saniye)

# Görsel efekt ayarları
YILDIZ_SAYISI = 85
SARSINTI_SURESI = 0.25
SARSINTI_SIDDETI = 8
HASAR_KIZARIKLIK_SURESI = 0.35

# Yüksek skor ve assets klasörü yolları (son_dalga.py ile aynı klasöre göre)
KLASOR_YOLU = os.path.dirname(os.path.abspath(__file__))
ASSETS_YOLU = os.path.join(KLASOR_YOLU, "assets")
YUKSEK_SKOR_DOSYASI = os.path.join(KLASOR_YOLU, "yuksek_skor.txt")
SKOR_TABLOSU_DOSYASI = os.path.join(KLASOR_YOLU, "pilot_kayit.json")

# Atılma (Dash), Kombo ve Yükseltme Kartı ayarları
ATILMA_SURESI = 0.18            # Shift ile atılma süresi (saniye)
ATILMA_HIZI = 780               # Atılma sırasındaki piksel/saniye hızı
ATILMA_BEKLEME = 3.0            # İki atılma arasındaki bekleme süresi (saniye)

KOMBO_SURESI = 3.0              # Vuruş yapılmazsa kombonun sıfırlanma süresi (saniye)
KOMBO_MAKS_CARPAN = 4           # En yüksek kombo puan çarpanı

KART_HIZLI_ATES_CARPANI = 0.85  # Her seviyede ateş bekleme süresini %15 azaltır
KART_PATLAMA_YARICAP = 72.0     # Patlayan mermi temel alan hasarı yarıçapı
KART_MIKNATIS_MESAFE = 180.0    # Mıknatıs kartının temel çekim mesafesi
KART_GUDUMLU_DONUS = 4.2        # Güdümlü merminin saniyedeki dönüş hızı (radyan)
KALKAN_TOPU_MESAFE = 46.0       # Kalkan toplarının gemiden uzaklığı
KALKAN_TOPU_HIZ = 3.2           # Kalkan toplarının dönme hızı (radyan/saniye)
KALKAN_TOPU_YARICAP = 9.0       # Kalkan topunun çarpışma yarıçapı

# Yükseltme kartları kataloğu: (kimlik, başlık, açıklama, renk)
YUKSELTME_KARTLARI: List[Tuple[str, str, str, Tuple[int, int, int]]] = [
    ("hizli_ates", "Seri Atış", "Atış hızını +%15 artırır", NEON_SARI),
    ("delici", "Delici Mermi", "Mermiler +1 düşmanı delip geçer", NEON_CAMGOBEGI),
    ("seken", "Seken Mermi", "Mermiler ekran kenarından +1 kez seker", NEON_MAVI),
    ("gudumlu", "Güdümlü Füze", "Mermiler en yakın düşmana yönelir", NEON_TURUNCU),
    ("kalkan_toplari", "Kalkan Topları", "Geminin etrafında dönen koruyucu top", NEON_MOR),
    ("patlayan", "Patlayan Mermi", "İsabet anında alan hasarı patlaması", NEON_KIRMIZI),
    ("can_yenile", "Can Yenileme", "+1 Can (tamsa +1 Maks Can) verir", NEON_YESIL),
    ("miknatis", "Mıknatıs", "Güçlendirmeleri uzaktan çeker", NEON_PEMBE),
    ("lazer", "Güçlü Lazer", "Her atış +1 hasar verir", NEON_CAMGOBEGI),
    ("zincir_yildirim", "Zincir Yıldırım", "Vuruş yakındaki hedefe sıçrar", NEON_MOR),
    ("drone", "Yardımcı Drone", "Düzenli aralıkla ek mermi atar", NEON_YESIL),
    ("yavaslat", "Zaman Bozucu", "Düşmanları yavaşlatır", NEON_MAVI),
    ("kritik", "Kritik Vuruş", "Vuruşların kritik olma şansı artar", NEON_SARI),
]
NADIR_KARTLAR = {"zincir_yildirim", "drone", "kritik"}

# Dekoratif meteor ayarları
DEKORATIF_METEOR_SAYISI = 6


# ==============================================================================
# YARDIMCI FONKSİYONLAR
# ==============================================================================

def yuksek_skor_oku() -> int:
    """yuksek_skor.txt dosyasından kaydedilmiş en yüksek skoru okur."""
    if not os.path.exists(YUKSEK_SKOR_DOSYASI):
        return 0
    try:
        with open(YUKSEK_SKOR_DOSYASI, "r", encoding="utf-8") as dosya:
            icerik = dosya.read().strip()
            return max(0, int(icerik))
    except (OSError, ValueError):
        return 0


def yuksek_skor_kaydet(skor: int) -> None:
    """Yeni yüksek skoru yuksek_skor.txt dosyasına yazar."""
    try:
        with open(YUKSEK_SKOR_DOSYASI, "w", encoding="utf-8") as dosya:
            dosya.write(str(skor))
    except OSError:
        pass


def kayitlari_oku() -> Dict:
    """Başarımları ve ilk beş skoru bozuk/eksik dosyaya dayanıklı biçimde okur."""
    try:
        with open(SKOR_TABLOSU_DOSYASI, "r", encoding="utf-8") as dosya:
            veri = json.load(dosya)
        if not isinstance(veri, dict):
            return {"skorlar": [], "basarimlar": []}
        skorlar = veri.get("skorlar", [])
        basarimlar = veri.get("basarimlar", [])
        return {
            "skorlar": skorlar if isinstance(skorlar, list) else [],
            "basarimlar": basarimlar if isinstance(basarimlar, list) else [],
        }
    except (OSError, ValueError, TypeError, UnicodeError):
        return {"skorlar": [], "basarimlar": []}


def kayitlari_guncelle(oyun: Dict) -> Dict:
    """Skoru ilk beşe ekler ve koşuda kazanılan başarımları kalıcı dosyaya yazar."""
    veri = kayitlari_oku()
    basarimlar = set(str(x) for x in veri["basarimlar"])
    if oyun.get("dalga", 1) >= 5:
        basarimlar.add("Beşinci Dalga")
    if oyun.get("en_yuksek_kombo", 0) >= 10:
        basarimlar.add("Kombo Ustası")
    if oyun.get("kazandi"):
        basarimlar.add("Son Dalga")
    yeni_kayit = {
        "isim": "Pilot", "puan": int(oyun.get("puan", 0)),
        "dalga": int(oyun.get("dalga", 1)),
        "gemi": str(oyun.get("gemi_turu", "dengeli")),
        "zorluk": str(oyun.get("zorluk", "Normal")),
    }
    skorlar = []
    for kayit in veri["skorlar"]:
        if not isinstance(kayit, dict):
            continue
        try:
            kayit["puan"] = int(kayit.get("puan", 0))
        except (TypeError, ValueError):
            kayit["puan"] = 0
        skorlar.append(kayit)
    skorlar.append(yeni_kayit)
    skorlar.sort(key=lambda x: int(x.get("puan", 0)), reverse=True)
    sonuc = {"skorlar": skorlar[:5], "basarimlar": sorted(basarimlar)}
    oyun["basarimlar"] = sonuc["basarimlar"]
    try:
        gecici_yol = SKOR_TABLOSU_DOSYASI + ".tmp"
        with open(gecici_yol, "w", encoding="utf-8") as dosya:
            json.dump(sonuc, dosya, ensure_ascii=False, indent=2)
        os.replace(gecici_yol, SKOR_TABLOSU_DOSYASI)
    except (OSError, TypeError, ValueError):
        pass
    return sonuc


def daireler_carpisiyor_mu(x1: float, y1: float, r1: float,
                           x2: float, y2: float, r2: float) -> bool:
    """İki nesne arasındaki mesafeye bakarak çarpışma kontrolü yapar."""
    fark_x = x1 - x2
    fark_y = y1 - y2
    mesafe_kare = fark_x * fark_x + fark_y * fark_y
    yaricap_toplam = r1 + r2
    return mesafe_kare <= yaricap_toplam * yaricap_toplam


def noktayi_dondur(x: float, y: float, aci: float,
                   merkez_x: float, merkez_y: float) -> Tuple[int, int]:
    """Yerel bir (x, y) noktasını verilen açı kadar döndürüp ekran konumuna çevirir."""
    cos_a = math.cos(aci)
    sin_a = math.sin(aci)
    yeni_x = merkez_x + (x * cos_a - y * sin_a)
    yeni_y = merkez_y + (x * sin_a + y * cos_a)
    return (int(yeni_x), int(yeni_y))


def silah_seviyesi_hesapla(puan: int) -> int:
    """Mevcut puana göre silah seviyesini (1, 2 veya 3) döndürür."""
    if puan >= UCLU_ATIS_PUAN:
        return 3
    if puan >= CIFT_ATIS_PUAN:
        return 2
    return 1


def silah_ilerleme_orani(puan: int) -> float:
    """Bir sonraki silah seviyesine doğru ilerleme oranını (0.0 - 1.0) döndürür."""
    if puan >= UCLU_ATIS_PUAN:
        return 1.0
    if puan >= CIFT_ATIS_PUAN:
        return (puan - CIFT_ATIS_PUAN) / float(UCLU_ATIS_PUAN - CIFT_ATIS_PUAN)
    return puan / float(CIFT_ATIS_PUAN)


def ortali_yazi_ciz(ekran: pygame.Surface, font: pygame.font.Font,
                    metin: str, renk: Tuple[int, int, int], y: int,
                    paket_font_aktif: bool = False) -> None:
    """Verilen metni yatayda ekranın tam ortasına hizalayarak çizer."""
    temiz_metin = yazi_uyumla(metin, paket_font_aktif)
    yuzey = font.render(temiz_metin, True, renk)
    konum = yuzey.get_rect(center=(EKRAN_GENISLIGI // 2, y))
    ekran.blit(yuzey, konum)


def yazi_uyumla(metin: str, paket_font_aktif: bool) -> str:
    """kenvector_future yazı tipinde bulunmayan ğ, ı, ş harflerini güvenli karşılığına çevirir."""
    if not paket_font_aktif:
        return metin
    donusum = str.maketrans("ğışĞIŞ", "gisGIS")
    return metin.translate(donusum)


def font_yukle(boyut: int) -> Tuple[pygame.font.Font, bool]:
    """Türkçe karakterleri ve K/V harflerini düzgün gösteren sistem yazı tipini yükler."""
    return (pygame.font.SysFont("segoeui,arial,tahoma,dejavusans,sans", boyut, bold=True), False)


def gorsel_yukle(goreceli_yol: Tuple[str, ...],
                 hedef_boyut: Optional[Tuple[int, int]] = None,
                 saydam: bool = True) -> Optional[pygame.Surface]:
    """assets klasöründen görseli güvenli biçimde yükler ve gerekirse boyutlandırır."""
    tam_yol = os.path.join(ASSETS_YOLU, *goreceli_yol)
    if not os.path.exists(tam_yol):
        return None
    try:
        yuzey = pygame.image.load(tam_yol)
        yuzey = yuzey.convert_alpha() if saydam else yuzey.convert()
        if hedef_boyut is not None:
            yuzey = pygame.transform.smoothscale(yuzey, hedef_boyut)
        return yuzey
    except (pygame.error, OSError):
        return None


def arkaplan_dose_olustur(doku: Optional[pygame.Surface]) -> pygame.Surface:
    """Uzay dokusunu ekran boyutuna bir kere döşeyerek sabit arka plan üretir."""
    yuzey = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI))
    if doku is None:
        yuzey.fill(UZAY_SIYAHI)
        return yuzey

    dw, dh = doku.get_size()
    for x in range(0, EKRAN_GENISLIGI, dw):
        for y in range(0, EKRAN_YUKSEKLIGI, dh):
            yuzey.blit(doku, (x, y))
    # Yıldız ve gemilerin öne çıkması için hafif koyulaştırma katmanı
    karartma = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.SRCALPHA)
    karartma.fill((6, 8, 20, 75))
    yuzey.blit(karartma, (0, 0))
    return yuzey


# ==============================================================================
# ÖNCEDEN HAZIRLANAN GÖRSEL YÜZEYLER (60 FPS PERFORMANS İÇİN)
# Yüzeyler oyun açılışında bir kere üretilir, her karede tekrar oluşturulmaz.
# ==============================================================================

def parlama_yuzeyi_olustur(yaricap: int, renk: Tuple[int, int, int],
                           maks_alpha: int = 110) -> pygame.Surface:
    """Yumuşak neon parlama halkası içeren şeffaf bir yüzey hazırlar."""
    boyut = yaricap * 2
    yuzey = pygame.Surface((boyut, boyut), pygame.SRCALPHA)
    adim = 6
    for i in range(adim, 0, -1):
        oran = i / float(adim)
        r = max(1, int(yaricap * oran))
        alpha = int(maks_alpha * (1.0 - oran * 0.75) / adim * 2.2)
        alpha = max(8, min(255, alpha))
        pygame.draw.circle(yuzey, (renk[0], renk[1], renk[2], alpha), (yaricap, yaricap), r)
    return yuzey


def kalp_yuzeyi_olustur(dolu: bool) -> pygame.Surface:
    """Üst panelde gösterilecek 22x20 piksel kalp simgesi oluşturur."""
    yuzey = pygame.Surface((22, 20), pygame.SRCALPHA)
    renk = NEON_PEMBE if dolu else (75, 45, 70)
    kenar = BEYAZ if dolu else (115, 75, 105)

    # İki daire ve alt üçgen ile temiz bir kalp şekli
    if dolu:
        pygame.draw.circle(yuzey, renk, (6, 6), 5)
        pygame.draw.circle(yuzey, renk, (15, 6), 5)
        pygame.draw.polygon(yuzey, renk, [(1, 8), (20, 8), (10, 19)])
        # Küçük parlama noktası
        pygame.draw.circle(yuzey, BEYAZ, (5, 5), 1)
    else:
        pygame.draw.circle(yuzey, kenar, (6, 6), 5, 1)
        pygame.draw.circle(yuzey, kenar, (15, 6), 5, 1)
        pygame.draw.polygon(yuzey, kenar, [(2, 8), (19, 8), (10, 18)], 1)
    return yuzey


def hasar_cercevesi_olustur() -> pygame.Surface:
    """Hasar alındığında ekran kenarlarını kızartan çerçeve yüzeyi oluşturur."""
    yuzey = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.SRCALPHA)
    kalinlik = 36
    for i in range(kalinlik):
        alpha = int(165 * (1.0 - i / float(kalinlik)))
        renk = (255, 30, 55, alpha)
        dikdortgen = pygame.Rect(i, i, EKRAN_GENISLIGI - i * 2, EKRAN_YUKSEKLIGI - i * 2)
        pygame.draw.rect(yuzey, renk, dikdortgen, 1)
    return yuzey


def beyaz_siluet_olustur(kaynak: Optional[pygame.Surface]) -> Optional[pygame.Surface]:
    """Vurulma parlaması için görselin beyaz siluetini bir kere oluşturur."""
    if kaynak is None:
        return None
    maske = pygame.mask.from_surface(kaynak)
    return maske.to_surface(setcolor=(255, 255, 255, 190), unsetcolor=(0, 0, 0, 0))


class GorselHaznesi:
    """Tüm tekrar kullanılan yüzeyleri tek yerde tutan önbellek sınıfı."""

    def __init__(self) -> None:
        # Ekran sarsıntısı uygulamak için sahnenin çizildiği sabit yüzey
        self.sahne = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI))

        # Uzay dokusunu bir kere yükleyip 960x640 arka plana döşe
        uzay_doku = gorsel_yukle(("Backgrounds", "darkPurple.png"), saydam=False)
        self.arka_plan = arkaplan_dose_olustur(uzay_doku)

        # Arka plan süsü olarak süzülen meteor görselleri
        self.meteor_gorselleri: List[pygame.Surface] = []
        meteor_adaylari = [
            (("PNG", "Meteors", "meteorBrown_big1.png"), (52, 44)),
            (("PNG", "Meteors", "meteorBrown_med1.png"), (32, 32)),
            (("PNG", "Meteors", "meteorBrown_small1.png"), (22, 22)),
            (("PNG", "Meteors", "meteorGrey_big1.png"), (50, 42)),
            (("PNG", "Meteors", "meteorGrey_med1.png"), (30, 30)),
            (("PNG", "Meteors", "meteorGrey_small1.png"), (20, 20)),
        ]
        for yol, boyut in meteor_adaylari:
            yuklenen = gorsel_yukle(yol, boyut)
            if yuklenen is not None:
                # Arka plan süsü olduğu için hafif saydamlaştır
                yuklenen.set_alpha(155)
                self.meteor_gorselleri.append(yuklenen)

        # Üst panel şeridi ve menü/duraklatma koyu perdesi
        self.ust_serit = pygame.Surface((EKRAN_GENISLIGI, 46), pygame.SRCALPHA)
        self.ust_serit.fill((10, 14, 30, 205))
        pygame.draw.line(self.ust_serit, NEON_CAMGOBEGI, (0, 45), (EKRAN_GENISLIGI, 45), 1)

        self.koyu_perde = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.SRCALPHA)
        self.koyu_perde.fill((6, 8, 18, 185))
        self.karanlik_perde = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.SRCALPHA)
        self.karanlik_perde.fill((0, 0, 8, 150))

        # Hasar çerçevesi (alpha değeri sonradan ayarlanır)
        self.hasar_cerceve = hasar_cercevesi_olustur()

        # Parlama efekt yüzeyleri
        self.oyuncu_parlama = parlama_yuzeyi_olustur(34, NEON_CAMGOBEGI, 95)
        self.mermi_parlama = parlama_yuzeyi_olustur(13, NEON_SARI, 130)
        self.namlu_parlama = parlama_yuzeyi_olustur(18, NEON_CAMGOBEGI, 170)
        self.dusman_parlama_normal = parlama_yuzeyi_olustur(26, NEON_KIRMIZI, 95)
        self.dusman_parlama_hizli = parlama_yuzeyi_olustur(20, NEON_PEMBE, 95)
        self.dusman_parlama_zirhli = parlama_yuzeyi_olustur(34, NEON_MOR, 100)
        self.dusman_parlama_boss = parlama_yuzeyi_olustur(66, NEON_TURUNCU, 120)
        self.guc_parlama_can = parlama_yuzeyi_olustur(22, NEON_YESIL, 115)
        self.guc_parlama_kalkan = parlama_yuzeyi_olustur(22, NEON_CAMGOBEGI, 115)
        self.guc_parlama_hizli_ates = parlama_yuzeyi_olustur(22, NEON_SARI, 115)

        # Üst panel can ikonları (paketten mini gemi ikonu, yoksa kalp simgesi)
        can_ikonu = gorsel_yukle(("PNG", "UI", "playerLife1_blue.png"), (24, 19))
        if can_ikonu is not None:
            self.kalp_dolu = can_ikonu
            soluk_ikon = can_ikonu.copy()
            soluk_ikon.set_alpha(55)
            self.kalp_bos = soluk_ikon
        else:
            self.kalp_dolu = kalp_yuzeyi_olustur(True)
            self.kalp_bos = kalp_yuzeyi_olustur(False)

        # Paket gemi, mermi, kalkan ve efekt görselleri (bulunamazsa None döner)
        self.oyuncu_gemisi = gorsel_yukle(("PNG", "playerShip1_blue.png"), OYUNCU_BOYUT)
        self.oyuncu_gemileri: Dict[str, Optional[pygame.Surface]] = {
            "dengeli": self.oyuncu_gemisi,
            "hizli": gorsel_yukle(("PNG", "playerShip2_green.png"), OYUNCU_BOYUT),
            "guclu": gorsel_yukle(("PNG", "playerShip1_red.png"), OYUNCU_BOYUT),
        }
        self.kalkan_efekti = gorsel_yukle(("PNG", "Effects", "shield3.png"), (76, 72))
        self.mermi_gorseli = gorsel_yukle(("PNG", "Lasers", "laserBlue01.png"), (9, 32))
        self.namlu_yildiz = gorsel_yukle(("PNG", "Effects", "star2.png"), (22, 22))
        self.patlama_yildiz = gorsel_yukle(("PNG", "Effects", "star1.png"), (24, 24))

        # Her düşman türü için ayrı kırmızı tonlu paket görseli (Boss en az 160 px)
        self.dusman_gorselleri: Dict[str, Optional[pygame.Surface]] = {
            "normal": gorsel_yukle(("PNG", "Enemies", "enemyRed1.png"), (48, 44)),
            "hizli": gorsel_yukle(("PNG", "Enemies", "enemyRed4.png"), (36, 37)),
            "zirhli": gorsel_yukle(("PNG", "Enemies", "enemyRed3.png"), (64, 52)),
            "kalkanli": gorsel_yukle(("PNG", "Enemies", "enemyBlue3.png"), (58, 48)),
            "kamikaze": gorsel_yukle(("PNG", "Enemies", "enemyRed5.png"), (42, 42)),
            "iyilestirici": gorsel_yukle(("PNG", "Enemies", "enemyGreen2.png"), (48, 44)),
            "boss": gorsel_yukle(("PNG", "ufoRed.png"), (168, 168)),
        }
        self.dusman_vurus_gorselleri: Dict[str, Optional[pygame.Surface]] = {
            tur: beyaz_siluet_olustur(gorsel)
            for tur, gorsel in self.dusman_gorselleri.items()
        }

        # Güçlendirme görselleri
        self.guc_gorselleri: Dict[str, Optional[pygame.Surface]] = {
            "can": gorsel_yukle(("PNG", "Power-ups", "powerupGreen_star.png"), (32, 32)),
            "kalkan": gorsel_yukle(("PNG", "Power-ups", "powerupBlue_shield.png"), (32, 32)),
            "hizli_ates": gorsel_yukle(("PNG", "Power-ups", "powerupYellow_bolt.png"), (32, 32)),
        }


# ==============================================================================
# KODLA ÜRETİLEN SES EFEKTLERİ YÖNETİCİSİ
# Harici ses dosyası gerektirmez; ses aygıtı yoksa oyun sessiz çalışır.
# ==============================================================================

class SesYoneticisi:
    """Paketteki .ogg seslerini yükler; bulunamazsa kodla üretir, aygıt yoksa sessiz çalışır."""

    def __init__(self) -> None:
        self.ses_acik = True
        self.ses_mevcut = False
        self.sesler: Dict[str, pygame.mixer.Sound] = {}

        ayar = pygame.mixer.get_init()
        if ayar is None:
            return

        ornek_hizi = ayar[0]
        kanallar = ayar[2]

        paket_sesleri = {
            "ates": ("sfx_laser1.ogg", 0.22),
            "vurus": ("sfx_laser2.ogg", 0.18),
            "patlama": ("sfx_zap.ogg", 0.30),
            "hasar": ("sfx_lose.ogg", 0.35),
            "guc": ("sfx_shieldUp.ogg", 0.35),
            "dalga": ("sfx_twoTone.ogg", 0.32),
        }

        try:
            for ad, (dosya_adi, seviye) in paket_sesleri.items():
                ses = self._paket_sesi_yukle(dosya_adi, seviye)
                if ses is None:
                    ses = self._yedek_ses_uret(ad, ornek_hizi, kanallar)
                self.sesler[ad] = ses
            self.ses_mevcut = True
        except pygame.error:
            self.sesler = {}
            self.ses_mevcut = False

    def _paket_sesi_yukle(self, dosya_adi: str,
                          ses_seviyesi: float) -> Optional[pygame.mixer.Sound]:
        """assets/Bonus klasöründen .ogg ses dosyasını yükler."""
        tam_yol = os.path.join(ASSETS_YOLU, "Bonus", dosya_adi)
        if not os.path.exists(tam_yol):
            return None
        try:
            ses = pygame.mixer.Sound(tam_yol)
            ses.set_volume(ses_seviyesi)
            return ses
        except (pygame.error, OSError):
            return None

    def _yedek_ses_uret(self, ad: str, ornek_hizi: int,
                        kanallar: int) -> pygame.mixer.Sound:
        """Paket sesi yoksa kodla kısa bir yedek ses üretir."""
        if ad == "ates":
            return self._frekans_kaymali_ses(ornek_hizi, kanallar, 780.0, 260.0, 0.06, 0.18)
        if ad == "vurus":
            return self._frekans_kaymali_ses(ornek_hizi, kanallar, 340.0, 190.0, 0.05, 0.18)
        if ad == "patlama":
            return self._patlama_sesi(ornek_hizi, kanallar, 0.16, 0.24)
        if ad == "hasar":
            return self._frekans_kaymali_ses(
                ornek_hizi, kanallar, 190.0, 85.0, 0.22, 0.28, kare_dalga=True
            )
        if ad == "guc":
            return self._nota_dizisi_ses(ornek_hizi, kanallar, [520.0, 780.0, 1040.0], 0.055, 0.22)
        return self._nota_dizisi_ses(ornek_hizi, kanallar, [440.0, 554.0, 659.0], 0.075, 0.22)

    def _tamponu_ses_yap(self, ornekler: List[int], kanallar: int,
                         ses_seviyesi: float) -> pygame.mixer.Sound:
        """Örnek listesini pygame.mixer.Sound nesnesine dönüştürür."""
        tampon = array.array("h")
        if kanallar >= 2:
            for deger in ornekler:
                for _ in range(kanallar):
                    tampon.append(deger)
        else:
            tampon.extend(ornekler)
        ses = pygame.mixer.Sound(buffer=tampon)
        ses.set_volume(ses_seviyesi)
        return ses

    def _frekans_kaymali_ses(self, ornek_hizi: int, kanallar: int,
                             bas_frekans: float, bit_frekans: float,
                             sure: float, ses_seviyesi: float,
                             kare_dalga: bool = False) -> pygame.mixer.Sound:
        """Başlangıçtan bitiş frekansına kayan kısa bir efekt üretir."""
        toplam = max(1, int(ornek_hizi * sure))
        ornekler: List[int] = []
        faz = 0.0
        for i in range(toplam):
            t = i / float(toplam)
            frekans = bas_frekans + (bit_frekans - bas_frekans) * t
            faz += math.tau * frekans / ornek_hizi
            zarf = 1.0 - t
            dalga = math.sin(faz)
            if kare_dalga:
                dalga = 1.0 if dalga >= 0.0 else -1.0
            ornekler.append(int(26000 * zarf * dalga))
        return self._tamponu_ses_yap(ornekler, kanallar, ses_seviyesi)

    def _patlama_sesi(self, ornek_hizi: int, kanallar: int,
                      sure: float, ses_seviyesi: float) -> pygame.mixer.Sound:
        """Alçak bas ve hafif gürültü karışımı kısa patlama sesi üretir."""
        toplam = max(1, int(ornek_hizi * sure))
        ornekler: List[int] = []
        faz = 0.0
        for i in range(toplam):
            t = i / float(toplam)
            frekans = 150.0 * (1.0 - t * 0.7)
            faz += math.tau * frekans / ornek_hizi
            zarf = (1.0 - t) * (1.0 - t)
            gurultu = random.uniform(-1.0, 1.0)
            deger = 0.55 * math.sin(faz) + 0.45 * gurultu
            ornekler.append(int(26000 * zarf * deger))
        return self._tamponu_ses_yap(ornekler, kanallar, ses_seviyesi)

    def _nota_dizisi_ses(self, ornek_hizi: int, kanallar: int,
                         frekanslar: List[float], nota_suresi: float,
                         ses_seviyesi: float) -> pygame.mixer.Sound:
        """Ardışık kısa notalardan oluşan yükselme sinyali üretir."""
        nota_ornek = max(1, int(ornek_hizi * nota_suresi))
        ornekler: List[int] = []
        for frekans in frekanslar:
            for i in range(nota_ornek):
                t = i / float(nota_ornek)
                zarf = 1.0 - t * 0.65
                dalga = math.sin(math.tau * frekans * i / ornek_hizi)
                ornekler.append(int(24000 * zarf * dalga))
        return self._tamponu_ses_yap(ornekler, kanallar, ses_seviyesi)

    def cal(self, ad: str) -> None:
        """Ses açıksa ve ses aygıtı varsa belirtilen efekti çalar."""
        if not self.ses_mevcut or not self.ses_acik:
            return
        ses: Optional[pygame.mixer.Sound] = self.sesler.get(ad)
        if ses is not None:
            try:
                ses.play()
            except pygame.error:
                pass

    def ses_ac_kapa(self) -> None:
        """M tuşuna basıldığında sesi açıp kapatır."""
        self.ses_acik = not self.ses_acik


# ==============================================================================
# ARKA PLAN YILDIZLARI VE EFEKT SINIFLARI
# ==============================================================================

class YildizAlani:
    """Karanlık uzayda farklı hızlarda aşağı kayan 3 katmanlı yıldız alanı."""

    def __init__(self, adet: int) -> None:
        self.yildizlar: List[List[float]] = []
        for _ in range(adet):
            katman = random.choice([1, 2, 3])
            x = random.uniform(0, EKRAN_GENISLIGI)
            y = random.uniform(0, EKRAN_YUKSEKLIGI)
            hiz = 12.0 * katman + random.uniform(0.0, 8.0)
            boyut = 1 if katman == 1 else (2 if katman == 2 else 3)
            # [x, y, hiz, boyut, katman]
            self.yildizlar.append([x, y, hiz, float(boyut), float(katman)])

    def guncelle(self, dt: float) -> None:
        """Yıldızları yavaşça aşağı kaydırır, alta inenleri üstten tekrar başlatır."""
        for yildiz in self.yildizlar:
            yildiz[1] += yildiz[2] * dt
            if yildiz[1] > EKRAN_YUKSEKLIGI + 4:
                yildiz[1] = -4.0
                yildiz[0] = random.uniform(0, EKRAN_GENISLIGI)

    def ciz(self, ekran: pygame.Surface, arka_plan: Optional[pygame.Surface] = None) -> None:
        """Arka plan dokusunun üzerine farklı parlaklıklarda yıldızları çizer."""
        if arka_plan is not None:
            ekran.blit(arka_plan, (0, 0))
        else:
            ekran.fill(UZAY_SIYAHI)
        for yildiz in self.yildizlar:
            x = int(yildiz[0])
            y = int(yildiz[1])
            boyut = int(yildiz[3])
            katman = int(yildiz[4])

            if katman == 1:
                renk = (95, 110, 150)
                ekran.fill(renk, (x, y, 1, 1))
            elif katman == 2:
                renk = (160, 180, 230)
                pygame.draw.circle(ekran, renk, (x, y), 1)
            else:
                renk = (220, 240, 255)
                pygame.draw.circle(ekran, renk, (x, y), boyut // 2 + 1)


class MeteorAlani:
    """Arka planda sadece süs olarak yavaşça süzülen dekoratif meteorlar."""

    def __init__(self, adet: int, gorseller: List[pygame.Surface]) -> None:
        self.gorseller = gorseller
        self.meteorlar: List[Dict] = []
        for _ in range(adet):
            self.meteorlar.append(self._yeni_meteor(ekran_ici=True))

    def _yeni_meteor(self, ekran_ici: bool = False) -> Dict:
        """Yeni bir dekoratif meteor verisi oluşturur."""
        x = random.uniform(20, EKRAN_GENISLIGI - 20)
        y = random.uniform(40, EKRAN_YUKSEKLIGI - 20) if ekran_ici else random.uniform(-120, -40)
        return {
            "x": x,
            "y": y,
            "vx": random.uniform(-14.0, 14.0),
            "vy": random.uniform(22.0, 48.0),
            "aci": random.uniform(0.0, 360.0),
            "donme": random.uniform(-25.0, 25.0),
            "indeks": random.randint(0, max(0, len(self.gorseller) - 1)),
            "yaricap": random.randint(12, 24),
        }

    def guncelle(self, dt: float) -> None:
        """Meteorları yavaşça kaydırır ve döndürür."""
        for i, m in enumerate(self.meteorlar):
            m["x"] += m["vx"] * dt
            m["y"] += m["vy"] * dt
            m["aci"] = (m["aci"] + m["donme"] * dt) % 360.0
            if m["y"] > EKRAN_YUKSEKLIGI + 70 or m["x"] < -80 or m["x"] > EKRAN_GENISLIGI + 80:
                self.meteorlar[i] = self._yeni_meteor(ekran_ici=False)

    def ciz(self, ekran: pygame.Surface) -> None:
        """Dekoratif meteorları arka plana çizer (görsel yoksa sade daire çizer)."""
        for m in self.meteorlar:
            konum = (int(m["x"]), int(m["y"]))
            if self.gorseller:
                img = self.gorseller[m["indeks"]]
                donmus = pygame.transform.rotate(img, m["aci"])
                dik = donmus.get_rect(center=konum)
                ekran.blit(donmus, dik)
            else:
                pygame.draw.circle(ekran, (65, 60, 80), konum, m["yaricap"], 1)


class Parcacik:
    """Patlama ve motor izi için kullanılan kısa ömürlü neon parçacık."""

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 renk: Tuple[int, int, int], yaricap: float, omur: float) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.renk = renk
        self.baslangic_yaricap = yaricap
        self.omur = omur
        self.toplam_omur = omur

    def guncelle(self, dt: float) -> None:
        """Parçacığı ilerletir, yavaşlatır ve ömrünü azaltır."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.94
        self.vy *= 0.94
        self.omur -= dt

    def bitti_mi(self) -> bool:
        """Parçacığın görünme süresi dolduysa True döndürür."""
        return self.omur <= 0.0

    def ciz(self, ekran: pygame.Surface) -> None:
        """Kalan ömre göre küçülen parlak bir daire çizer."""
        oran = max(0.0, self.omur / self.toplam_omur)
        r = max(1, int(self.baslangic_yaricap * oran))
        pygame.draw.circle(ekran, self.renk, (int(self.x), int(self.y)), r)


class SokDalgasi:
    """Patlamalarda hızlıca büyüyüp sönümlenen şok dalgası halkası."""

    def __init__(self, x: float, y: float, maks_yaricap: float,
                 renk: Tuple[int, int, int], sure: float = 0.35) -> None:
        self.x = x
        self.y = y
        self.maks_yaricap = maks_yaricap
        self.renk = renk
        self.omur = sure
        self.toplam_omur = sure

    def guncelle(self, dt: float) -> None:
        """Şok dalgasının ömrünü azaltır."""
        self.omur -= dt

    def bitti_mi(self) -> bool:
        """Süresi dolduysa True döndürür."""
        return self.omur <= 0.0

    def ciz(self, ekran: pygame.Surface, gorseller: Optional[GorselHaznesi] = None) -> None:
        """Kalan süreye göre büyüyen halka ve merkez parlama yıldızı çizer."""
        ilerleme = 1.0 - max(0.0, self.omur / self.toplam_omur)
        r = max(4, int(self.maks_yaricap * ilerleme))
        kalinlik = max(1, int(5 * (1.0 - ilerleme)))
        pygame.draw.circle(ekran, self.renk, (int(self.x), int(self.y)), r, kalinlik)
        if ilerleme < 0.55 and gorseller is not None and gorseller.patlama_yildiz is not None:
            yildiz = gorseller.patlama_yildiz
            yw = yildiz.get_width() // 2
            ekran.blit(yildiz, (int(self.x) - yw, int(self.y) - yw))


class UcanYazi:
    """Düşman ölünce yukarı doğru süzülüp kaybolan +10 puan yazısı."""

    def __init__(self, x: float, y: float, metin: str,
                 renk: Tuple[int, int, int] = NEON_SARI) -> None:
        self.x = x
        self.y = y
        self.metin = metin
        self.renk = renk
        self.omur = 0.75
        self.toplam_omur = 0.75

    def guncelle(self, dt: float) -> None:
        """Yazıyı yukarı doğru hareket ettirir."""
        self.y -= 42.0 * dt
        self.omur -= dt

    def bitti_mi(self) -> bool:
        """Yazının görünme süresi bittiyse True döndürür."""
        return self.omur <= 0.0

    def ciz(self, ekran: pygame.Surface, font: pygame.font.Font,
            paket_font_aktif: bool = False) -> None:
        """Yazıyı kalan süreye göre soluklaştırarak ekrana çizer."""
        oran = max(0.0, self.omur / self.toplam_omur)
        temiz_metin = yazi_uyumla(self.metin, paket_font_aktif)
        yuzey = font.render(temiz_metin, True, self.renk)
        yuzey.set_alpha(int(255 * oran))
        konum = yuzey.get_rect(center=(int(self.x), int(self.y)))
        ekran.blit(yuzey, konum)


# ==============================================================================
# ANA OYUN SINIFLARI (MERMİ, OYUNCU, DÜŞMAN)
# ==============================================================================

class GucTakviyesi:
    """Ölen düşmanlardan düşen can, kalkan ve hızlı ateş güçlendirmeleri."""

    def __init__(self, x: float, y: float, tur: str) -> None:
        self.x = x
        self.y = y
        self.tur = tur  # "can", "kalkan", "hizli_ates"
        self.yaricap = GUC_YARICAP
        self.omur = GUC_OMUR
        self.nabiz = 0.0

    def guncelle(self, dt: float) -> None:
        """Nabız animasyonunu ilerletir ve ömrü azaltır."""
        self.omur -= dt
        self.nabiz += dt * 5.0

    def bitti_mi(self) -> bool:
        """Süresi dolduysa True döndürür."""
        return self.omur <= 0.0

    def ciz(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Güçlendirme türüne göre parlak neon simge çizer."""
        # Son 2.5 saniyede alınmazsa yanıp sönerek uyar
        if self.omur < 2.5 and int(self.omur * 10) % 2 == 0:
            return

        if self.tur == "can":
            parlama = gorseller.guc_parlama_can
            renk = NEON_YESIL
        elif self.tur == "kalkan":
            parlama = gorseller.guc_parlama_kalkan
            renk = NEON_CAMGOBEGI
        else:
            parlama = gorseller.guc_parlama_hizli_ates
            renk = NEON_SARI

        pw = parlama.get_width() // 2
        ekran.blit(parlama, (int(self.x) - pw, int(self.y) - pw))

        paket_gorsel = gorseller.guc_gorselleri.get(self.tur)
        if paket_gorsel is not None:
            olcek_boyut = max(22, 32 + int(math.sin(self.nabiz) * 3.0))
            if olcek_boyut != 32:
                gorsel = pygame.transform.smoothscale(paket_gorsel, (olcek_boyut, olcek_boyut))
            else:
                gorsel = paket_gorsel
            dik = gorsel.get_rect(center=(int(self.x), int(self.y)))
            ekran.blit(gorsel, dik)
            return

        r = self.yaricap + int(math.sin(self.nabiz) * 2.0)
        merkez = (int(self.x), int(self.y))
        pygame.draw.circle(ekran, PANEL_ARKA_PLAN, merkez, r)
        pygame.draw.circle(ekran, renk, merkez, r, 2)

        # Türüne göre iç simge çiz
        cx, cy = merkez
        if self.tur == "can":
            # Artı işareti
            pygame.draw.rect(ekran, renk, (cx - 2, cy - 6, 4, 12))
            pygame.draw.rect(ekran, renk, (cx - 6, cy - 2, 12, 4))
        elif self.tur == "kalkan":
            # Kalkan altıgeni
            noktalar = [
                (cx, cy - 7),
                (cx + 6, cy - 3),
                (cx + 5, cy + 4),
                (cx, cy + 8),
                (cx - 5, cy + 4),
                (cx - 6, cy - 3),
            ]
            pygame.draw.polygon(ekran, renk, noktalar, 2)
        else:
            # Hızlı ateş şimşek simgesi
            simsek = [(cx + 2, cy - 7), (cx - 4, cy + 1), (cx + 1, cy + 1),
                      (cx - 2, cy + 7), (cx + 5, cy - 1), (cx, cy - 1)]
            pygame.draw.polygon(ekran, renk, simsek)


class Mermi:
    """Oyuncunun ateşlediği neon parlamalı, delici/seken/güdümlü/patlayan mermi."""

    def __init__(self, x: float, y: float, aci: float,
                 delme: int = 0, sekme: int = 0,
                 gudum_gucu: float = 0.0, patlama_yaricap: float = 0.0,
                 hasar: int = 1) -> None:
        self.x = x
        self.y = y
        self.aci = aci
        self.yaricap = MERMI_YARICAP
        self.hiz = MERMI_HIZI
        self.vx = math.cos(aci) * self.hiz
        self.vy = math.sin(aci) * self.hiz
        self.kalan_delme = delme
        self.kalan_sekme = sekme
        self.gudum_gucu = gudum_gucu
        self.patlama_yaricap = patlama_yaricap
        self.hasar = max(1, hasar)
        self.vurulan_idler: List[int] = []
        self.iz: List[Tuple[float, float]] = [(x, y)]

    def guncelle(self, dt: float, dusmanlar: Optional[List["Dusman"]] = None) -> None:
        """Mermiyi ilerletir; güdümlü ise en yakın düşmana yönelir; sekme varsa kenardan seker."""
        self.iz.append((self.x, self.y))
        if len(self.iz) > 5:
            self.iz.pop(0)

        if self.gudum_gucu > 0.0 and dusmanlar:
            en_yakin = None
            en_mesafe = 999999.0
            for d in dusmanlar:
                if id(d) in self.vurulan_idler:
                    continue
                m = (d.x - self.x) ** 2 + (d.y - self.y) ** 2
                if m < en_mesafe:
                    en_mesafe = m
                    en_yakin = d
            if en_yakin is not None:
                hedef_aci = math.atan2(en_yakin.y - self.y, en_yakin.x - self.x)
                fark = (hedef_aci - self.aci + math.pi) % math.tau - math.pi
                maks_donus = self.gudum_gucu * dt
                if abs(fark) <= maks_donus:
                    self.aci = hedef_aci
                else:
                    self.aci += maks_donus if fark > 0.0 else -maks_donus
                self.vx = math.cos(self.aci) * self.hiz
                self.vy = math.sin(self.aci) * self.hiz

        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.kalan_sekme > 0:
            sekti = False
            if self.x <= self.yaricap and self.vx < 0.0:
                self.x = float(self.yaricap)
                self.vx = -self.vx
                sekti = True
            elif self.x >= EKRAN_GENISLIGI - self.yaricap and self.vx > 0.0:
                self.x = float(EKRAN_GENISLIGI - self.yaricap)
                self.vx = -self.vx
                sekti = True
            if self.y <= 46 + self.yaricap and self.vy < 0.0:
                self.y = float(46 + self.yaricap)
                self.vy = -self.vy
                sekti = True
            elif self.y >= EKRAN_YUKSEKLIGI - self.yaricap and self.vy > 0.0:
                self.y = float(EKRAN_YUKSEKLIGI - self.yaricap)
                self.vy = -self.vy
                sekti = True
            if sekti:
                self.aci = math.atan2(self.vy, self.vx)
                self.kalan_sekme -= 1

    def ekran_disinda_mi(self) -> bool:
        """Mermi ekran sınırlarının dışına çıktıysa True döndürür."""
        return (
            self.x < -self.yaricap * 2
            or self.x > EKRAN_GENISLIGI + self.yaricap * 2
            or self.y < -self.yaricap * 2
            or self.y > EKRAN_YUKSEKLIGI + self.yaricap * 2
        )

    def ciz(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Paket lazer görselini döndürerek çizer; görsel yoksa neon daire çizer."""
        if gorseller.mermi_gorseli is not None:
            # Lazer görseli yukarı baktığı için açıya göre döndür
            derece = -math.degrees(self.aci) - 90.0
            donmus = pygame.transform.rotate(gorseller.mermi_gorseli, derece)
            dik = donmus.get_rect(center=(int(self.x), int(self.y)))
            ekran.blit(donmus, dik)
            return

        # Yedek çizim (görsel bulunamazsa)
        for indeks, (ix, iy) in enumerate(self.iz):
            oran = (indeks + 1) / float(len(self.iz) + 1)
            r = max(1, int(self.yaricap * 0.75 * oran))
            pygame.draw.circle(ekran, NEON_TURUNCU, (int(ix), int(iy)), r)

        pw = gorseller.mermi_parlama.get_width() // 2
        ekran.blit(gorseller.mermi_parlama, (int(self.x) - pw, int(self.y) - pw))

        pygame.draw.circle(ekran, NEON_SARI, (int(self.x), int(self.y)), self.yaricap)
        pygame.draw.circle(ekran, BEYAZ, (int(self.x), int(self.y)), max(2, self.yaricap - 2))


class Oyuncu:
    """Fareye dönen, parlama efektli uzay gemisi sınıfı."""

    def __init__(self, x: float, y: float, gemi_turu: str = "dengeli") -> None:
        self.x = x
        self.y = y
        self.yaricap = OYUNCU_YARICAP
        self.gemi_turu = gemi_turu
        if gemi_turu == "hizli":
            self.hiz, self.maks_can, self.mermi_hasari = 330, 4, 1
        elif gemi_turu == "guclu":
            self.hiz, self.maks_can, self.mermi_hasari = 215, 7, 2
        else:
            self.hiz, self.maks_can, self.mermi_hasari = OYUNCU_HIZI, OYUNCU_BASLANGIC_CAN, 1
        self.can = self.maks_can
        self.ates_sayaci = 0.0
        self.dokunulmazlik_sayaci = 0.0
        self.kalkan_sayaci = 0.0
        self.hizli_ates_sayaci = 0.0
        self.atilma_sayaci = 0.0
        self.atilma_bekleme = 0.0
        self.atilma_yon: Tuple[float, float] = (1.0, 0.0)
        self.namlu_parlama_sayaci = 0.0
        self.namlu_konum: Tuple[float, float] = (x, y)
        self.bakis_acisi = 0.0
        self.hareket_ediyor = False
        self.motor_izi_sayaci = 0.0
        self.kalkan_topu_aci = 0.0

    def atilma_baslat(self, tuslar) -> bool:
        """Shift tuşu ile kısa ve dokunulmaz bir atılma başlatır."""
        if self.atilma_bekleme > 0.0 or self.atilma_sayaci > 0.0:
            return False

        yon_x = 0.0
        yon_y = 0.0
        if tuslar[pygame.K_LEFT] or tuslar[pygame.K_a]:
            yon_x -= 1.0
        if tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]:
            yon_x += 1.0
        if tuslar[pygame.K_UP] or tuslar[pygame.K_w]:
            yon_y -= 1.0
        if tuslar[pygame.K_DOWN] or tuslar[pygame.K_s]:
            yon_y += 1.0

        if yon_x == 0.0 and yon_y == 0.0:
            yon_x = math.cos(self.bakis_acisi)
            yon_y = math.sin(self.bakis_acisi)
        else:
            uzunluk = math.hypot(yon_x, yon_y)
            yon_x /= uzunluk
            yon_y /= uzunluk

        self.atilma_yon = (yon_x, yon_y)
        self.atilma_sayaci = ATILMA_SURESI
        self.atilma_bekleme = ATILMA_BEKLEME
        return True

    def guncelle(self, dt: float, tuslar, fare_konumu: Tuple[int, int],
                 parcaciklar: List[Parcacik], kalkan_topu_sayisi: int = 0) -> None:
        """Gemiyi hareket ettirir, atılmayı ve kalkan toplarını günceller."""
        if self.atilma_bekleme > 0.0:
            self.atilma_bekleme = max(0.0, self.atilma_bekleme - dt)

        if self.atilma_sayaci > 0.0:
            self.atilma_sayaci = max(0.0, self.atilma_sayaci - dt)
            self.x += self.atilma_yon[0] * ATILMA_HIZI * dt
            self.y += self.atilma_yon[1] * ATILMA_HIZI * dt
            self.hareket_ediyor = True
            parcaciklar.append(
                Parcacik(
                    self.x,
                    self.y,
                    -self.atilma_yon[0] * 60.0 + random.uniform(-30, 30),
                    -self.atilma_yon[1] * 60.0 + random.uniform(-30, 30),
                    random.choice([NEON_CAMGOBEGI, BEYAZ]),
                    random.uniform(4.5, 7.5),
                    0.22,
                )
            )
        else:
            yon_x = 0.0
            yon_y = 0.0

            if tuslar[pygame.K_LEFT] or tuslar[pygame.K_a]:
                yon_x -= 1.0
            if tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]:
                yon_x += 1.0
            if tuslar[pygame.K_UP] or tuslar[pygame.K_w]:
                yon_y -= 1.0
            if tuslar[pygame.K_DOWN] or tuslar[pygame.K_s]:
                yon_y += 1.0

            self.hareket_ediyor = (yon_x != 0.0 or yon_y != 0.0)

            if yon_x != 0.0 and yon_y != 0.0:
                yon_x *= 0.7071
                yon_y *= 0.7071

            self.x += yon_x * self.hiz * dt
            self.y += yon_y * self.hiz * dt

        self.x = max(float(self.yaricap), min(float(EKRAN_GENISLIGI - self.yaricap), self.x))
        self.y = max(float(self.yaricap + 44), min(float(EKRAN_YUKSEKLIGI - self.yaricap), self.y))

        fare_x, fare_y = fare_konumu
        self.bakis_acisi = math.atan2(fare_y - self.y, fare_x - self.x)

        if self.ates_sayaci > 0.0:
            self.ates_sayaci = max(0.0, self.ates_sayaci - dt)
        if self.dokunulmazlik_sayaci > 0.0:
            self.dokunulmazlik_sayaci = max(0.0, self.dokunulmazlik_sayaci - dt)
        if self.kalkan_sayaci > 0.0:
            self.kalkan_sayaci = max(0.0, self.kalkan_sayaci - dt)
        if self.hizli_ates_sayaci > 0.0:
            self.hizli_ates_sayaci = max(0.0, self.hizli_ates_sayaci - dt)
        if self.namlu_parlama_sayaci > 0.0:
            self.namlu_parlama_sayaci = max(0.0, self.namlu_parlama_sayaci - dt)

        if kalkan_topu_sayisi > 0:
            self.kalkan_topu_aci = (self.kalkan_topu_aci + KALKAN_TOPU_HIZ * dt) % math.tau

        if self.hareket_ediyor and self.atilma_sayaci <= 0.0:
            self.motor_izi_sayaci -= dt
            if self.motor_izi_sayaci <= 0.0:
                self.motor_izi_sayaci = 0.025
                arka_aci = self.bakis_acisi + math.pi + random.uniform(-0.35, 0.35)
                motor_x = self.x + math.cos(self.bakis_acisi + math.pi) * (self.yaricap - 2)
                motor_y = self.y + math.sin(self.bakis_acisi + math.pi) * (self.yaricap - 2)
                parcacik_hiz = random.uniform(55.0, 120.0)
                renk = random.choice([NEON_CAMGOBEGI, NEON_MAVI, BEYAZ])
                parcaciklar.append(
                    Parcacik(
                        motor_x,
                        motor_y,
                        math.cos(arka_aci) * parcacik_hiz,
                        math.sin(arka_aci) * parcacik_hiz,
                        renk,
                        random.uniform(3.0, 5.5),
                        0.28,
                    )
                )

    def kalkan_toplari_konumlari(self, adet: int) -> List[Tuple[float, float]]:
        """Geminin etrafında dönen kalkan toplarının (x, y) konumlarını döndürür."""
        if adet <= 0:
            return []
        konumlar: List[Tuple[float, float]] = []
        for i in range(adet):
            aci = self.kalkan_topu_aci + i * (math.tau / adet)
            konumlar.append((
                self.x + math.cos(aci) * KALKAN_TOPU_MESAFE,
                self.y + math.sin(aci) * KALKAN_TOPU_MESAFE,
            ))
        return konumlar

    def hasar_al(self) -> bool:
        """Atılma, kalkan veya dokunulmazlık yoksa 1 can azaltır."""
        if self.atilma_sayaci > 0.0 or self.kalkan_sayaci > 0.0 or self.dokunulmazlik_sayaci > 0.0:
            return False
        self.can -= 1
        self.dokunulmazlik_sayaci = DOKUNULMAZLIK_SURESI
        return True

    def ates_et(self, silah_seviyesi: int, kartlar: Optional[Dict[str, int]] = None) -> List[Mermi]:
        """Silah seviyesine ve yükseltme kartlarına göre mermiler üretir."""
        if self.ates_sayaci > 0.0:
            return []

        kart_sozluk = kartlar if kartlar is not None else {}
        hiz_sv = kart_sozluk.get("hizli_ates", 0)
        bekleme = ATES_BEKLEME_SURESI * (KART_HIZLI_ATES_CARPANI ** hiz_sv)
        if self.hizli_ates_sayaci > 0.0:
            bekleme *= 0.5
        self.ates_sayaci = max(0.05, bekleme)

        delme = kart_sozluk.get("delici", 0)
        sekme = kart_sozluk.get("seken", 0)
        gudum = KART_GUDUMLU_DONUS * kart_sozluk.get("gudumlu", 0)
        patlama_sv = kart_sozluk.get("patlayan", 0)
        patlama_r = (KART_PATLAMA_YARICAP + (patlama_sv - 1) * 22.0) if patlama_sv > 0 else 0.0
        hasar = self.mermi_hasari + KART_LAZER_HASARI * kart_sozluk.get("lazer", 0)

        namlu_uzaklik = self.yaricap + 6
        cikis_x = self.x + math.cos(self.bakis_acisi) * namlu_uzaklik
        cikis_y = self.y + math.sin(self.bakis_acisi) * namlu_uzaklik

        self.namlu_konum = (cikis_x, cikis_y)
        self.namlu_parlama_sayaci = 0.08

        if silah_seviyesi == 1:
            return [Mermi(cikis_x, cikis_y, self.bakis_acisi, delme, sekme, gudum, patlama_r, hasar)]

        if silah_seviyesi == 2:
            dik_aci = self.bakis_acisi + math.pi / 2.0
            kayma = 7.0
            dx = math.cos(dik_aci) * kayma
            dy = math.sin(dik_aci) * kayma
            return [
                Mermi(cikis_x + dx, cikis_y + dy, self.bakis_acisi, delme, sekme, gudum, patlama_r, hasar),
                Mermi(cikis_x - dx, cikis_y - dy, self.bakis_acisi, delme, sekme, gudum, patlama_r, hasar),
            ]

        sapma = math.radians(YELPAZE_ACISI_DERECE)
        return [
            Mermi(cikis_x, cikis_y, self.bakis_acisi - sapma, delme, sekme, gudum, patlama_r, hasar),
            Mermi(cikis_x, cikis_y, self.bakis_acisi, delme, sekme, gudum, patlama_r, hasar),
            Mermi(cikis_x, cikis_y, self.bakis_acisi + sapma, delme, sekme, gudum, patlama_r, hasar),
        ]

    def ciz(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Uzay gemisini, parlamasını, namlu parlamasını ve kalkanını çizer."""
        # Yanıp sönme efekti
        if self.dokunulmazlik_sayaci > 0.0 and int(self.dokunulmazlik_sayaci * 12) % 2 == 0:
            return

        # Geminin altındaki neon parlama
        pw = gorseller.oyuncu_parlama.get_width() // 2
        ekran.blit(gorseller.oyuncu_parlama, (int(self.x) - pw, int(self.y) - pw))

        gemi_gorseli = gorseller.oyuncu_gemileri.get(self.gemi_turu) or gorseller.oyuncu_gemisi
        if gemi_gorseli is not None:
            # Gemi görseli yukarı baktığı için fare açısına göre döndür
            derece = -math.degrees(self.bakis_acisi) - 90.0
            donmus_gemi = pygame.transform.rotate(gemi_gorseli, derece)
            dik = donmus_gemi.get_rect(center=(int(self.x), int(self.y)))
            ekran.blit(donmus_gemi, dik)
        else:
            # Yedek çizim (görsel bulunamazsa)
            govde_yerel = [
                (21.0, 0.0),
                (-11.0, -15.0),
                (-6.0, -6.0),
                (-14.0, 0.0),
                (-6.0, 6.0),
                (-11.0, 15.0),
            ]
            govde_noktalar = [
                noktayi_dondur(nx, ny, self.bakis_acisi, self.x, self.y)
                for nx, ny in govde_yerel
            ]
            pygame.draw.polygon(ekran, (20, 95, 165), govde_noktalar)
            pygame.draw.polygon(ekran, NEON_CAMGOBEGI, govde_noktalar, 2)

            kokpit_yerel = [(9.0, 0.0), (-2.0, -5.0), (-4.0, 0.0), (-2.0, 5.0)]
            kokpit_noktalar = [
                noktayi_dondur(nx, ny, self.bakis_acisi, self.x, self.y)
                for nx, ny in kokpit_yerel
            ]
            pygame.draw.polygon(ekran, BEYAZ, kokpit_noktalar)

        # Ateş ederken namlu ucunda parlama
        if self.namlu_parlama_sayaci > 0.0:
            nx, ny = self.namlu_konum
            nw = gorseller.namlu_parlama.get_width() // 2
            ekran.blit(gorseller.namlu_parlama, (int(nx) - nw, int(ny) - nw))
            if gorseller.namlu_yildiz is not None:
                yw = gorseller.namlu_yildiz.get_width() // 2
                ekran.blit(gorseller.namlu_yildiz, (int(nx) - yw, int(ny) - yw))
            else:
                pygame.draw.circle(ekran, BEYAZ, (int(nx), int(ny)), 5)

        # Aktif kalkan varsa paket kalkan görselini veya neon halkayı çiz
        if self.kalkan_sayaci > 0.0:
            if self.kalkan_sayaci > 1.5 or int(self.kalkan_sayaci * 10) % 2 == 0:
                if gorseller.kalkan_efekti is not None:
                    derece = -math.degrees(self.bakis_acisi) - 90.0
                    donmus_kalkan = pygame.transform.rotate(gorseller.kalkan_efekti, derece)
                    kdik = donmus_kalkan.get_rect(center=(int(self.x), int(self.y)))
                    ekran.blit(donmus_kalkan, kdik)
                else:
                    merkez = (int(self.x), int(self.y))
                    pygame.draw.circle(ekran, NEON_CAMGOBEGI, merkez, self.yaricap + 8, 2)
                    pygame.draw.circle(ekran, BEYAZ, merkez, self.yaricap + 10, 1)


class Dusman:
    """Temel düşman, özel düşman ve üç saldırı tarzlı boss sınıfı."""

    def __init__(self, x: float, y: float, temel_hiz: float,
                 tur: str = "normal", dalga: int = 1) -> None:
        self.x = x
        self.y = y
        self.tur = tur
        self.donme_acisi = random.uniform(0.0, math.tau)
        self.bakis_acisi = 0.0
        self.vurus_parlama = 0.0
        self.kalkan = 0
        self.kalkan_maks = 0
        self.patlama_sayaci = -1.0
        self.patladi = False
        self.iyilestirme_sayaci = IYILESTIRICI_ARALIGI
        self.boss_tipi = ""
        self.saldiri_sayaci = 0.0
        self.hucum_sayaci = 0.0
        self.hucum_uyari_sayaci = 0.0
        self.hucum_yonu = (0.0, 0.0)
        self.boss_adi = ""

        # Düşman türüne göre hız, can, boyut, renk ve puan ayarla
        if tur == "hizli":
            self.yaricap = 16.0
            self.hiz = temel_hiz * 1.55
            self.maks_can = 1
            self.puan = DUSMAN_PUAN
            self.renk = NEON_PEMBE
            self.donme_hizi = 0.0
        elif tur == "zirhli":
            self.yaricap = 26.0
            self.hiz = temel_hiz * 0.62
            self.maks_can = ZIRHLI_DUSMAN_CAN
            self.puan = ZIRHLI_DUSMAN_PUAN
            self.renk = NEON_MOR
            self.donme_hizi = random.choice([-1.0, 1.0]) * 1.4
        elif tur == "kalkanli":
            self.yaricap = 25.0
            self.hiz = temel_hiz * 0.78
            self.maks_can = 2
            self.puan = 25
            self.renk = NEON_CAMGOBEGI
            self.donme_hizi = random.choice([-1.0, 1.0]) * 1.0
            self.kalkan = self.kalkan_maks = 2
        elif tur == "kamikaze":
            self.yaricap = 19.0
            self.hiz = temel_hiz * 0.92
            self.maks_can = 1
            self.puan = 20
            self.renk = NEON_KIRMIZI
            self.donme_hizi = 2.8
        elif tur == "iyilestirici":
            self.yaricap = 23.0
            self.hiz = temel_hiz * 0.72
            self.maks_can = 2
            self.puan = 35
            self.renk = NEON_YESIL
            self.donme_hizi = 1.2
        elif tur == "boss":
            self.yaricap = 76.0
            self.hiz = temel_hiz * 0.55
            boss_seviyesi = max(0, (dalga // BOSS_DALGA_ARALIGI) - 1)
            self.maks_can = BOSS_BASLANGIC_CAN + boss_seviyesi * BOSS_DALGA_CAN_ARTISI
            self.puan = BOSS_PUAN
            self.renk = NEON_TURUNCU
            self.donme_hizi = 1.2
            boss_turleri = [
                ("fan", "YELPAZE BOSS"),
                ("cagirici", "TAKVİYE BOSS"),
                ("dalici", "DALGIÇ BOSS"),
            ]
            boss_index = max(0, (dalga // BOSS_DALGA_ARALIGI - 1) % len(boss_turleri))
            self.boss_tipi, self.boss_adi = boss_turleri[boss_index]
            self.saldiri_sayaci = 1.25
        else:
            self.yaricap = 20.0
            self.hiz = temel_hiz
            self.maks_can = 1
            self.puan = DUSMAN_PUAN
            self.renk = NEON_KIRMIZI
            self.donme_hizi = random.choice([-1.0, 1.0]) * random.uniform(2.2, 3.8)

        self.can = self.maks_can

    @classmethod
    def rastgele_kenardan_olustur(cls, temel_hiz: float,
                                  tur: str = "normal", dalga: int = 1) -> "Dusman":
        """Ekranın dört kenarından birinden rastgele konumda düşman doğurur."""
        kenar = random.choice(["ust", "alt", "sol", "sag"])
        pay = 95 if tur == "boss" else 34

        if kenar == "ust":
            x = random.uniform(40, EKRAN_GENISLIGI - 40)
            y = -pay
        elif kenar == "alt":
            x = random.uniform(40, EKRAN_GENISLIGI - 40)
            y = EKRAN_YUKSEKLIGI + pay
        elif kenar == "sol":
            x = -pay
            y = random.uniform(60, EKRAN_YUKSEKLIGI - 20)
        else:
            x = EKRAN_GENISLIGI + pay
            y = random.uniform(60, EKRAN_YUKSEKLIGI - 20)

        return cls(x, y, temel_hiz, tur=tur, dalga=dalga)

    def hasar_al(self) -> bool:
        """Düşmana 1 hasar verir. Öldüyse True döndürür."""
        if self.kalkan > 0:
            self.kalkan -= 1
            self.vurus_parlama = 0.09
            return False
        self.can -= 1
        self.vurus_parlama = 0.09
        return self.can <= 0

    def guncelle(self, dt: float, hedef_x: float, hedef_y: float,
                 yavaslat: float = 0.0) -> bool:
        """Düşmanı hareket ettirir; True dönerse kamikaze patlamıştır."""
        hareket_carpani = max(0.45, 1.0 - KART_YAVASLAT_CARPANI * yavaslat)
        fark_x = hedef_x - self.x
        fark_y = hedef_y - self.y
        mesafe = math.hypot(fark_x, fark_y)

        if mesafe > 0.0:
            self.bakis_acisi = math.atan2(fark_y, fark_x)

        if self.tur == "kamikaze":
            if self.patlama_sayaci < 0.0 and mesafe <= KAMIKAZE_UYARI_MESAFE:
                self.patlama_sayaci = KAMIKAZE_FITIL_SURESI
            if self.patlama_sayaci >= 0.0:
                self.patlama_sayaci -= dt
                if self.patlama_sayaci <= 0.0:
                    self.patladi = True
                    return True
                hiz = self.hiz * 2.0 * hareket_carpani
            else:
                hiz = self.hiz * hareket_carpani
            if mesafe > 0.0:
                self.x += (fark_x / mesafe) * hiz * dt
                self.y += (fark_y / mesafe) * hiz * dt
        elif self.tur == "boss" and self.boss_tipi == "dalici":
            if self.hucum_sayaci > 0.0:
                self.x += self.hucum_yonu[0] * self.hiz * hareket_carpani * 3.0 * dt
                self.y += self.hucum_yonu[1] * self.hiz * hareket_carpani * 3.0 * dt
                self.hucum_sayaci = max(0.0, self.hucum_sayaci - dt)
            else:
                if mesafe > 0.0:
                    self.x += (fark_x / mesafe) * self.hiz * hareket_carpani * dt
                    self.y += (fark_y / mesafe) * self.hiz * hareket_carpani * dt
                if self.hucum_uyari_sayaci > 0.0:
                    self.hucum_uyari_sayaci -= dt
                    if self.hucum_uyari_sayaci <= 0.0:
                        self.hucum_sayaci = BOSS_HUCUM_SURESI
                else:
                    self.saldiri_sayaci -= dt
                    if self.saldiri_sayaci <= 0.0 and mesafe > 0.0:
                        self.hucum_yonu = (fark_x / mesafe, fark_y / mesafe)
                        self.hucum_uyari_sayaci = BOSS_HUCUM_UYARI
                        self.saldiri_sayaci = BOSS_HUCUM_ARALIGI
        else:
            if mesafe > 0.0:
                self.x += (fark_x / mesafe) * self.hiz * hareket_carpani * dt
                self.y += (fark_y / mesafe) * self.hiz * hareket_carpani * dt

        if self.tur == "boss" and self.can <= self.maks_can / 2.0:
            hiz_carpani = BOSS_ENRAGE_CARPANI
        else:
            hiz_carpani = 1.0
        self.hiz = max(1.0, self.hiz)
        if self.tur == "boss":
            temel_hiz = self.hiz / getattr(self, "son_hiz_carpani", 1.0)
            self.son_hiz_carpani = hiz_carpani
            self.hiz = temel_hiz * hiz_carpani

        if self.tur == "iyilestirici":
            self.iyilestirme_sayaci -= dt

        self.donme_acisi += self.donme_hizi * dt
        if self.vurus_parlama > 0.0:
            self.vurus_parlama = max(0.0, self.vurus_parlama - dt)
        return False

    def iyilestir(self, miktar: int = 1) -> int:
        """Canı eksik yakındaki bir müttefiki iyileştirir; verilen gerçek canı döndürür."""
        onceki = self.can
        self.can = min(self.maks_can, self.can + miktar)
        return self.can - onceki

    def ciz(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Düşmanı paket görseliyle (yoksa yedek şekillerle) çizer."""
        paket_gorsel = gorseller.dusman_gorselleri.get(self.tur)
        if paket_gorsel is not None:
            self._ciz_paket_gorseli(ekran, gorseller, paket_gorsel)
        elif self.tur == "hizli":
            self._ciz_hizli(ekran, gorseller)
        elif self.tur == "zirhli":
            self._ciz_zirhli(ekran, gorseller)
        elif self.tur == "boss":
            self._ciz_boss(ekran, gorseller)
        else:
            self._ciz_normal(ekran, gorseller)

        if self.tur == "kalkanli":
            pygame.draw.circle(ekran, NEON_CAMGOBEGI, (int(self.x), int(self.y)), int(self.yaricap + 7), 2)
            for i in range(self.kalkan_maks):
                renk = NEON_CAMGOBEGI if i < self.kalkan else (35, 55, 70)
                pygame.draw.rect(ekran, renk, (int(self.x - 18 + i * 20), int(self.y - self.yaricap - 13), 15, 4))
        elif self.tur == "kamikaze" and self.patlama_sayaci >= 0.0:
            pygame.draw.circle(ekran, NEON_KIRMIZI, (int(self.x), int(self.y)), int(self.yaricap + 9), 3)
        elif self.tur == "iyilestirici":
            pygame.draw.circle(ekran, NEON_YESIL, (int(self.x), int(self.y)), int(self.yaricap + 6), 2)
            pygame.draw.line(ekran, BEYAZ, (int(self.x - 7), int(self.y)), (int(self.x + 7), int(self.y)), 3)
            pygame.draw.line(ekran, BEYAZ, (int(self.x), int(self.y - 7)), (int(self.x), int(self.y + 7)), 3)
        elif self.tur == "boss" and self.boss_tipi == "dalici" and self.hucum_uyari_sayaci > 0.0:
            son_x = int(self.x + self.hucum_yonu[0] * EKRAN_GENISLIGI)
            son_y = int(self.y + self.hucum_yonu[1] * EKRAN_GENISLIGI)
            pygame.draw.line(ekran, NEON_KIRMIZI, (int(self.x), int(self.y)), (son_x, son_y), 3)

    def _ciz_paket_gorseli(self, ekran: pygame.Surface, gorseller: GorselHaznesi,
                           gorsel: pygame.Surface) -> None:
        """Kırmızı tonlu paket düşman görselini döndürerek ve zırh canını göstererek çizer."""
        # Alt parlama (Boss için daha büyük kırmızı/turuncu parlama)
        if self.tur == "boss":
            parlama = gorseller.dusman_parlama_boss
        elif self.tur == "zirhli":
            parlama = gorseller.dusman_parlama_zirhli
        elif self.tur == "hizli":
            parlama = gorseller.dusman_parlama_hizli
        else:
            parlama = gorseller.dusman_parlama_normal

        pw = parlama.get_width() // 2
        ekran.blit(parlama, (int(self.x) - pw, int(self.y) - pw))

        # Boss yavaşça kendi etrafında döner; diğer düşman gemileri oyuncuya doğru bakar
        if self.tur == "boss":
            derece = math.degrees(self.donme_acisi)
        else:
            # Kenney düşman gemileri aşağı baktığı için +90 derece eklenir
            derece = -math.degrees(self.bakis_acisi) + 90.0

        donmus = pygame.transform.rotate(gorsel, derece)
        dik = donmus.get_rect(center=(int(self.x), int(self.y)))
        ekran.blit(donmus, dik)

        # Vurulma anında kısa beyaz parlama
        if self.vurus_parlama > 0.0:
            vurus_gorsel = gorseller.dusman_vurus_gorselleri.get(self.tur)
            if vurus_gorsel is not None:
                donmus_vurus = pygame.transform.rotate(vurus_gorsel, derece)
                ekran.blit(donmus_vurus, donmus_vurus.get_rect(center=(int(self.x), int(self.y))))

        # Zırhlı düşmanın kalan canını göstermek için üzerinde 3 bölmeli mini çubuk
        if self.tur == "zirhli":
            cubuk_gen = 34
            bolme_gen = 10
            bas_x = int(self.x - cubuk_gen // 2)
            bas_y = int(self.y - self.yaricap - 10)
            for i in range(self.maks_can):
                renk = NEON_KIRMIZI if i < self.can else (55, 25, 35)
                pygame.draw.rect(ekran, renk, (bas_x + i * 12, bas_y, bolme_gen, 4))

    def _ciz_normal(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Normal düşman: dönen 4 dikenli neon kırmızı yıldız ve tek göz."""
        pw = gorseller.dusman_parlama_normal.get_width() // 2
        ekran.blit(gorseller.dusman_parlama_normal, (int(self.x) - pw, int(self.y) - pw))

        noktalar: List[Tuple[int, int]] = []
        dis_r = self.yaricap + 3.0
        ic_r = self.yaricap * 0.58
        for i in range(8):
            aci = self.donme_acisi + i * (math.pi / 4.0)
            r = dis_r if i % 2 == 0 else ic_r
            noktalar.append((int(self.x + math.cos(aci) * r), int(self.y + math.sin(aci) * r)))

        ic_renk = BEYAZ if self.vurus_parlama > 0.0 else (140, 20, 45)
        pygame.draw.polygon(ekran, ic_renk, noktalar)
        pygame.draw.polygon(ekran, NEON_KIRMIZI, noktalar, 2)

        goz_x = int(self.x + math.cos(self.bakis_acisi) * 3.0)
        goz_y = int(self.y + math.sin(self.bakis_acisi) * 3.0)
        pygame.draw.circle(ekran, NEON_SARI, (goz_x, goz_y), 5)
        pygame.draw.circle(ekran, UZAY_SIYAHI, (goz_x, goz_y), 2)

    def _ciz_hizli(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Hızlı ama zayıf düşman: oyuncuya dönük ince sivri pembe ok şekli."""
        pw = gorseller.dusman_parlama_hizli.get_width() // 2
        ekran.blit(gorseller.dusman_parlama_hizli, (int(self.x) - pw, int(self.y) - pw))

        yerel = [(16.0, 0.0), (-11.0, -10.0), (-5.0, 0.0), (-11.0, 10.0)]
        noktalar = [noktayi_dondur(nx, ny, self.bakis_acisi, self.x, self.y) for nx, ny in yerel]
        ic_renk = BEYAZ if self.vurus_parlama > 0.0 else (165, 20, 90)
        pygame.draw.polygon(ekran, ic_renk, noktalar)
        pygame.draw.polygon(ekran, NEON_PEMBE, noktalar, 2)

        # Çift parlak göz
        for goz_ny in (-3.0, 3.0):
            gx, gy = noktayi_dondur(3.0, goz_ny, self.bakis_acisi, self.x, self.y)
            pygame.draw.circle(ekran, BEYAZ, (gx, gy), 2)

    def _ciz_zirhli(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Yavaş ama 3 vuruşta ölen düşman: dönen mor altıgen zırh ve mini can göstergesi."""
        pw = gorseller.dusman_parlama_zirhli.get_width() // 2
        ekran.blit(gorseller.dusman_parlama_zirhli, (int(self.x) - pw, int(self.y) - pw))

        noktalar: List[Tuple[int, int]] = []
        for i in range(6):
            aci = self.donme_acisi + i * (math.pi / 3.0)
            noktalar.append((
                int(self.x + math.cos(aci) * self.yaricap),
                int(self.y + math.sin(aci) * self.yaricap),
            ))

        ic_renk = BEYAZ if self.vurus_parlama > 0.0 else (85, 25, 135)
        pygame.draw.polygon(ekran, ic_renk, noktalar)
        pygame.draw.polygon(ekran, NEON_MOR, noktalar, 3)

        # İki kızgın göz
        for goz_ny in (-6.0, 6.0):
            gx, gy = noktayi_dondur(6.0, goz_ny, self.bakis_acisi, self.x, self.y)
            pygame.draw.circle(ekran, NEON_CAMGOBEGI, (gx, gy), 4)
            pygame.draw.circle(ekran, UZAY_SIYAHI, (gx, gy), 2)

        # Kalan canı gösteren 3 küçük bölme (düşmanın üstünde)
        cubuk_gen = 28
        bolme_gen = 8
        bas_x = int(self.x - cubuk_gen // 2)
        bas_y = int(self.y - self.yaricap - 10)
        for i in range(self.maks_can):
            renk = NEON_MOR if i < self.can else (45, 35, 65)
            pygame.draw.rect(ekran, renk, (bas_x + i * 10, bas_y, bolme_gen, 4))

    def _ciz_boss(self, ekran: pygame.Surface, gorseller: GorselHaznesi) -> None:
        """Her 5 dalgada gelen büyük Boss: çok dikenli dönen gövde ve kızgın gözler."""
        pw = gorseller.dusman_parlama_boss.get_width() // 2
        ekran.blit(gorseller.dusman_parlama_boss, (int(self.x) - pw, int(self.y) - pw))

        # 12 dikenli büyük dış halka
        dis_noktalar: List[Tuple[int, int]] = []
        for i in range(16):
            aci = self.donme_acisi + i * (math.pi / 8.0)
            r = self.yaricap + 7.0 if i % 2 == 0 else self.yaricap * 0.78
            dis_noktalar.append((
                int(self.x + math.cos(aci) * r),
                int(self.y + math.sin(aci) * r),
            ))

        ic_renk = BEYAZ if self.vurus_parlama > 0.0 else (130, 35, 20)
        pygame.draw.polygon(ekran, ic_renk, dis_noktalar)
        pygame.draw.polygon(ekran, NEON_TURUNCU, dis_noktalar, 3)

        # İç zırh halkası
        pygame.draw.circle(ekran, (75, 15, 45), (int(self.x), int(self.y)), int(self.yaricap * 0.56))
        pygame.draw.circle(ekran, NEON_KIRMIZI, (int(self.x), int(self.y)), int(self.yaricap * 0.56), 2)

        # Oyuncuya bakan 2 büyük göz + merkez çekirdek
        for goz_ny in (-13.0, 13.0):
            gx, gy = noktayi_dondur(12.0, goz_ny, self.bakis_acisi, self.x, self.y)
            pygame.draw.circle(ekran, NEON_SARI, (gx, gy), 7)
            pygame.draw.circle(ekran, NEON_KIRMIZI, (gx, gy), 3)


# ==============================================================================
# OYUN DURUMU VE ÇİZİM FONKSİYONLARI
# ==============================================================================

def rastgele_dusman_turu_sec(dalga: int) -> str:
    """Yeni düşmanları daha ileri dalgalarda azar azar havuza ekler."""
    sayi = random.random()
    if dalga == 1:
        # İlk dalgada normal ve hızlı düşmanlar ağırlıklı, arada zırhlı da çıkar
        if sayi < 0.60:
            return "normal"
        if sayi < 0.85:
            return "hizli"
        return "zirhli"
    agirliklar = [("normal", 0.38), ("hizli", 0.25), ("zirhli", 0.22)]
    if dalga >= KALKANLI_DUSMAN_ILK_DALGA:
        agirliklar.append(("kalkanli", 0.08))
    if dalga >= KAMIKAZE_DUSMAN_ILK_DALGA:
        agirliklar.append(("kamikaze", 0.09))
    if dalga >= IYILESTIRICI_DUSMAN_ILK_DALGA:
        agirliklar.append(("iyilestirici", 0.08))
    toplam = sum(agirlik for _, agirlik in agirliklar)
    secim = random.random() * toplam
    for tur, agirlik in agirliklar:
        secim -= agirlik
        if secim <= 0.0:
            return tur
    return "normal"


def yeni_oyun_olustur(yuksek_skor: int, gemi_turu: str = "dengeli",
                     zorluk: str = "Normal") -> Dict:
    """Yeni bir oyun oturumu için tüm değişkenleri sıfırlar."""
    hiz_carpani, dusman_sayisi_carpani, guc_dusme_carpani = ZORLUK_CARPANLARI.get(
        zorluk, ZORLUK_CARPANLARI["Normal"]
    )
    baslangic_dusman = max(5, int(round(DALGA_BASLANGIC_DUSMAN * dusman_sayisi_carpani)))
    return {
        "oyuncu": Oyuncu(EKRAN_GENISLIGI / 2.0, EKRAN_YUKSEKLIGI / 2.0, gemi_turu),
        "mermiler": [],
        "dusmanlar": [],
        "dusman_mermileri": [],
        "guclendirmeler": [],
        "parcaciklar": [],
        "sok_dalgalari": [],
        "ucan_yazilar": [],
        "puan": 0,
        "yuksek_skor": yuksek_skor,
        "dalga": 1,
        "dogacak_dusman": baslangic_dusman,
        "boss_bekliyor": False,
        "boss_adi_sayaci": 0.0,
        "dusman_hizi": float(DUSMAN_BASLANGIC_HIZI * hiz_carpani),
        "dogma_araligi": DOGMA_ARALIGI_BASLANGIC,
        "dogma_sayaci": 0.4,
        "dalga_yazi_sayaci": 0.0,
        "sarsinti_sayaci": 0.0,
        "hasar_kizariklik_sayaci": 0.0,
        "kombo": 0,
        "kombo_sayaci": 0.0,
        "en_yuksek_kombo": 0,
        "kartlar": {},
        "zorluk": zorluk,
        "zorluk_hiz_carpani": hiz_carpani,
        "zorluk_sayi_carpani": dusman_sayisi_carpani,
        "guc_dusme_carpani": guc_dusme_carpani,
        "gemi_turu": gemi_turu,
        "ozel_sarj": 0,
        "ozel_saldiri_tetiklendi": False,
        "drone_sayaci": KART_DRONE_ATIS_ARALIGI,
        "dalga_olayi": "yok",
        "olay_sayaci": 0.0,
        "olay_duyuru_sayaci": 0.0,
        "olay_dogma_sayaci": 0.0,
        "meteorlar": [],
        "sonsuz_mod": False,
        "basarimlar": [],
        "secim_kartlari": [],
        "kart_kutulari": [],
        "yeni_rekor": False,
    }


def kombo_carpani_hesapla(kombo: int) -> int:
    """Kombo sayısına göre puan çarpanını (1x - 4x) döndürür."""
    if kombo >= 10:
        return min(KOMBO_MAKS_CARPAN, 4)
    if kombo >= 6:
        return 3
    if kombo >= 3:
        return 2
    return 1


def kart_secenekleri_olustur() -> List[Tuple[str, str, str, Tuple[int, int, int]]]:
    """Yükseltme kartları arasından rastgele 3 farklı kart seçer."""
    nadirler = [kart for kart in YUKSELTME_KARTLARI if kart[0] in NADIR_KARTLAR]
    normaller = [kart for kart in YUKSELTME_KARTLARI if kart[0] not in NADIR_KARTLAR]
    secilen = random.sample(normaller, 3)
    if random.random() < 0.38:
        secilen[2] = random.choice(nadirler)
    return secilen


def kart_uygula(oyun: Dict, kart_id: str) -> None:
    """Seçilen yükseltme kartını uygular ve seviyesini 1 artırır."""
    kartlar: Dict[str, int] = oyun["kartlar"]
    kartlar[kart_id] = kartlar.get(kart_id, 0) + 1
    oyuncu: Oyuncu = oyun["oyuncu"]

    if kart_id == "can_yenile":
        if oyuncu.can < oyuncu.maks_can:
            oyuncu.can = min(oyuncu.maks_can, oyuncu.can + 1)
        else:
            oyuncu.maks_can += 1
            oyuncu.can = oyuncu.maks_can


def kalkan_toplari_sayisi(oyun: Dict) -> int:
    """Kalkan topları kartı seviyesine göre aktif top sayısını döndürür."""
    sv = oyun["kartlar"].get("kalkan_toplari", 0)
    return (sv + 1) if sv > 0 else 0


def sonraki_dalgayi_baslat(oyun: Dict) -> None:
    """Dalga numarasını artırıp yeni dalga düşmanlarını hazırlar."""
    oyun["dalga"] += 1
    dalga = oyun["dalga"]
    temel_hiz = DUSMAN_BASLANGIC_HIZI + (dalga - 1) * DALGA_HIZ_ARTISI
    hiz_artis_dalgalari = max(0, dalga - 2)
    oyun["dusman_hizi"] = float(
        temel_hiz * (1.0 + hiz_artis_dalgalari * DUSMAN_HIZ_ARTISI_SONRAKI_DALGALAR)
        * oyun.get("zorluk_hiz_carpani", 1.0)
    )
    oyun["dogma_araligi"] = max(
        DOGMA_ARALIGI_MIN,
        DOGMA_ARALIGI_BASLANGIC - (oyun["dalga"] - 1) * DOGMA_ARALIGI_DALGA_AZALMA,
    )
    if oyun["dalga"] % BOSS_DALGA_ARALIGI == 0:
        oyun["boss_bekliyor"] = True
        oyun["dogacak_dusman"] = 0 if dalga == SON_DALGA and not oyun.get("sonsuz_mod") else max(3, dalga // 2)
    else:
        oyun["boss_bekliyor"] = False
        temel_adet = DALGA_BASLANGIC_DUSMAN + (dalga - 1) * DALGA_DUSMAN_ARTIS
        oyun["dogacak_dusman"] = int(round(temel_adet * oyun.get("zorluk_sayi_carpani", 1.0)))
    oyun["dogma_sayaci"] = 0.2
    oyun["dalga_yazi_sayaci"] = DALGA_YAZI_SURESI
    oyun["dalga_olayi"] = "yok"
    oyun["olay_sayaci"] = 0.0
    oyun["olay_duyuru_sayaci"] = 0.0
    oyun["olay_dogma_sayaci"] = 0.0
    if dalga >= 3 and random.random() < DALGA_OLAY_IHTIMALI:
        oyun["dalga_olayi"] = random.choice(["meteor", "karanlik", "cift_puan"])
        oyun["olay_sayaci"] = DALGA_OLAY_SURESI
        oyun["olay_duyuru_sayaci"] = 2.7
    if dalga == SON_DALGA and not oyun.get("sonsuz_mod"):
        oyun["dalga_olayi"] = "yok"
        oyun["olay_sayaci"] = 0.0


def boss_can_cubugu_ciz(ekran: pygame.Surface, font: pygame.font.Font,
                        dusmanlar: List[Dusman]) -> None:
    """Sahnede aktif bir Boss varsa alt kısımda büyük bir Boss can çubuğu gösterir."""
    aktif_boss = None
    for dusman in dusmanlar:
        if dusman.tur == "boss":
            aktif_boss = dusman
            break
    if aktif_boss is None:
        return

    cubuk_gen = 420
    cubuk_yuk = 16
    cubuk_x = EKRAN_GENISLIGI // 2 - cubuk_gen // 2
    cubuk_y = EKRAN_YUKSEKLIGI - 34

    etiket = font.render(
        "BOSS  " + str(aktif_boss.can) + "/" + str(aktif_boss.maks_can),
        True,
        NEON_TURUNCU,
    )
    ekran.blit(etiket, (EKRAN_GENISLIGI // 2 - etiket.get_width() // 2, cubuk_y - 22))

    pygame.draw.rect(ekran, (30, 15, 25), (cubuk_x, cubuk_y, cubuk_gen, cubuk_yuk), border_radius=5)
    oran = max(0.0, aktif_boss.can / float(aktif_boss.maks_can))
    dolu_gen = max(0, int(cubuk_gen * oran))
    if dolu_gen > 0:
        pygame.draw.rect(ekran, NEON_TURUNCU, (cubuk_x, cubuk_y, dolu_gen, cubuk_yuk), border_radius=5)
    pygame.draw.rect(ekran, BEYAZ, (cubuk_x, cubuk_y, cubuk_gen, cubuk_yuk), 2, border_radius=5)


def oyuncuya_hasar_uygula(oyun: Dict, parcaciklar: List[Parcacik],
                          sesler: SesYoneticisi) -> None:
    """Oyuncuya hasar verip var olan kombo, ekran efekti ve ses akışını uygular."""
    oyuncu: Oyuncu = oyun["oyuncu"]
    if oyuncu.hasar_al():
        oyun["kombo"] = 0
        oyun["kombo_sayaci"] = 0.0
        oyun["sarsinti_sayaci"] = SARSINTI_SURESI
        oyun["hasar_kizariklik_sayaci"] = HASAR_KIZARIKLIK_SURESI
        patlama_olustur(parcaciklar, oyuncu.x, oyuncu.y, NEON_CAMGOBEGI, 12)
        sesler.cal("hasar")


def patlama_olustur(parcaciklar: List[Parcacik], x: float, y: float,
                    renk: Tuple[int, int, int], adet: int = 24,
                    sok_dalgalari: Optional[List[SokDalgasi]] = None,
                    buyuk: bool = False) -> None:
    """Verilen noktada büyük ve belirgin patlama parçacıkları ve şok dalgası üretir."""
    hiz_aralik = (90.0, 340.0) if buyuk else (75.0, 270.0)
    yaricap_aralik = (5.0, 11.5) if buyuk else (4.0, 8.5)
    omur_aralik = (0.40, 0.78) if buyuk else (0.32, 0.62)

    for _ in range(adet):
        aci = random.uniform(0.0, math.tau)
        hiz = random.uniform(hiz_aralik[0], hiz_aralik[1])
        parcaciklar.append(
            Parcacik(
                x,
                y,
                math.cos(aci) * hiz,
                math.sin(aci) * hiz,
                random.choice([renk, NEON_TURUNCU, NEON_SARI, BEYAZ]),
                random.uniform(yaricap_aralik[0], yaricap_aralik[1]),
                random.uniform(omur_aralik[0], omur_aralik[1]),
            )
        )

    if sok_dalgalari is not None:
        maks_r = 125.0 if buyuk else 52.0
        sure = 0.45 if buyuk else 0.30
        sok_dalgalari.append(SokDalgasi(x, y, maks_r, renk, sure))


def ust_bilgi_ciz(ekran: pygame.Surface, font: pygame.font.Font,
                  kucuk_font: pygame.font.Font, gorseller: GorselHaznesi,
                  oyun: Dict, ses_yoneticisi: SesYoneticisi,
                  paket_font_aktif: bool = False) -> None:
    """Üst panelde can ikonları, puan, dalga, silah ilerleme çubuğu ve yüksek skoru çizer."""
    ekran.blit(gorseller.ust_serit, (0, 0))

    oyuncu: Oyuncu = oyun["oyuncu"]
    puan: int = oyun["puan"]
    seviye = silah_seviyesi_hesapla(puan)
    oran = silah_ilerleme_orani(puan)

    # Can simgeleri (paketten mini gemi ikonu veya kalp)
    for i in range(oyuncu.maks_can):
        kalp = gorseller.kalp_dolu if i < oyuncu.can else gorseller.kalp_bos
        ekran.blit(kalp, (14 + i * 26, 13))

    # Puan ve Dalga
    puan_yazi = font.render(yazi_uyumla("Puan: " + str(puan), paket_font_aktif), True, BEYAZ)
    dalga_yazi = font.render(yazi_uyumla("Dalga: " + str(oyun["dalga"]), paket_font_aktif), True, NEON_SARI)
    ekran.blit(puan_yazi, (165, 14))
    ekran.blit(dalga_yazi, (305, 14))

    # Silah seviyesi etiketi ve dolan neon çubuk
    silah_yazi = kucuk_font.render(yazi_uyumla("Silah Sv." + str(seviye), paket_font_aktif), True, NEON_CAMGOBEGI)
    ekran.blit(silah_yazi, (425, 15))

    cubuk_x = 532
    cubuk_y = 16
    cubuk_gen = 118
    cubuk_yuk = 14
    pygame.draw.rect(ekran, (25, 32, 58), (cubuk_x, cubuk_y, cubuk_gen, cubuk_yuk), border_radius=4)
    if oran > 0.0:
        dolu_gen = max(4, int(cubuk_gen * oran))
        cubuk_renk = NEON_YESIL if seviye == 3 else NEON_CAMGOBEGI
        pygame.draw.rect(ekran, cubuk_renk, (cubuk_x, cubuk_y, dolu_gen, cubuk_yuk), border_radius=4)
    pygame.draw.rect(ekran, NEON_CAMGOBEGI, (cubuk_x, cubuk_y, cubuk_gen, cubuk_yuk), 1, border_radius=4)

    # Yüksek skor (sağ tarafta)
    skor_yazi = font.render(
        yazi_uyumla("Yüksek Skor: " + str(oyun["yuksek_skor"]), paket_font_aktif),
        True,
        NEON_TURUNCU,
    )
    ekran.blit(skor_yazi, (EKRAN_GENISLIGI - skor_yazi.get_width() - 16, 14))

    # Ses durumu bilgisi (sağ üst panelin hemen altında)
    if not ses_yoneticisi.ses_mevcut:
        ses_metni = "Ses: Aygıt Yok"
        ses_renk = ACIK_GRI
    elif ses_yoneticisi.ses_acik:
        ses_metni = "Ses: Açık [M]"
        ses_renk = NEON_YESIL
    else:
        ses_metni = "Ses: Kapalı [M]"
        ses_renk = NEON_PEMBE
    ses_yazi = kucuk_font.render(yazi_uyumla(ses_metni, paket_font_aktif), True, ses_renk)
    ekran.blit(ses_yazi, (EKRAN_GENISLIGI - ses_yazi.get_width() - 14, 54))

    # Aktif güçlendirme sürelerini üst panelin hemen altında göster
    rozet_y = 52
    rozet_x = 14
    if oyuncu.atilma_bekleme <= 0.0:
        atilma_metni = "Atılma: Hazır [Shift]"
        atilma_renk = NEON_CAMGOBEGI
    else:
        atilma_metni = "Atılma: " + str(round(oyuncu.atilma_bekleme, 1)) + "sn"
        atilma_renk = ACIK_GRI
    atilma_yazi = kucuk_font.render(atilma_metni, True, atilma_renk)
    ekran.blit(atilma_yazi, (rozet_x, rozet_y))
    rozet_x += atilma_yazi.get_width() + 18

    if oyun["kombo"] > 0:
        carpan = kombo_carpani_hesapla(oyun["kombo"])
        kombo_metin = "Kombo: " + str(oyun["kombo"]) + " (" + str(carpan) + "x)"
        kombo_yazi = kucuk_font.render(kombo_metin, True, NEON_TURUNCU)
        ekran.blit(kombo_yazi, (rozet_x, rozet_y))
        kombo_oran = max(0.0, oyun["kombo_sayaci"] / KOMBO_SURESI)
        pygame.draw.rect(ekran, NEON_TURUNCU, (rozet_x, rozet_y + 19, int(kombo_yazi.get_width() * kombo_oran), 3))
        rozet_x += kombo_yazi.get_width() + 18

    if oyuncu.kalkan_sayaci > 0.0:
        metin = kucuk_font.render(
            yazi_uyumla("Kalkan: " + str(round(oyuncu.kalkan_sayaci, 1)) + "sn", paket_font_aktif),
            True,
            NEON_CAMGOBEGI,
        )
        ekran.blit(metin, (rozet_x, rozet_y))
        rozet_x += metin.get_width() + 18
    if oyuncu.hizli_ates_sayaci > 0.0:
        metin = kucuk_font.render(
            yazi_uyumla("Hızlı Ateş: " + str(round(oyuncu.hizli_ates_sayaci, 1)) + "sn", paket_font_aktif),
            True,
            NEON_SARI,
        )
        ekran.blit(metin, (rozet_x, rozet_y))

    ozel_x, ozel_y, ozel_gen, ozel_yuk = 710, 77, 230, 12
    ozel_oran = max(0.0, min(1.0, oyun.get("ozel_sarj", 0) / float(OZEL_SALDIRI_DOLDURMA)))
    ozel_renk = NEON_YESIL if ozel_oran >= 1.0 else NEON_MOR
    pygame.draw.rect(ekran, (25, 30, 52), (ozel_x, ozel_y, ozel_gen, ozel_yuk), border_radius=4)
    if ozel_oran > 0.0:
        pygame.draw.rect(ekran, ozel_renk, (ozel_x, ozel_y, int(ozel_gen * ozel_oran), ozel_yuk), border_radius=4)
    pygame.draw.rect(ekran, ozel_renk, (ozel_x, ozel_y, ozel_gen, ozel_yuk), 1, border_radius=4)
    ozel_yazi = kucuk_font.render("Özel saldırı: Sağ Tık", True, ozel_renk)
    ekran.blit(ozel_yazi, (ozel_x, ozel_y + 15))


def kart_secimi_ekrani_ciz(ekran: pygame.Surface, gorseller: GorselHaznesi,
                           buyuk_font: pygame.font.Font, orta_font: pygame.font.Font,
                           kucuk_font: pygame.font.Font, oyun: Dict) -> None:
    """Dalga sonunda çıkan 3 rastgele yükseltme kartını çizer."""
    ekran.blit(gorseller.koyu_perde, (0, 0))
    ortali_yazi_ciz(ekran, buyuk_font, "DALGA TAMAMLANDI!", NEON_YESIL, 110)
    ortali_yazi_ciz(ekran, orta_font, "Bir yükseltme kartı seç (1, 2, 3 veya Tıkla)", NEON_SARI, 165)

    kartlar = oyun["secim_kartlari"]
    mevcut_seviyeler: Dict[str, int] = oyun["kartlar"]
    kart_gen = 250
    kart_yuk = 270
    bosluk = 35
    toplam_gen = kart_gen * 3 + bosluk * 2
    bas_x = EKRAN_GENISLIGI // 2 - toplam_gen // 2
    bas_y = 215
    fare_pos = pygame.mouse.get_pos()

    kutular: List[pygame.Rect] = []
    for i, (kart_id, baslik, aciklama, renk) in enumerate(kartlar):
        kx = bas_x + i * (kart_gen + bosluk)
        kutu = pygame.Rect(kx, bas_y, kart_gen, kart_yuk)
        kutular.append(kutu)

        uzerinde = kutu.collidepoint(fare_pos)
        arka_renk = (24, 32, 64) if uzerinde else PANEL_ARKA_PLAN
        pygame.draw.rect(ekran, arka_renk, kutu, border_radius=12)
        cerceve_renk = NEON_SARI if kart_id in NADIR_KARTLAR else renk
        pygame.draw.rect(ekran, BEYAZ if uzerinde else cerceve_renk, kutu, 3 if uzerinde else 2, border_radius=12)

        num_yazi = orta_font.render("[" + str(i + 1) + "]", True, renk)
        ekran.blit(num_yazi, (kx + kart_gen // 2 - num_yazi.get_width() // 2, bas_y + 18))

        sv = mevcut_seviyeler.get(kart_id, 0)
        sv_metin = "Yeni Kart" if sv == 0 else ("Seviye " + str(sv) + " -> " + str(sv + 1))
        sv_yazi = kucuk_font.render(sv_metin, True, NEON_SARI if sv > 0 else ACIK_GRI)
        ekran.blit(sv_yazi, (kx + kart_gen // 2 - sv_yazi.get_width() // 2, bas_y + 62))
        if kart_id in NADIR_KARTLAR:
            nadir_yazi = kucuk_font.render("NADİR", True, NEON_SARI)
            ekran.blit(nadir_yazi, (kx + kart_gen // 2 - nadir_yazi.get_width() // 2, bas_y + 88))

        baslik_yazi = orta_font.render(baslik, True, BEYAZ)
        baslik_y = bas_y + (132 if kart_id in NADIR_KARTLAR else 115)
        ekran.blit(baslik_yazi, (kx + kart_gen // 2 - baslik_yazi.get_width() // 2, baslik_y))

        kelimeler = aciklama.split(" ")
        satir1 = " ".join(kelimeler[:len(kelimeler) // 2 + 1])
        satir2 = " ".join(kelimeler[len(kelimeler) // 2 + 1:])
        s1_yazi = kucuk_font.render(satir1, True, ACIK_GRI)
        aciklama_y = bas_y + (190 if kart_id in NADIR_KARTLAR else 175)
        ekran.blit(s1_yazi, (kx + kart_gen // 2 - s1_yazi.get_width() // 2, aciklama_y))
        if satir2:
            s2_yazi = kucuk_font.render(satir2, True, ACIK_GRI)
            ekran.blit(s2_yazi, (kx + kart_gen // 2 - s2_yazi.get_width() // 2, aciklama_y + 27))

    oyun["kart_kutulari"] = kutular


def duraklatma_ekrani_ciz(ekran: pygame.Surface, gorseller: GorselHaznesi,
                          buyuk_font: pygame.font.Font, orta_font: pygame.font.Font,
                          paket_font_aktif: bool = False) -> List[pygame.Rect]:
    """Duraklatma menüsünü çizer ve fareyle tıklanabilir seçenekleri döndürür."""
    ekran.blit(gorseller.koyu_perde, (0, 0))
    panel = pygame.Rect(EKRAN_GENISLIGI // 2 - 280, 125, 560, 390)
    pygame.draw.rect(ekran, PANEL_ARKA_PLAN, panel, border_radius=12)
    pygame.draw.rect(ekran, NEON_CAMGOBEGI, panel, 2, border_radius=12)
    ortali_yazi_ciz(ekran, buyuk_font, "DURAKLATILDI", NEON_CAMGOBEGI, 185, paket_font_aktif)
    secenekler = [("Devam", "devam"), ("Yeniden Başla", "yeniden"),
                  ("Ana Menü", "menu"), ("Çıkış", "cikis")]
    kutular = []
    fare = pygame.mouse.get_pos()
    for i, (etiket, _) in enumerate(secenekler):
        kutu = pygame.Rect(EKRAN_GENISLIGI // 2 - 190, 225 + i * 62, 380, 48)
        kutular.append(kutu)
        uzerinde = kutu.collidepoint(fare)
        pygame.draw.rect(ekran, (30, 45, 78) if uzerinde else (18, 25, 48), kutu, border_radius=8)
        pygame.draw.rect(ekran, NEON_CAMGOBEGI if uzerinde else KOYU_GRI, kutu, 2, border_radius=8)
        yazi = orta_font.render(yazi_uyumla(etiket, paket_font_aktif), True, BEYAZ)
        ekran.blit(yazi, yazi.get_rect(center=kutu.center))
    return kutular


def fare_koordinatini_cevir(fare: Tuple[int, int], pencere_boyutu: Tuple[int, int]) -> Tuple[int, int]:
    """Pencere koordinatını 960x640 oyun yüzeyine, kenar boşluklarını hesaba katarak çevirir."""
    pw, ph = pencere_boyutu
    oran = min(pw / float(EKRAN_GENISLIGI), ph / float(EKRAN_YUKSEKLIGI))
    ciz_gen = max(1, int(EKRAN_GENISLIGI * oran))
    ciz_yuk = max(1, int(EKRAN_YUKSEKLIGI * oran))
    sol = (pw - ciz_gen) // 2
    ust = (ph - ciz_yuk) // 2
    return (int((fare[0] - sol) / oran), int((fare[1] - ust) / oran))


def oyun_yuzeyini_pencereye_ciz(pencere: pygame.Surface, oyun_yuzeyi: pygame.Surface) -> None:
    """Sabit oyun yüzeyini pencereye orantılı ölçekleyip siyah kenar boşlukları bırakır."""
    pw, ph = pencere.get_size()
    oran = min(pw / float(EKRAN_GENISLIGI), ph / float(EKRAN_YUKSEKLIGI))
    boyut = (max(1, int(EKRAN_GENISLIGI * oran)), max(1, int(EKRAN_YUKSEKLIGI * oran)))
    pencere.fill((0, 0, 0))
    olcekli = pygame.transform.smoothscale(oyun_yuzeyi, boyut)
    pencere.blit(olcekli, ((pw - boyut[0]) // 2, (ph - boyut[1]) // 2))


def baslangic_menusu_ciz(ekran: pygame.Surface, yildizlar: YildizAlani,
                         meteorlar: MeteorAlani, gorseller: GorselHaznesi,
                         buyuk_font: pygame.font.Font, orta_font: pygame.font.Font,
                         kucuk_font: pygame.font.Font, yuksek_skor: int,
                         paket_font_aktif: bool = False, skorlar: Optional[List[Dict]] = None) -> None:
    """Karanlık uzay ve neon temalı başlangıç menüsünü çizer."""
    yildizlar.ciz(ekran, gorseller.arka_plan)
    meteorlar.ciz(ekran)

    # Neon çerçeveli merkez panel
    panel = pygame.Rect(EKRAN_GENISLIGI // 2 - 330, 120, 660, 420)
    pygame.draw.rect(ekran, PANEL_ARKA_PLAN, panel, border_radius=12)
    pygame.draw.rect(ekran, NEON_CAMGOBEGI, panel, 2, border_radius=12)

    ortali_yazi_ciz(ekran, buyuk_font, "SON DALGA", NEON_CAMGOBEGI, 190, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "Başlamak için ENTER", NEON_SARI, 255, paket_font_aktif)
    ortali_yazi_ciz(ekran, kucuk_font, "Yüksek Skor: " + str(yuksek_skor), NEON_TURUNCU, 300, paket_font_aktif)
    ortali_yazi_ciz(ekran, kucuk_font, "EN İYİ 5", NEON_CAMGOBEGI, 338, paket_font_aktif)
    for i, kayit in enumerate((skorlar or [])[:5]):
        metin = str(i + 1) + ". " + str(kayit.get("isim", "Pilot")) + "  " + str(kayit.get("puan", 0))
        ortali_yazi_ciz(ekran, kucuk_font, metin, ACIK_GRI, 352 + i * 17, paket_font_aktif)
    ortali_yazi_ciz(ekran, kucuk_font, "Hareket: WASD/Ok  |  Atılma: Shift  |  Özel Saldırı: Sağ Tık", ACIK_GRI, 455, paket_font_aktif)
    ortali_yazi_ciz(ekran, kucuk_font, "Ateş: Sol Tık/Boşluk  |  P: Duraklat  |  F11: Tam Ekran", ACIK_GRI, 483, paket_font_aktif)
    ortali_yazi_ciz(ekran, kucuk_font, "M: Ses", ACIK_GRI, 511, paket_font_aktif)


def secim_ekrani_ciz(ekran: pygame.Surface, yildizlar: YildizAlani,
                     gorseller: GorselHaznesi, buyuk_font: pygame.font.Font,
                     orta_font: pygame.font.Font, kucuk_font: pygame.font.Font,
                     durum: str, secili: int) -> List[pygame.Rect]:
    """Gemi veya zorluk seçimini üç tıklanabilir kartla gösterir."""
    yildizlar.ciz(ekran, gorseller.arka_plan)
    if durum == "gemi_secimi":
        baslik = "GEMİNİ SEÇ"
        secenekler = [
            ("Dengeli", "Normal hız ve can"),
            ("Hızlı", "Daha hızlı, 4 can"),
            ("Güçlü", "Yavaş, 7 can ve güçlü atış"),
        ]
    else:
        baslik = "ZORLUK SEÇ"
        secenekler = [
            ("Kolay", "Daha az ve yavaş düşman"),
            ("Normal", "Standart yoğunluk"),
            ("Zor", "Daha çok ve hızlı düşman"),
        ]
    ortali_yazi_ciz(ekran, buyuk_font, baslik, NEON_CAMGOBEGI, 175)
    kutular = []
    fare = pygame.mouse.get_pos()
    for i, (ad, aciklama) in enumerate(secenekler):
        kutu = pygame.Rect(75 + i * 275, 250, 250, 190)
        kutular.append(kutu)
        secili_mi = (i == secili) or kutu.collidepoint(fare)
        renk = NEON_SARI if secili_mi else NEON_MAVI
        pygame.draw.rect(ekran, PANEL_ARKA_PLAN, kutu, border_radius=12)
        pygame.draw.rect(ekran, renk, kutu, 3 if secili_mi else 2, border_radius=12)
        ad_yazi = orta_font.render("[" + str(i + 1) + "] " + ad, True, renk)
        aciklama_yazi = kucuk_font.render(aciklama, True, ACIK_GRI)
        ekran.blit(ad_yazi, ad_yazi.get_rect(center=(kutu.centerx, 315)))
        ekran.blit(aciklama_yazi, aciklama_yazi.get_rect(center=(kutu.centerx, 365)))
    ortali_yazi_ciz(ekran, orta_font, "A/D veya 1-3 seç  |  ENTER ile devam", NEON_SARI, 500)
    return kutular


def oyun_bitti_ekrani_ciz(ekran: pygame.Surface, gorseller: GorselHaznesi,
                          buyuk_font: pygame.font.Font, orta_font: pygame.font.Font,
                          oyun: Dict, paket_font_aktif: bool = False) -> None:
    """Neon temalı Oyun Bitti ekranını çizer."""
    ekran.blit(gorseller.koyu_perde, (0, 0))

    panel = pygame.Rect(EKRAN_GENISLIGI // 2 - 310, 150, 620, 340)
    pygame.draw.rect(ekran, PANEL_ARKA_PLAN, panel, border_radius=12)
    pygame.draw.rect(ekran, NEON_KIRMIZI, panel, 2, border_radius=12)

    ortali_yazi_ciz(ekran, buyuk_font, "Oyun Bitti", NEON_KIRMIZI, 210, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "Puan: " + str(oyun["puan"]), BEYAZ, 285, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "Yüksek Skor: " + str(oyun["yuksek_skor"]), NEON_TURUNCU, 330, paket_font_aktif)

    if oyun["yeni_rekor"]:
        ortali_yazi_ciz(ekran, orta_font, "Yeni Yüksek Skor!", NEON_YESIL, 375, paket_font_aktif)

    basarim_metin = ", ".join(oyun.get("basarimlar", [])[-2:]) or "Henüz başarım yok"
    ortali_yazi_ciz(ekran, orta_font, "Başarımlar: " + basarim_metin, NEON_YESIL, 400, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "R ile yeniden başla", NEON_SARI, 450, paket_font_aktif)


def kazandin_ekrani_ciz(ekran: pygame.Surface, gorseller: GorselHaznesi,
                        buyuk_font: pygame.font.Font, orta_font: pygame.font.Font,
                        oyun: Dict, paket_font_aktif: bool = False) -> None:
    """Final boss yenilince sonsuz moda devam etme seçeneğini gösterir."""
    ekran.blit(gorseller.koyu_perde, (0, 0))
    ortali_yazi_ciz(ekran, buyuk_font, "KAZANDIN!", NEON_YESIL, 205, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "20. dalga final bossunu yendin", BEYAZ, 290, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "Puan: " + str(oyun["puan"]), NEON_SARI, 335, paket_font_aktif)
    basarim_metin = ", ".join(oyun.get("basarimlar", [])[-2:]) or "Başarım: Son Dalga"
    ortali_yazi_ciz(ekran, orta_font, basarim_metin, NEON_YESIL, 375, paket_font_aktif)
    ortali_yazi_ciz(ekran, orta_font, "ENTER: Sonsuz moda devam  |  R: Baştan başla", NEON_CAMGOBEGI, 420, paket_font_aktif)


# ==============================================================================
# ANA OYUN DÖNGÜSÜ
# ==============================================================================

def main() -> None:
    """Pygame'i başlatır ve oyunun ana döngüsünü yönetir."""
    # Ses sistemini düşük gecikmeli ayarla; ses aygıtı yoksa hata vermeden devam et
    try:
        pygame.mixer.pre_init(22050, -16, 1, 512)
    except pygame.error:
        pass

    pygame.init()
    if pygame.mixer.get_init() is None:
        try:
            pygame.mixer.init(22050, -16, 1, 512)
        except pygame.error:
            pass

    pencere = pygame.display.set_mode((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.RESIZABLE)
    ekran = pygame.Surface((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI))
    pygame.display.set_caption(OYUN_BASLIGI)
    saat = pygame.time.Clock()

    buyuk_font, paket_font_aktif = font_yukle(46)
    orta_font, _ = font_yukle(22)
    kucuk_font, _ = font_yukle(15)
    mini_font, _ = font_yukle(13)

    gorseller = GorselHaznesi()
    yildizlar = YildizAlani(YILDIZ_SAYISI)
    meteorlar = MeteorAlani(DEKORATIF_METEOR_SAYISI, gorseller.meteor_gorselleri)
    sesler = SesYoneticisi()

    yuksek_skor = yuksek_skor_oku()
    durum = "baslangic"
    oyun = yeni_oyun_olustur(yuksek_skor)
    gemi_secim = 0
    zorluk_secim = 1
    secim_kutulari: List[pygame.Rect] = []
    skor_kayitlari = kayitlari_oku()["skorlar"]
    gemi_adlari = ["dengeli", "hizli", "guclu"]
    zorluk_adlari = ["Kolay", "Normal", "Zor"]
    duraklatma_kutulari: List[pygame.Rect] = []
    tam_ekran = False

    calisiyor = True
    while calisiyor:
        dt = min(saat.tick(FPS) / 1000.0, 0.05)

        # ----------------------------------------------------------------------
        # 1. OLAYLARI AL
        # ----------------------------------------------------------------------
        ates_tiklandi = False
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False

            elif olay.type == getattr(pygame, "WINDOWFOCUSLOST", -999):
                if durum == "oyun":
                    durum = "duraklatildi"

            elif olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_F11:
                    tam_ekran = not tam_ekran
                    if tam_ekran:
                        pencere = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        pencere = pygame.display.set_mode((EKRAN_GENISLIGI, EKRAN_YUKSEKLIGI), pygame.RESIZABLE)
                elif olay.key == pygame.K_ESCAPE:
                    if durum == "oyun":
                        durum = "duraklatildi"
                    elif durum == "duraklatildi":
                        durum = "oyun"
                elif olay.key == pygame.K_m:
                    sesler.ses_ac_kapa()
                elif durum == "baslangic" and olay.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    durum = "gemi_secimi"
                    gemi_secim = 0
                elif durum == "gemi_secimi" and olay.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                    yon = -1 if olay.key in (pygame.K_LEFT, pygame.K_a) else 1
                    gemi_secim = (gemi_secim + yon) % 3
                elif durum == "gemi_secimi" and olay.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    gemi_secim = olay.key - pygame.K_1
                    durum = "zorluk_secimi"
                    zorluk_secim = 1
                elif durum == "gemi_secimi" and olay.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    durum = "zorluk_secimi"
                    zorluk_secim = 1
                elif durum == "zorluk_secimi" and olay.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                    yon = -1 if olay.key in (pygame.K_LEFT, pygame.K_a) else 1
                    zorluk_secim = (zorluk_secim + yon) % 3
                elif durum == "zorluk_secimi" and olay.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    zorluk_secim = olay.key - pygame.K_1
                    oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                    durum = "oyun"
                elif durum == "zorluk_secimi" and olay.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                    durum = "oyun"
                elif durum == "oyun_bitti" and olay.key == pygame.K_r:
                    oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                    durum = "oyun"
                elif durum == "kazandin" and olay.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    oyun["sonsuz_mod"] = True
                    sonraki_dalgayi_baslat(oyun)
                    durum = "oyun"
                elif durum == "kazandin" and olay.key == pygame.K_r:
                    oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                    durum = "oyun"
                elif durum == "oyun" and olay.key == pygame.K_p:
                    durum = "duraklatildi"
                elif durum == "duraklatildi" and olay.key == pygame.K_p:
                    durum = "oyun"
                elif durum == "duraklatildi" and olay.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    if olay.key == pygame.K_1:
                        durum = "oyun"
                    elif olay.key == pygame.K_2:
                        oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                        durum = "oyun"
                    elif olay.key == pygame.K_3:
                        oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                        durum = "baslangic"
                    else:
                        calisiyor = False
                elif durum == "oyun" and olay.key == pygame.K_SPACE:
                    ates_tiklandi = True
                elif durum == "oyun" and olay.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    if oyun["oyuncu"].atilma_baslat(pygame.key.get_pressed()):
                        sesler.cal("guc")
                elif durum == "kart_secimi" and olay.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    secim_indeks = olay.key - pygame.K_1
                    if secim_indeks < len(oyun["secim_kartlari"]):
                        kart_id = oyun["secim_kartlari"][secim_indeks][0]
                        kart_uygula(oyun, kart_id)
                        sonraki_dalgayi_baslat(oyun)
                        sesler.cal("dalga")
                        durum = "oyun"

            elif olay.type == pygame.MOUSEBUTTONDOWN:
                fare_oyun = fare_koordinatini_cevir(olay.pos, pencere.get_size())
                if durum == "gemi_secimi" and olay.button == 1:
                    for i, kutu in enumerate(secim_kutulari):
                        if kutu.collidepoint(fare_oyun):
                            gemi_secim = i
                            durum = "zorluk_secimi"
                            zorluk_secim = 1
                            break
                elif durum == "zorluk_secimi" and olay.button == 1:
                    for i, kutu in enumerate(secim_kutulari):
                        if kutu.collidepoint(fare_oyun):
                            zorluk_secim = i
                            oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                            durum = "oyun"
                            break
                elif durum == "oyun" and olay.button == 1:
                    ates_tiklandi = True
                elif durum == "oyun" and olay.button == 3:
                    if oyun.get("ozel_sarj", 0) >= OZEL_SALDIRI_DOLDURMA:
                        oyun["ozel_saldiri_tetiklendi"] = True
                elif durum == "kart_secimi":
                    for i, kutu in enumerate(oyun["kart_kutulari"]):
                        if kutu.collidepoint(fare_oyun) and i < len(oyun["secim_kartlari"]):
                            kart_id = oyun["secim_kartlari"][i][0]
                            kart_uygula(oyun, kart_id)
                            sonraki_dalgayi_baslat(oyun)
                            sesler.cal("dalga")
                            durum = "oyun"
                            break
                elif durum == "duraklatildi":
                    for i, kutu in enumerate(duraklatma_kutulari):
                        if kutu.collidepoint(fare_oyun):
                            if i == 0:
                                durum = "oyun"
                            elif i == 1:
                                oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                                durum = "oyun"
                            elif i == 2:
                                oyun = yeni_oyun_olustur(yuksek_skor, gemi_adlari[gemi_secim], zorluk_adlari[zorluk_secim])
                                durum = "baslangic"
                            else:
                                calisiyor = False
                            break

        pygame.event.set_grab(durum == "oyun")

        # ----------------------------------------------------------------------
        # 2. GÜNCELLE
        # ----------------------------------------------------------------------
        if durum not in ("duraklatildi", "kart_secimi"):
            yildizlar.guncelle(dt)
            meteorlar.guncelle(dt)

        if durum == "oyun":
            tuslar = pygame.key.get_pressed()
            fare_tuslari = pygame.mouse.get_pressed()
            fare_konumu = fare_koordinatini_cevir(pygame.mouse.get_pos(), pencere.get_size())

            oyuncu: Oyuncu = oyun["oyuncu"]
            mermiler: List[Mermi] = oyun["mermiler"]
            dusmanlar: List[Dusman] = oyun["dusmanlar"]
            guclendirmeler: List[GucTakviyesi] = oyun["guclendirmeler"]
            parcaciklar: List[Parcacik] = oyun["parcaciklar"]
            sok_dalgalari: List[SokDalgasi] = oyun["sok_dalgalari"]
            ucan_yazilar: List[UcanYazi] = oyun["ucan_yazilar"]

            top_sayisi = kalkan_toplari_sayisi(oyun)
            oyuncu.guncelle(dt, tuslar, fare_konumu, parcaciklar, top_sayisi)

            if ates_tiklandi or tuslar[pygame.K_SPACE] or fare_tuslari[0]:
                seviye = silah_seviyesi_hesapla(oyun["puan"])
                yeni_mermiler = oyuncu.ates_et(seviye, oyun["kartlar"])
                if yeni_mermiler:
                    mermiler.extend(yeni_mermiler)
                    sesler.cal("ates")

            for mermi in mermiler:
                mermi.guncelle(dt, dusmanlar)
            mermiler = [m for m in mermiler if not m.ekran_disinda_mi()]

            if oyun["dalga_yazi_sayaci"] > 0.0:
                oyun["dalga_yazi_sayaci"] = max(0.0, oyun["dalga_yazi_sayaci"] - dt)
            else:
                if oyun["boss_bekliyor"]:
                    dusmanlar.append(
                        Dusman.rastgele_kenardan_olustur(
                            oyun["dusman_hizi"], tur="boss", dalga=oyun["dalga"]
                        )
                    )
                    oyun["boss_adi_sayaci"] = 2.8
                    oyun["boss_bekliyor"] = False
                elif oyun["dogacak_dusman"] > 0:
                    oyun["dogma_sayaci"] -= dt
                    if oyun["dogma_sayaci"] <= 0.0:
                        tur = rastgele_dusman_turu_sec(oyun["dalga"])
                        dusmanlar.append(
                            Dusman.rastgele_kenardan_olustur(
                                oyun["dusman_hizi"], tur=tur, dalga=oyun["dalga"]
                            )
                        )
                        oyun["dogacak_dusman"] -= 1
                        oyun["dogma_sayaci"] = oyun["dogma_araligi"]

            patlayan_kamikaze_indeksleri: List[int] = []
            yavaslat_sv = oyun["kartlar"].get("yavaslat", 0)
            for dusman_indeks, dusman in enumerate(list(dusmanlar)):
                patladi = dusman.guncelle(dt, oyuncu.x, oyuncu.y, yavaslat_sv)
                if patladi:
                    patlayan_kamikaze_indeksleri.append(dusman_indeks)
                    if daireler_carpisiyor_mu(oyuncu.x, oyuncu.y, KAMIKAZE_PATLAMA_MESAFE,
                                              dusman.x, dusman.y, 0.0):
                        oyuncuya_hasar_uygula(oyun, parcaciklar, sesler)
                    patlama_olustur(parcaciklar, dusman.x, dusman.y, NEON_TURUNCU, 26)
                    oyun["sok_dalgalari"].append(
                        SokDalgasi(dusman.x, dusman.y, KAMIKAZE_PATLAMA_MESAFE, NEON_KIRMIZI, 0.35)
                    )

                if dusman.tur == "boss":
                    if dusman.boss_adi and oyun["boss_adi_sayaci"] > 0.0:
                        oyun["boss_adi_sayaci"] = max(0.0, oyun["boss_adi_sayaci"] - dt)
                    if dusman.boss_tipi == "fan":
                        dusman.saldiri_sayaci -= dt
                        if dusman.saldiri_sayaci <= 0.0:
                            aci_merkez = math.atan2(oyuncu.y - dusman.y, oyuncu.x - dusman.x)
                            for adim in range(-2, 3):
                                aci = aci_merkez + adim * 0.22
                                oyun["dusman_mermileri"].append({
                                    "x": dusman.x, "y": dusman.y,
                                    "vx": math.cos(aci) * BOSS_MERMI_HIZI,
                                    "vy": math.sin(aci) * BOSS_MERMI_HIZI,
                                })
                            dusman.saldiri_sayaci = BOSS_FAN_ARALIGI
                    elif dusman.boss_tipi == "cagirici":
                        dusman.saldiri_sayaci -= dt
                        if dusman.saldiri_sayaci <= 0.0:
                            boss_ekibi = sum(1 for aday in dusmanlar if aday is not dusman and aday.tur != "boss")
                            for _ in range(min(2, max(0, 8 - boss_ekibi))):
                                cagri = Dusman(
                                    dusman.x + random.uniform(-55.0, 55.0),
                                    dusman.y + random.uniform(-55.0, 55.0),
                                    oyun["dusman_hizi"], tur="hizli", dalga=oyun["dalga"],
                                )
                                dusmanlar.append(cagri)
                            dusman.saldiri_sayaci = BOSS_CAGIRMA_ARALIGI

                elif dusman.tur == "iyilestirici":
                    if dusman.iyilestirme_sayaci <= 0.0:
                        adaylar = [
                            aday for aday in dusmanlar
                            if aday is not dusman and aday.can < aday.maks_can
                            and math.hypot(aday.x - dusman.x, aday.y - dusman.y) <= IYILESTIRICI_MESAFE
                        ]
                        if adaylar:
                            hedef = min(adaylar, key=lambda aday: math.hypot(aday.x - dusman.x, aday.y - dusman.y))
                            iyilesen = hedef.iyilestir(1)
                            if iyilesen:
                                ucan_yazilar.append(UcanYazi(hedef.x, hedef.y, "+1", NEON_YESIL))
                                patlama_olustur(parcaciklar, hedef.x, hedef.y, NEON_YESIL, 5)
                        dusman.iyilestirme_sayaci = IYILESTIRICI_ARALIGI

            if oyun["dalga_olayi"] != "yok" and oyun["olay_sayaci"] > 0.0:
                oyun["olay_sayaci"] = max(0.0, oyun["olay_sayaci"] - dt)
                oyun["olay_duyuru_sayaci"] = max(0.0, oyun["olay_duyuru_sayaci"] - dt)
                if oyun["dalga_olayi"] == "meteor":
                    oyun["olay_dogma_sayaci"] -= dt
                    if oyun["olay_dogma_sayaci"] <= 0.0:
                        oyun["meteorlar"].append({
                            "x": random.uniform(25.0, EKRAN_GENISLIGI - 25.0),
                            "y": -25.0, "hiz": random.uniform(260.0, 430.0),
                            "r": random.randint(10, 19),
                        })
                        oyun["olay_dogma_sayaci"] = 0.38
                kalan_meteorlar = []
                for meteor in oyun["meteorlar"]:
                    meteor["y"] += meteor["hiz"] * dt
                    if daireler_carpisiyor_mu(oyuncu.x, oyuncu.y, oyuncu.yaricap,
                                              meteor["x"], meteor["y"], meteor["r"]):
                        oyuncuya_hasar_uygula(oyun, parcaciklar, sesler)
                        patlama_olustur(parcaciklar, meteor["x"], meteor["y"], NEON_TURUNCU, 12)
                    elif meteor["y"] < EKRAN_YUKSEKLIGI + 25:
                        kalan_meteorlar.append(meteor)
                oyun["meteorlar"] = kalan_meteorlar
            elif oyun["olay_sayaci"] <= 0.0:
                oyun["dalga_olayi"] = "yok"
                oyun["meteorlar"] = []

            drone_sv = oyun["kartlar"].get("drone", 0)
            if drone_sv > 0 and dusmanlar:
                oyun["drone_sayaci"] -= dt
                if oyun["drone_sayaci"] <= 0.0:
                    hedef = min(dusmanlar, key=lambda d: math.hypot(d.x - oyuncu.x, d.y - oyuncu.y))
                    drone_adedi = min(3, drone_sv)
                    for i in range(drone_adedi):
                        drone_aci = math.atan2(hedef.y - oyuncu.y, hedef.x - oyuncu.x)
                        drone_aci += (i - (drone_adedi - 1) / 2.0) * 0.12
                        drone_x = oyuncu.x + math.cos(drone_aci + math.pi / 2.0) * 20.0
                        drone_y = oyuncu.y + math.sin(drone_aci + math.pi / 2.0) * 20.0
                        mermiler.append(Mermi(drone_x, drone_y, drone_aci, hasar=1 + drone_sv // 3))
                    oyun["drone_sayaci"] = max(0.28, KART_DRONE_ATIS_ARALIGI / min(3, drone_sv))

            ozel_olen_indeksler: List[int] = []
            if oyun.get("ozel_saldiri_tetiklendi"):
                oyun["ozel_saldiri_tetiklendi"] = False
                oyun["ozel_sarj"] = 0
                sok_dalgalari.append(SokDalgasi(oyuncu.x, oyuncu.y, 700.0, NEON_CAMGOBEGI, 0.55))
                patlama_olustur(parcaciklar, oyuncu.x, oyuncu.y, NEON_CAMGOBEGI, 42)
                for i, dusman in enumerate(dusmanlar):
                    darbe_adedi = OZEL_SALDIRI_BOSS_HASAR if dusman.tur == "boss" else OZEL_SALDIRI_HASAR
                    oldu = False
                    for _ in range(darbe_adedi):
                        if dusman.hasar_al():
                            oldu = True
                            break
                    if oldu:
                        ozel_olen_indeksler.append(i)

            kalan_dusman_mermileri = []
            for mermi in oyun["dusman_mermileri"]:
                mermi["x"] += mermi["vx"] * dt
                mermi["y"] += mermi["vy"] * dt
                if daireler_carpisiyor_mu(oyuncu.x, oyuncu.y, oyuncu.yaricap,
                                          mermi["x"], mermi["y"], BOSS_MERMI_YARICAP):
                    if oyuncu.kalkan_sayaci <= 0.0:
                        oyuncuya_hasar_uygula(oyun, parcaciklar, sesler)
                elif (-30 <= mermi["x"] <= EKRAN_GENISLIGI + 30
                      and -30 <= mermi["y"] <= EKRAN_YUKSEKLIGI + 30):
                    kalan_dusman_mermileri.append(mermi)
            oyun["dusman_mermileri"] = kalan_dusman_mermileri

            # Kombo süresini güncelle (3 saniye vuruş yapılmazsa sıfırla)
            if oyun["kombo"] > 0:
                oyun["kombo_sayaci"] -= dt
                if oyun["kombo_sayaci"] <= 0.0:
                    oyun["kombo"] = 0
                    oyun["kombo_sayaci"] = 0.0

            # Mermi - Düşman çarpışmaları (delme, patlayan mermi ve kombo dahil)
            kalan_mermiler: List[Mermi] = []
            olen_indeksler: List[int] = list(patlayan_kamikaze_indeksleri) + ozel_olen_indeksler
            for mermi in mermiler:
                mermi_sil = False
                for i, dusman in enumerate(dusmanlar):
                    if i in olen_indeksler or id(dusman) in mermi.vurulan_idler:
                        continue
                    if daireler_carpisiyor_mu(mermi.x, mermi.y, mermi.yaricap,
                                              dusman.x, dusman.y, dusman.yaricap):
                        mermi.vurulan_idler.append(id(dusman))
                        oyun["kombo"] += 1
                        oyun["kombo_sayaci"] = KOMBO_SURESI
                        oyun["en_yuksek_kombo"] = max(oyun["en_yuksek_kombo"], oyun["kombo"])

                        if mermi.patlama_yaricap > 0.0:
                            patlama_olustur(parcaciklar, mermi.x, mermi.y, NEON_TURUNCU, 10)
                            for j, diger in enumerate(dusmanlar):
                                if j != i and j not in olen_indeksler:
                                    if daireler_carpisiyor_mu(mermi.x, mermi.y, mermi.patlama_yaricap,
                                                              diger.x, diger.y, diger.yaricap):
                                        if diger.hasar_al():
                                            olen_indeksler.append(j)

                        mermi_hasar = mermi.hasar
                        kritik_sv = oyun["kartlar"].get("kritik", 0)
                        kritik_mi = random.random() < min(0.75, KART_KRITIK_IHTIMAL * kritik_sv)
                        if kritik_mi:
                            mermi_hasar += 1
                            ucan_yazilar.append(UcanYazi(mermi.x, mermi.y, "KRİTİK!", NEON_SARI))
                        hedef_oldu = False
                        for _ in range(mermi_hasar):
                            if dusman.hasar_al():
                                hedef_oldu = True
                                break
                        if hedef_oldu:
                            olen_indeksler.append(i)
                        else:
                            patlama_olustur(parcaciklar, mermi.x, mermi.y, dusman.renk, 4)
                            sesler.cal("vurus")

                        zincir_sv = oyun["kartlar"].get("zincir_yildirim", 0)
                        zincir_hedefler = []
                        onceki = dusman
                        for _ in range(zincir_sv * KART_ZINCIR_HEDEF):
                            adaylar = [
                                (j, aday) for j, aday in enumerate(dusmanlar)
                                if j != i and j not in olen_indeksler and j not in zincir_hedefler
                                and math.hypot(aday.x - onceki.x, aday.y - onceki.y) <= 190.0
                            ]
                            if not adaylar:
                                break
                            zincir_indeks, zincir_hedef = min(
                                adaylar, key=lambda es: math.hypot(es[1].x - onceki.x, es[1].y - onceki.y)
                            )
                            zincir_hedefler.append(zincir_indeks)
                            patlama_olustur(parcaciklar, onceki.x, onceki.y, NEON_CAMGOBEGI, 5)
                            if zincir_hedef.hasar_al():
                                olen_indeksler.append(zincir_indeks)
                            onceki = zincir_hedef

                        if mermi.kalan_delme > 0:
                            mermi.kalan_delme -= 1
                        else:
                            mermi_sil = True
                            break
                if not mermi_sil:
                    kalan_mermiler.append(mermi)
            oyun["mermiler"] = kalan_mermiler

            # Kalkan topları ile düşman çarpışmaları
            if top_sayisi > 0:
                for tx, ty in oyuncu.kalkan_toplari_konumlari(top_sayisi):
                    for i, dusman in enumerate(dusmanlar):
                        if i not in olen_indeksler and daireler_carpisiyor_mu(
                            tx, ty, KALKAN_TOPU_YARICAP, dusman.x, dusman.y, dusman.yaricap
                        ):
                            if dusman.hasar_al():
                                olen_indeksler.append(i)
                            else:
                                patlama_olustur(parcaciklar, tx, ty, NEON_MOR, 4)
                            if dusman.tur != "boss":
                                fx = dusman.x - oyuncu.x
                                fy = dusman.y - oyuncu.y
                                ms = max(1.0, math.hypot(fx, fy))
                                dusman.x += (fx / ms) * 28.0
                                dusman.y += (fy / ms) * 28.0

            # Ölen düşmanları işle
            carpan = kombo_carpani_hesapla(oyun["kombo"])
            for i in sorted(set(olen_indeksler), reverse=True):
                dusman = dusmanlar.pop(i)
                olay_carpani = 2 if oyun.get("dalga_olayi") == "cift_puan" else 1
                kazanilan = dusman.puan * carpan * olay_carpani
                oyun["puan"] += kazanilan
                ozel_puan = OZEL_SALDIRI_BOSS_PUAN if dusman.tur == "boss" else OZEL_SALDIRI_NORMAL_PUAN
                oyun["ozel_sarj"] = min(OZEL_SALDIRI_DOLDURMA, oyun.get("ozel_sarj", 0) + ozel_puan)
                boss_mu = (dusman.tur == "boss")
                patlama_adet = 64 if boss_mu else 24
                patlama_olustur(
                    parcaciklar,
                    dusman.x,
                    dusman.y,
                    dusman.renk,
                    patlama_adet,
                    sok_dalgalari=sok_dalgalari,
                    buyuk=boss_mu,
                )
                ucan_yazilar.append(UcanYazi(dusman.x, dusman.y, "+" + str(kazanilan)))
                sesler.cal("patlama")

                if oyun["puan"] > yuksek_skor:
                    yuksek_skor = oyun["puan"]
                    oyun["yuksek_skor"] = yuksek_skor
                    oyun["yeni_rekor"] = True

                if boss_mu and oyun["dalga"] == SON_DALGA and not oyun.get("sonsuz_mod"):
                    oyun["kazandi"] = True

                dusme_sansi = 1.0 if boss_mu else GUC_DUSME_OLASILIGI * oyun.get("guc_dusme_carpani", 1.0)
                if random.random() < dusme_sansi:
                    guc_turu = random.choice(["can", "kalkan", "hizli_ates"])
                    guclendirmeler.append(GucTakviyesi(dusman.x, dusman.y, guc_turu))

            # Güçlendirmeleri güncelle (Mıknatıs kartı varsa uzaktan çek)
            miknatis_sv = oyun["kartlar"].get("miknatis", 0)
            miknatis_r = KART_MIKNATIS_MESAFE * miknatis_sv
            kalan_gucler: List[GucTakviyesi] = []
            for guc in guclendirmeler:
                guc.guncelle(dt)
                if miknatis_sv > 0:
                    fx = oyuncu.x - guc.x
                    fy = oyuncu.y - guc.y
                    mes = math.hypot(fx, fy)
                    if 1.0 < mes <= miknatis_r:
                        guc.x += (fx / mes) * 240.0 * dt
                        guc.y += (fy / mes) * 240.0 * dt
                if daireler_carpisiyor_mu(oyuncu.x, oyuncu.y, oyuncu.yaricap + 4,
                                          guc.x, guc.y, guc.yaricap):
                    if guc.tur == "can":
                        if oyuncu.can < oyuncu.maks_can:
                            oyuncu.can += 1
                            ucan_yazilar.append(UcanYazi(guc.x, guc.y, "+1 Can", NEON_YESIL))
                        else:
                            oyun["puan"] += 20
                            ucan_yazilar.append(UcanYazi(guc.x, guc.y, "+20", NEON_YESIL))
                        patlama_olustur(parcaciklar, guc.x, guc.y, NEON_YESIL, 10)
                    elif guc.tur == "kalkan":
                        oyuncu.kalkan_sayaci = KALKAN_SURESI
                        ucan_yazilar.append(UcanYazi(guc.x, guc.y, "Kalkan!", NEON_CAMGOBEGI))
                        patlama_olustur(parcaciklar, guc.x, guc.y, NEON_CAMGOBEGI, 10)
                    else:
                        oyuncu.hizli_ates_sayaci = HIZLI_ATES_SURESI
                        ucan_yazilar.append(UcanYazi(guc.x, guc.y, "Hızlı Ateş!", NEON_SARI))
                        patlama_olustur(parcaciklar, guc.x, guc.y, NEON_SARI, 10)
                    sesler.cal("guc")
                elif not guc.bitti_mi():
                    kalan_gucler.append(guc)
            oyun["guclendirmeler"] = kalan_gucler

            # Düşman - Oyuncu çarpışmaları
            for dusman in dusmanlar:
                if dusman.patladi:
                    continue
                if daireler_carpisiyor_mu(oyuncu.x, oyuncu.y, oyuncu.yaricap,
                                          dusman.x, dusman.y, dusman.yaricap):
                    if oyuncu.kalkan_sayaci > 0.0 and dusman.tur != "boss":
                        # Kalkan aktifken temas eden normal düşmanları geri savur
                        fark_x = dusman.x - oyuncu.x
                        fark_y = dusman.y - oyuncu.y
                        mesafe = max(1.0, math.hypot(fark_x, fark_y))
                        dusman.x += (fark_x / mesafe) * 45.0
                        dusman.y += (fark_y / mesafe) * 45.0
                    else:
                        oyuncuya_hasar_uygula(oyun, parcaciklar, sesler)

            # Parçacıklar ve uçan yazılar
            for parcacik in parcaciklar:
                parcacik.guncelle(dt)
            oyun["parcaciklar"] = [p for p in parcaciklar if not p.bitti_mi()]

            for dalga_efekti in sok_dalgalari:
                dalga_efekti.guncelle(dt)
            oyun["sok_dalgalari"] = [s for s in sok_dalgalari if not s.bitti_mi()]

            for yazi in ucan_yazilar:
                yazi.guncelle(dt)
            oyun["ucan_yazilar"] = [y for y in ucan_yazilar if not y.bitti_mi()]

            if oyun["sarsinti_sayaci"] > 0.0:
                oyun["sarsinti_sayaci"] = max(0.0, oyun["sarsinti_sayaci"] - dt)
            if oyun["hasar_kizariklik_sayaci"] > 0.0:
                oyun["hasar_kizariklik_sayaci"] = max(0.0, oyun["hasar_kizariklik_sayaci"] - dt)

            if oyuncu.can <= 0:
                if oyun["puan"] >= yuksek_skor:
                    yuksek_skor_kaydet(yuksek_skor)
                skor_kayitlari = kayitlari_guncelle(oyun)["skorlar"]
                durum = "oyun_bitti"
            elif oyun.get("kazandi"):
                oyun["kazandi"] = True
                skor_kayitlari = kayitlari_guncelle(oyun)["skorlar"]
                durum = "kazandin"
            elif not oyun["boss_bekliyor"] and oyun["dogacak_dusman"] == 0 and len(dusmanlar) == 0:
                oyun["secim_kartlari"] = kart_secenekleri_olustur()
                durum = "kart_secimi"

        # ----------------------------------------------------------------------
        # 3. ÇİZ
        # ----------------------------------------------------------------------
        if durum == "baslangic":
            baslangic_menusu_ciz(
                ekran, yildizlar, meteorlar, gorseller,
                buyuk_font, orta_font, kucuk_font, yuksek_skor, paket_font_aktif, skor_kayitlari
            )
        elif durum in ("gemi_secimi", "zorluk_secimi"):
            secili = gemi_secim if durum == "gemi_secimi" else zorluk_secim
            secim_kutulari = secim_ekrani_ciz(
                ekran, yildizlar, gorseller, buyuk_font, orta_font,
                kucuk_font, durum, secili,
            )
        else:
            sahne = gorseller.sahne
            yildizlar.ciz(sahne, gorseller.arka_plan)
            meteorlar.ciz(sahne)

            for parcacik in oyun["parcaciklar"]:
                parcacik.ciz(sahne)
            for dalga_efekti in oyun["sok_dalgalari"]:
                dalga_efekti.ciz(sahne, gorseller)
            for guc in oyun["guclendirmeler"]:
                guc.ciz(sahne, gorseller)
            for mermi in oyun["mermiler"]:
                mermi.ciz(sahne, gorseller)
            for mermi in oyun["dusman_mermileri"]:
                pygame.draw.circle(sahne, NEON_TURUNCU, (int(mermi["x"]), int(mermi["y"])), int(BOSS_MERMI_YARICAP))
                pygame.draw.circle(sahne, BEYAZ, (int(mermi["x"]), int(mermi["y"])), 2)
            for meteor in oyun["meteorlar"]:
                pygame.draw.circle(sahne, NEON_TURUNCU, (int(meteor["x"]), int(meteor["y"])), meteor["r"])
                pygame.draw.circle(sahne, NEON_SARI, (int(meteor["x"]), int(meteor["y"])), max(3, meteor["r"] - 5))
            for dusman in oyun["dusmanlar"]:
                dusman.ciz(sahne, gorseller)
            if oyun.get("dalga_olayi") == "karanlik" and oyun.get("olay_sayaci", 0.0) > 0.0:
                sahne.blit(gorseller.karanlik_perde, (0, 0))
            oyun["oyuncu"].ciz(sahne, gorseller)
            for tx, ty in oyun["oyuncu"].kalkan_toplari_konumlari(kalkan_toplari_sayisi(oyun)):
                pygame.draw.circle(sahne, NEON_MOR, (int(tx), int(ty)), int(KALKAN_TOPU_YARICAP))
                pygame.draw.circle(sahne, BEYAZ, (int(tx), int(ty)), 4)
            for yazi in oyun["ucan_yazilar"]:
                yazi.ciz(sahne, kucuk_font, paket_font_aktif)

            # Ekran sarsıntısı varsa sahneyi küçük rastgele kaydırmayla ana ekrana çiz
            if oyun["sarsinti_sayaci"] > 0.0:
                ekran.fill(UZAY_SIYAHI)
                ox = random.randint(-SARSINTI_SIDDETI, SARSINTI_SIDDETI)
                oy = random.randint(-SARSINTI_SIDDETI, SARSINTI_SIDDETI)
                ekran.blit(sahne, (ox, oy))
            else:
                ekran.blit(sahne, (0, 0))

            # Hasar kenar kızarıklığı
            if oyun["hasar_kizariklik_sayaci"] > 0.0:
                oran = oyun["hasar_kizariklik_sayaci"] / HASAR_KIZARIKLIK_SURESI
                gorseller.hasar_cerceve.set_alpha(int(255 * oran))
                ekran.blit(gorseller.hasar_cerceve, (0, 0))

            ust_bilgi_ciz(ekran, kucuk_font, mini_font, gorseller, oyun, sesler, paket_font_aktif)
            boss_can_cubugu_ciz(ekran, mini_font, oyun["dusmanlar"])

            if durum == "oyun" and oyun["dalga_yazi_sayaci"] > 0.0:
                dalga_baslik = "Dalga " + str(oyun["dalga"])
                if oyun["dalga"] % BOSS_DALGA_ARALIGI == 0:
                    dalga_baslik += " - BOSS!"
                ortali_yazi_ciz(ekran, buyuk_font, dalga_baslik, NEON_SARI, EKRAN_YUKSEKLIGI // 2, paket_font_aktif)
            if durum == "oyun" and oyun["boss_adi_sayaci"] > 0.0:
                aktif_bosslar = [d for d in oyun["dusmanlar"] if d.tur == "boss"]
                if aktif_bosslar:
                    ortali_yazi_ciz(
                        ekran, orta_font, aktif_bosslar[0].boss_adi,
                        NEON_TURUNCU, EKRAN_YUKSEKLIGI // 2 + 58, paket_font_aktif,
                    )
            if durum == "oyun" and oyun.get("olay_duyuru_sayaci", 0.0) > 0.0:
                olay_adlari = {"meteor": "METEOR YAĞMURU", "karanlik": "KARANLIK DALGA", "cift_puan": "ÇİFT PUAN"}
                ortali_yazi_ciz(ekran, orta_font, olay_adlari.get(oyun["dalga_olayi"], ""),
                                NEON_PEMBE, 125, paket_font_aktif)

            if durum == "duraklatildi":
                duraklatma_kutulari = duraklatma_ekrani_ciz(
                    ekran, gorseller, buyuk_font, orta_font, paket_font_aktif
                )
            elif durum == "kart_secimi":
                kart_secimi_ekrani_ciz(ekran, gorseller, buyuk_font, orta_font, kucuk_font, oyun)
            elif durum == "oyun_bitti":
                oyun_bitti_ekrani_ciz(ekran, gorseller, buyuk_font, orta_font, oyun, paket_font_aktif)
            elif durum == "kazandin":
                kazandin_ekrani_ciz(ekran, gorseller, buyuk_font, orta_font, oyun, paket_font_aktif)

        oyun_yuzeyini_pencereye_ciz(pencere, ekran)
        pygame.display.flip()

    yuksek_skor_kaydet(yuksek_skor)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
