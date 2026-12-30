import pygame
import random
import sys
import os

pygame.init()
W, H = 800, 600
ekran = pygame.display.set_mode((W, H))
pygame.display.set_caption("Zindan Macerası - V11 Pixel Art")
saat = pygame.time.Clock()

TOPLAM_ODA = 10
MINI_BOSS_ODA = 5

# Canavarların canı ve vuruşu, menüden seçilen zorluğa göre ayarlanır.
ZORLUK_AYARLARI = {
    "Esir": {
        "dusman_can": 0.80, "dusman_hasar": 0.75,
        "golem_can": 75, "golem_hasar": 13,
        "sovalye_can": 65, "sovalye_hasar": 16,
        "ejderha_can": 150, "ejderha_hasar": 18,
    },
    "Maceracı": {
        "dusman_can": 0.90, "dusman_hasar": 0.85,
        "golem_can": 90, "golem_hasar": 16,
        "sovalye_can": 80, "sovalye_hasar": 19,
        "ejderha_can": 175, "ejderha_hasar": 21,
    },
    "Bilgili": {
        "dusman_can": 1.05, "dusman_hasar": 1.00,
        "golem_can": 110, "golem_hasar": 20,
        "sovalye_can": 95, "sovalye_hasar": 23,
        "ejderha_can": 205, "ejderha_hasar": 25,
    },
}


def font(boyut, kalin=False):
    return pygame.font.SysFont("arial", boyut, bold=kalin)


F_BUYUK = font(52, True)
F_ORTA = font(22, True)
F_KUCUK = font(17)
F_MINIK = font(14)


def yazi(metin, f, renk, pos, orta=False):
    img = f.render(metin, True, renk)
    r = img.get_rect()
    if orta:
        r.center = pos
    else:
        r.topleft = pos
    ekran.blit(img, r)


def sar(metin, f, genis):
    """Uzun yazıyı satırlara böler."""
    satirlar = []
    s = ""
    for k in metin.split(" "):
        t = (s + " " + k).strip()
        if f.size(t)[0] <= genis:
            s = t
        else:
            satirlar.append(s)
            s = k
    satirlar.append(s)
    return satirlar


# ------------------------------------------------------------
#  ÇİZİMLER (pixel art görselleri, eksik dosyalar için kod çizimleri)
# ------------------------------------------------------------
def yuzey(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


# Bütün görseller oyun dosyasına göreli yüklenir. Böylece oyun klasörü USB'ye
# taşındığında da assets klasörü yanındaysa yollar çalışmaya devam eder.
KOK_KLASOR = os.path.dirname(os.path.abspath(__file__))
ASSET_KOKU = os.path.join(KOK_KLASOR, "assets", "pixelart_library")


def asset_resmi_yukle(*parcalar):
    yol = os.path.join(ASSET_KOKU, *parcalar)
    if not os.path.isfile(yol):
        return None
    try:
        return pygame.image.load(yol).convert_alpha()
    except (pygame.error, OSError):
        return None


def piksel_buyut(resim, boyut):
    if resim is None:
        return None
    return pygame.transform.scale(resim, boyut)


def dokuz_dilim_ciz(kaynak, hedef):
    """Pixel UI çerçevesini köşeleri ezmeden büyük panele yayar."""
    if kaynak is None:
        return False
    kenar = min(8, kaynak.get_width() // 3, kaynak.get_height() // 3)
    kaynak_boyutlari = [kenar, kaynak.get_width() - kenar * 2, kenar]
    hedef_boyutlari = [kenar, max(1, hedef.width - kenar * 2), kenar]
    hedef_yukseklikleri = [kenar, max(1, hedef.height - kenar * 2), kenar]
    kaynak_y = [0, kenar, kaynak.get_height() - kenar]
    kaynak_x = [0, kenar, kaynak.get_width() - kenar]
    hedef_y = [hedef.y, hedef.y + kenar, hedef.bottom - kenar]
    hedef_x = [hedef.x, hedef.x + kenar, hedef.right - kenar]

    for satir in range(3):
        for sutun in range(3):
            parca = pygame.Rect(kaynak_x[sutun], kaynak_y[satir],
                                kaynak_boyutlari[sutun], kaynak_boyutlari[satir])
            genislik = hedef_boyutlari[sutun]
            yukseklik = hedef_yukseklikleri[satir]
            if genislik <= 0 or yukseklik <= 0:
                continue
            parca_resmi = kaynak.subsurface(parca)
            if parca_resmi.get_size() != (genislik, yukseklik):
                parca_resmi = pygame.transform.scale(parca_resmi, (genislik, yukseklik))
            ekran.blit(parca_resmi, (hedef_x[sutun], hedef_y[satir]))
    return True


def panel_ciz(rect, arka_renk=(30, 30, 42), cerceve=None):
    rect = pygame.Rect(rect)
    pygame.draw.rect(ekran, arka_renk, rect)
    if not dokuz_dilim_ciz(UI_TILES.get("panel"), rect):
        pygame.draw.rect(ekran, cerceve or (115, 100, 135), rect, 2, border_radius=8)


def pixel_buton_ciz(rect, renk, tile_adi="ilerle"):
    rect = pygame.Rect(rect)
    pygame.draw.rect(ekran, renk, rect)
    if not dokuz_dilim_ciz(UI_TILES.get(tile_adi), rect):
        pygame.draw.rect(ekran, (220, 205, 160), rect, 2, border_radius=8)


def ikon_ciz(ad, konum, boyut=24):
    resim = IKONLAR.get(ad)
    if resim is None:
        return
    anahtar = (ad, boyut)
    if anahtar not in IKON_BOYUT_CACHE:
        IKON_BOYUT_CACHE[anahtar] = piksel_buyut(resim, (boyut, boyut))
    ekran.blit(IKON_BOYUT_CACHE[anahtar], konum)


def sprite_ciz(resim, merkez, boyut):
    if resim is None:
        return False
    buyuk = piksel_buyut(resim, (boyut, boyut))
    ekran.blit(buyuk, buyuk.get_rect(center=merkez))
    return True


def kahraman_yap():
    sf = yuzey(120, 140)
    pygame.draw.rect(sf, (40, 40, 90), (45, 100, 12, 35))
    pygame.draw.rect(sf, (40, 40, 90), (63, 100, 12, 35))
    pygame.draw.rect(sf, (60, 90, 200), (38, 55, 44, 50), border_radius=6)
    pygame.draw.rect(sf, (120, 80, 40), (38, 92, 44, 6))
    pygame.draw.circle(sf, (240, 200, 160), (60, 38), 18)
    pygame.draw.rect(sf, (170, 170, 180), (42, 16, 36, 16), border_radius=8)
    pygame.draw.circle(sf, (0, 0, 0), (54, 40), 2)
    pygame.draw.circle(sf, (0, 0, 0), (66, 40), 2)
    pygame.draw.line(sf, (215, 215, 225), (88, 75), (115, 20), 6)
    pygame.draw.line(sf, (120, 80, 40), (80, 72), (98, 66), 5)
    pygame.draw.circle(sf, (140, 90, 40), (32, 75), 16)
    pygame.draw.circle(sf, (220, 180, 60), (32, 75), 8)
    return sf


def goblin_yap():
    sf = yuzey(200, 200)
    pygame.draw.rect(sf, (60, 130, 50), (75, 110, 50, 55), border_radius=8)
    pygame.draw.rect(sf, (50, 110, 40), (80, 160, 16, 30))
    pygame.draw.rect(sf, (50, 110, 40), (104, 160, 16, 30))
    pygame.draw.circle(sf, (90, 175, 70), (100, 85), 28)
    pygame.draw.polygon(sf, (90, 175, 70), [(75, 80), (40, 65), (74, 100)])
    pygame.draw.polygon(sf, (90, 175, 70), [(125, 80), (160, 65), (126, 100)])
    pygame.draw.circle(sf, (230, 40, 40), (90, 82), 5)
    pygame.draw.circle(sf, (230, 40, 40), (110, 82), 5)
    pygame.draw.line(sf, (30, 60, 30), (88, 98), (112, 98), 3)
    pygame.draw.rect(sf, (255, 255, 255), (92, 98, 4, 6))
    pygame.draw.rect(sf, (255, 255, 255), (104, 98, 4, 6))
    pygame.draw.line(sf, (110, 70, 30), (140, 170), (165, 115), 9)
    return sf


def iskelet_yap():
    sf = yuzey(200, 200)
    beyaz = (235, 235, 225)
    pygame.draw.circle(sf, beyaz, (100, 70), 30)
    pygame.draw.rect(sf, beyaz, (85, 90, 30, 18))
    pygame.draw.circle(sf, (10, 10, 10), (90, 66), 8)
    pygame.draw.circle(sf, (10, 10, 10), (110, 66), 8)
    pygame.draw.polygon(sf, (10, 10, 10), [(100, 76), (95, 86), (105, 86)])
    for i in range(5):
        pygame.draw.line(sf, (10, 10, 10), (88 + 6 * i, 96), (88 + 6 * i, 106), 2)
    pygame.draw.rect(sf, beyaz, (96, 100, 8, 60))
    for i in range(4):
        pygame.draw.line(sf, beyaz, (75, 112 + i * 12), (125, 112 + i * 12), 4)
    pygame.draw.rect(sf, beyaz, (82, 160, 36, 10))
    pygame.draw.rect(sf, beyaz, (84, 168, 8, 24))
    pygame.draw.rect(sf, beyaz, (108, 168, 8, 24))
    pygame.draw.line(sf, beyaz, (75, 115), (55, 150), 5)
    pygame.draw.line(sf, beyaz, (125, 115), (145, 150), 5)
    pygame.draw.line(sf, (160, 160, 170), (145, 150), (165, 100), 5)
    return sf


def orumcek_yap():
    sf = yuzey(200, 200)
    bacak = (40, 25, 55)
    for i in range(4):
        y0 = 135 + i * 7
        sol = [(75, y0), (45, y0 - 25 + i * 3), (30, 188)]
        sag = [(125, y0), (155, y0 - 25 + i * 3), (170, 188)]
        pygame.draw.lines(sf, bacak, False, sol, 4)
        pygame.draw.lines(sf, bacak, False, sag, 4)
    pygame.draw.ellipse(sf, (50, 30, 70), (70, 115, 60, 55))
    pygame.draw.circle(sf, (75, 45, 95), (100, 112), 20)
    for x, y in [(92, 106), (108, 106), (96, 114), (104, 114)]:
        pygame.draw.circle(sf, (240, 40, 40), (x, y), 4)
    pygame.draw.polygon(sf, (255, 255, 255), [(92, 124), (96, 124), (94, 134)])
    pygame.draw.polygon(sf, (255, 255, 255), [(104, 124), (108, 124), (106, 134)])
    return sf


def tas_golem_yap():
    sf = yuzey(220, 220)
    tas = (105, 110, 125)
    koyu_tas = (65, 70, 85)
    # Köşeli taş gövde ve kalın kollar
    pygame.draw.rect(sf, koyu_tas, (42, 90, 38, 78), border_radius=8)
    pygame.draw.rect(sf, koyu_tas, (140, 90, 38, 78), border_radius=8)
    pygame.draw.rect(sf, tas, (62, 78, 96, 100), border_radius=10)
    pygame.draw.rect(sf, tas, (72, 25, 76, 65), border_radius=8)
    pygame.draw.rect(sf, koyu_tas, (70, 175, 35, 35), border_radius=5)
    pygame.draw.rect(sf, koyu_tas, (115, 175, 35, 35), border_radius=5)
    pygame.draw.rect(sf, (245, 90, 55), (86, 53, 12, 8))
    pygame.draw.rect(sf, (245, 90, 55), (120, 53, 12, 8))
    pygame.draw.line(sf, (50, 55, 68), (105, 88), (96, 128), 5)
    pygame.draw.line(sf, (50, 55, 68), (96, 128), (118, 145), 5)
    pygame.draw.line(sf, (50, 55, 68), (146, 95), (160, 118), 5)
    pygame.draw.line(sf, (50, 55, 68), (160, 118), (147, 142), 5)
    return sf


def golge_sovalye_yap():
    sf = yuzey(220, 220)
    zirh = (65, 55, 95)
    koyu = (32, 25, 50)
    parilti = (180, 100, 255)
    pygame.draw.polygon(sf, koyu, [(48, 100), (32, 168), (70, 190), (150, 190), (188, 168), (170, 100)])
    pygame.draw.rect(sf, zirh, (75, 92, 70, 78), border_radius=8)
    pygame.draw.rect(sf, koyu, (78, 165, 26, 45), border_radius=5)
    pygame.draw.rect(sf, koyu, (116, 165, 26, 45), border_radius=5)
    pygame.draw.polygon(sf, zirh, [(72, 90), (80, 38), (110, 20), (140, 38), (148, 90)])
    pygame.draw.polygon(sf, koyu, [(80, 45), (72, 20), (96, 37)])
    pygame.draw.polygon(sf, koyu, [(140, 45), (148, 20), (124, 37)])
    pygame.draw.line(sf, parilti, (83, 67), (101, 67), 5)
    pygame.draw.line(sf, parilti, (119, 67), (137, 67), 5)
    pygame.draw.line(sf, (180, 185, 205), (154, 112), (190, 55), 7)
    pygame.draw.line(sf, (125, 85, 160), (145, 125), (167, 112), 6)
    pygame.draw.circle(sf, parilti, (110, 120), 7)
    return sf


def ejderha_yap():
    sf = yuzey(200, 200)
    pygame.draw.polygon(sf, (150, 30, 30), [(80, 100), (15, 30), (50, 105)])
    pygame.draw.polygon(sf, (150, 30, 30), [(120, 100), (185, 30), (150, 105)])
    pygame.draw.polygon(sf, (200, 50, 40), [(140, 150), (195, 175), (185, 150)])
    pygame.draw.ellipse(sf, (200, 50, 40), (60, 90, 80, 80))
    pygame.draw.ellipse(sf, (235, 175, 85), (75, 115, 50, 50))
    pygame.draw.rect(sf, (170, 40, 35), (75, 165, 18, 25))
    pygame.draw.rect(sf, (170, 40, 35), (107, 165, 18, 25))
    pygame.draw.ellipse(sf, (210, 55, 45), (70, 45, 60, 50))
    pygame.draw.polygon(sf, (240, 230, 200), [(78, 55), (68, 18), (92, 50)])
    pygame.draw.polygon(sf, (240, 230, 200), [(122, 55), (132, 18), (108, 50)])
    pygame.draw.circle(sf, (255, 220, 40), (88, 65), 7)
    pygame.draw.circle(sf, (255, 220, 40), (112, 65), 7)
    pygame.draw.circle(sf, (0, 0, 0), (88, 65), 3)
    pygame.draw.circle(sf, (0, 0, 0), (112, 65), 3)
    pygame.draw.line(sf, (90, 20, 20), (86, 84), (114, 84), 3)
    return pygame.transform.smoothscale(sf, (300, 300))


KAHRAMAN = kahraman_yap()
KAHRAMAN_SPRITELERI = {
    "Savaşçı": asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0085.png"),
    "Okçu": asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0086.png"),
    "Büyücü": asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0084.png"),
}

CANAVAR_TILE_NO = {
    "Goblin": 11,
    "İskelet": 2,
    "Dev Örümcek": 29,
    "Taş Golem": 48,
    "Gölge Şövalye": 20,
    "Ejderha": 34,
}
CANAVAR_BOYUT = {
    "Goblin": 128, "İskelet": 128, "Dev Örümcek": 128,
    "Taş Golem": 160, "Gölge Şövalye": 160, "Ejderha": 192,
}
ESKI_CANAVAR_RESIMLERI = {
    "Goblin": goblin_yap(),
    "İskelet": iskelet_yap(),
    "Dev Örümcek": orumcek_yap(),
    "Taş Golem": tas_golem_yap(),
    "Gölge Şövalye": golge_sovalye_yap(),
    "Ejderha": ejderha_yap(),
}
CANAVAR_RESIM = {}
for canavar_adi, tile_no in CANAVAR_TILE_NO.items():
    sprite = asset_resmi_yukle(
        "tiny_creatures", "tiny-creatures", "Tiles",
        "tile_{0:04d}.png".format(tile_no))
    if sprite is not None:
        boyut = CANAVAR_BOYUT[canavar_adi]
        sprite = piksel_buyut(sprite, (boyut, boyut))
    if sprite is not None:
        CANAVAR_RESIM[canavar_adi] = sprite
    else:
        CANAVAR_RESIM[canavar_adi] = ESKI_CANAVAR_RESIMLERI[canavar_adi]

UI_KLASORU = ("kenney_pixel_adventure_ui", "Tiles", "Large tiles", "Thick outline")
UI_TILES = {
    "panel": asset_resmi_yukle(*(UI_KLASORU + ("tile_0008.png",))),
    "saldir": asset_resmi_yukle(*(UI_KLASORU + ("tile_0020.png",))),
    "savun": asset_resmi_yukle(*(UI_KLASORU + ("tile_0022.png",))),
    "kac": asset_resmi_yukle(*(UI_KLASORU + ("tile_0018.png",))),
    "canta": asset_resmi_yukle(*(UI_KLASORU + ("tile_0021.png",))),
    "ilerle": asset_resmi_yukle(*(UI_KLASORU + ("tile_0023.png",))),
}

IKON_KOK = ("icon_pack_16x16", "16x16 Icon Pack", "Individual Icons")


def ikon_yukle(kategori, dosya):
    return asset_resmi_yukle(*(IKON_KOK + (kategori, dosya)))


IKONLAR = {
    "can": ikon_yukle("Consumables & Survival", "Potion_Red_1.png"),
    "hiz": ikon_yukle("Consumables & Survival", "Potion_Blue_1.png"),
    "kacinma": ikon_yukle("Consumables & Survival", "Potion_Green_1.png"),
    "kalp": ikon_yukle("Universal UI & Status Badges", "Heart_1.png"),
    "altin": ikon_yukle("Currency, Valuables & Quest Items", "Coin_1.png"),
    "sandik": ikon_yukle("Currency, Valuables & Quest Items", "Treasure_Chest_1.png"),
    "kilic": ikon_yukle("Equipment, Weapons & Tools", "Sword_1.png"),
    "zirh": ikon_yukle("Equipment, Weapons & Tools", "Shield_1.png"),
    "canta": ikon_yukle("Equipment, Weapons & Tools", "Backpack_1.png"),
    "bot": ikon_yukle("Equipment, Weapons & Tools", "Boots_1.png"),
    "gir": ikon_yukle("Universal UI & Status Badges", "Go_In_1.png"),
    "kalinti": ikon_yukle("Currency, Valuables & Quest Items", "Coin_Ancient.png"),
}
IKON_BOYUT_CACHE = {}

ATTACK_FRAMES = []
for kare_no in range(11):
    kare = asset_resmi_yukle(
        "basic_pixel_animated_spells", "frames_game", "Impact",
        "frame_{0:02d}.png".format(kare_no))
    if kare is not None:
        ATTACK_FRAMES.append(kare)


ARKA_PLAN_CACHE = {}


def arka_plan_yap(oda=1):
    """Paketin 16x16 karo çizimlerini büyütmeden, keskin şekilde döşer."""
    varyant = max(0, int(oda) - 1) % 4
    if varyant in ARKA_PLAN_CACHE:
        return ARKA_PLAN_CACHE[varyant]

    sf = pygame.Surface((W, 380))
    sf.fill((30, 28, 45))
    duvar = asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0028.png")
    zemin_no = [48, 49, 50, 51][varyant]
    zemin = asset_resmi_yukle(
        "kenney_tiny_dungeon", "Tiles", "tile_{0:04d}.png".format(zemin_no))

    if duvar is None or zemin is None:
        for satir in range(0, 340, 30):
            kayma = (satir // 30 % 2) * 40
            for sutun in range(-80, W, 80):
                pygame.draw.rect(sf, (46, 43, 66), (sutun + kayma, satir, 78, 28), 2)
        pygame.draw.rect(sf, (55, 45, 50), (0, 340, W, 40))
        pygame.draw.line(sf, (90, 75, 80), (0, 340), (W, 340), 3)
    else:
        duvar = piksel_buyut(duvar, (32, 32))
        zemin = piksel_buyut(zemin, (32, 32))
        zemin_diger_no = [49, 48, 51, 50][varyant]
        zemin_diger = asset_resmi_yukle(
            "kenney_tiny_dungeon", "Tiles", "tile_{0:04d}.png".format(zemin_diger_no))
        if zemin_diger is not None:
            zemin_diger = piksel_buyut(zemin_diger, (32, 32))
        for y in range(0, 96, 32):
            for x in range(0, W, 32):
                sf.blit(duvar, (x, y))
        for y in range(96, 380, 32):
            for x in range(0, W, 32):
                karo = zemin_diger if zemin_diger is not None and (x // 32 + y // 32) % 3 == 0 else zemin
                sf.blit(karo, (x, y))
        pygame.draw.line(sf, (65, 57, 72), (0, 96), (W, 96), 4)

    ARKA_PLAN_CACHE[varyant] = sf
    return sf


ARKA = arka_plan_yap(1)


def mesale(x):
    pygame.draw.rect(ekran, (110, 70, 30), (x - 6, 140, 12, 50))
    r = random.randint(11, 15)
    pygame.draw.circle(ekran, (240, 120, 30), (x, 130), r)
    pygame.draw.circle(ekran, (255, 220, 80), (x, 132), r // 2)


def sandik_ciz(x, y):
    if sprite_ciz(IKONLAR.get("sandik"), (x, y - 42), 80):
        return
    pygame.draw.rect(ekran, (120, 75, 35), (x - 45, y - 45, 90, 45))
    pygame.draw.polygon(ekran, (150, 95, 45),
                        [(x - 45, y - 45), (x - 35, y - 75), (x + 35, y - 75), (x + 45, y - 45)])
    pygame.draw.rect(ekran, (255, 215, 0), (x - 45, y - 28, 90, 6))
    pygame.draw.circle(ekran, (255, 215, 0), (x, y - 25), 8)


def tuzak_ciz(x, y):
    for i in range(6):
        pygame.draw.polygon(ekran, (170, 170, 180),
                            [(x - 54 + i * 18, y), (x - 45 + i * 18, y - 40), (x - 36 + i * 18, y)])


def sifaci_ciz(x, y):
    if sprite_ciz(KAHRAMAN_SPRITELERI.get("Büyücü"), (x, y - 50), 96):
        return
    pygame.draw.ellipse(ekran, (45, 85, 65), (x - 38, y - 95, 76, 100))
    pygame.draw.circle(ekran, (220, 185, 145), (x, y - 85), 24)
    pygame.draw.circle(ekran, (60, 45, 55), (x, y - 91), 25, 5)
    pygame.draw.rect(ekran, (230, 220, 190), (x - 5, y - 62, 10, 34))
    pygame.draw.rect(ekran, (230, 220, 190), (x - 17, y - 50, 34, 10))


def gezgin_ciz(x, y):
    if sprite_ciz(KAHRAMAN_SPRITELERI.get("Okçu"), (x, y - 50), 96):
        return
    pygame.draw.ellipse(ekran, (45, 55, 90), (x - 40, y - 98, 80, 105))
    pygame.draw.circle(ekran, (215, 175, 130), (x, y - 88), 23)
    pygame.draw.polygon(ekran, (35, 40, 65),
                        [(x - 27, y - 92), (x, y - 130), (x + 27, y - 92)])
    pygame.draw.circle(ekran, (35, 30, 25), (x - 8, y - 88), 3)
    pygame.draw.circle(ekran, (35, 30, 25), (x + 8, y - 88), 3)
    pygame.draw.rect(ekran, (130, 90, 45), (x + 22, y - 42, 22, 28), border_radius=5)
    pygame.draw.rect(ekran, (220, 185, 90), (x + 22, y - 42, 22, 5))


def gizli_gecit_ciz(x, y):
    """Zindan duvarındaki gizli geçidi kodla çizer."""
    gecit = asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0006.png")
    if sprite_ciz(gecit, (x, y - 58), 112):
        return
    pygame.draw.rect(ekran, (35, 29, 43), (x - 46, y - 105, 92, 108))
    pygame.draw.arc(ekran, (105, 90, 120), (x - 46, y - 145, 92, 90), 0, 3.14, 8)
    pygame.draw.rect(ekran, (100, 82, 115), (x - 50, y - 108, 8, 112))
    pygame.draw.rect(ekran, (100, 82, 115), (x + 42, y - 108, 8, 112))
    pygame.draw.circle(ekran, (255, 215, 100), (x + 25, y - 55), 6)
    pygame.draw.line(ekran, (120, 100, 140), (x - 70, y - 112), (x - 48, y - 92), 3)
    pygame.draw.line(ekran, (120, 100, 140), (x + 48, y - 76), (x + 72, y - 60), 3)


def kapi_ciz(x, y):
    kapi = asset_resmi_yukle("kenney_tiny_dungeon", "Tiles", "tile_0034.png")
    if sprite_ciz(kapi, (x, y - 48), 96):
        return
    pygame.draw.rect(ekran, (100, 65, 30), (x - 40, y - 115, 80, 115))
    pygame.draw.circle(ekran, (100, 65, 30), (x, y - 115), 40)
    pygame.draw.circle(ekran, (255, 215, 0), (x + 22, y - 55), 5)


# ------------------------------------------------------------
#  OYUN DURUMU
# ------------------------------------------------------------
o = {}


def yeni_oyun(sinif="Savaşçı", zorluk="Maceracı"):
    sinif_ozellikleri = {
        "Savaşçı": {"can": 120, "min_vurus": 8, "max_vurus": 20, "kritik": 15},
        "Okçu": {"can": 95, "min_vurus": 10, "max_vurus": 24, "kritik": 20},
        "Büyücü": {"can": 85, "min_vurus": 9, "max_vurus": 27, "kritik": 30},
    }
    ozellik = sinif_ozellikleri[sinif]
    o.clear()
    o.update({
        "sinif": sinif, "isim": sinif, "zorluk": zorluk,
        "maks_can": ozellik["can"],
        "min_vurus": ozellik["min_vurus"], "max_vurus": ozellik["max_vurus"],
        "kritik sans": ozellik["kritik"],
        "can": ozellik["can"], "altin": 0, "oda": 0,
        "envanter": {"can": 0, "hiz": 0, "kacinma": 0},
        "hizli_tur": 0, "kacinma_tur": 0, "zehirli_tur": 0,
        "sandik_secimleri": None, "envanter_acik": False,
        "kalinti": None, "kalinti_secimleri": None,
        "son_oda_olayi": None,
        "canavar": None, "son": None, "olay": "giris",
        "log": ["Karanlık bir zindanda uyandın...",
                "Ejderhayı yenmek için " + str(TOPLAM_ODA) + " odayı geçmelisin!"],
        "c_sallan": 0, "k_sallan": 0, "ucan": [], "savunuyor": False,
        "efekt": None,
        "kilic": 0, "zirh": 0, "dukkan": False,
    })


def yaz(m):
    o["log"].append(m)
    if len(o["log"]) > 40:
        o["log"].pop(0)


def ucan_ekle(metin, x, y, renk):
    o["ucan"].append([metin, x, y, renk, 50])


def altin_kazandir(miktar):
    if o["kalinti"] == "sans":
        miktar += 10
    o["altin"] += miktar
    return miktar


def canavar_baslat(ad, can, max_hasar, kacabilir):
    o["canavar"] = {"ad": ad, "can": can, "maks": can,
                    "max_hasar": max_hasar, "kacabilir": kacabilir}
    o["zehirli_tur"] = 0
    o["olay"] = "canavar"
    yaz(ad + " karşına çıktı!")
    if ad == "İskelet":
        yaz("İskeletin kemik zırhı her vuruşundan 4 hasar azaltıyor.")


def bitir(kazandi):
    o["son"] = "kazandi" if kazandi else "kaybetti"
    o["canavar"] = None
    o["zehirli_tur"] = 0
    if kazandi:
        yaz("EJDERHAYI YENDİN VE ZİNDANDAN ÇIKTIN!")
    else:
        yaz("Zindanda can verdin... Oyun bitti.")


def canavar_vurur():
    c = o["canavar"]
    if o["kacinma_tur"] > 0:
        o["kacinma_tur"] -= 1
        o["savunuyor"] = False
        yaz("Kaçınma iksiri saldırıyı boşa çıkardı! Kalan: " + str(o["kacinma_tur"]))
        ucan_ekle("ISKA!", 200, 250, (150, 220, 255))
        return

    savunuyor = o["savunuyor"]
    o["savunuyor"] = False
    darbeler = [random.randint(5, c["max_hasar"])]
    if c["ad"] == "Goblin" and random.randint(1, 100) <= 25:
        darbeler.append(random.randint(4, 8))
        yaz("Goblin hızlı bir ek vuruş yaptı!")

    for i, ham_darbe in enumerate(darbeler):
        if savunuyor:
            ham_darbe = max(1, (ham_darbe + 1) // 2)
            if i == 0:
                yaz("Savunman bu turdaki hasarları yarıya indirdi!")
        darbe = max(1, ham_darbe - o["zirh"])
        if o["kalinti"] == "koruma":
            darbe = max(1, darbe - 1)
        o["can"] -= darbe
        o["k_sallan"] = 12
        ucan_ekle("-" + str(darbe), 200, 250, (255, 90, 90))
        yaz(c["ad"] + " sana " + str(darbe) + " hasar verdi!")
        if o["can"] <= 0:
            o["can"] = 0
            bitir(False)
            return

    if c["ad"] == "Dev Örümcek" and o["zehirli_tur"] == 0:
        if random.randint(1, 100) <= 30:
            o["zehirli_tur"] = 3
            yaz("Örümcek seni zehirledi! Sonraki 3 turda can kaybedeceksin.")


def zehir_turu_basla():
    if o["canavar"] is None or o["zehirli_tur"] <= 0:
        return True
    o["zehirli_tur"] -= 1
    o["can"] -= 3
    yaz("Zehir 3 can götürdü. Kalan zehir turu: " + str(o["zehirli_tur"]))
    ucan_ekle("-3 zehir", 200, 250, (150, 220, 90))
    if o["can"] <= 0:
        o["can"] = 0
        bitir(False)
        return False
    return True


def ilerle():
    o["oda"] += 1
    yaz("--- ODA " + str(o["oda"]) + " / " + str(TOPLAM_ODA) + " ---")

    zorluk = ZORLUK_AYARLARI[o["zorluk"]]
    if o["oda"] == TOPLAM_ODA:
        ejderha_can = zorluk["ejderha_can"]
        ejderha_hasar = zorluk["ejderha_hasar"]
        yaz("Son oda! Ejderha " + str(ejderha_can) + " canla karşında!")
        canavar_baslat("Ejderha", ejderha_can, ejderha_hasar, False)
        return

    if o["oda"] == MINI_BOSS_ODA:
        mini_patron = random.choice(["Taş Golem", "Gölge Şövalye"])
        if mini_patron == "Taş Golem":
            yaz("5. oda! Dayanıklı Taş Golem mini patronu yolunu kesiyor!")
            canavar_baslat(mini_patron, zorluk["golem_can"], zorluk["golem_hasar"], False)
        else:
            yaz("5. oda! Sert vuran Gölge Şövalye mini patronu karşında!")
            canavar_baslat(mini_patron, zorluk["sovalye_can"], zorluk["sovalye_hasar"], False)
        return

    # Sandık oranı 10 odada yaklaşık 1; sandıklar arka arkaya gelmez.
    olaylar = ["canavar", "canavar", "canavar", "sandik", "tuzak", "tuzak",
               "bos", "bos", "sifaci", "gezgin", "gizli"]
    if o["son_oda_olayi"] == "sandik":
        olaylar.remove("sandik")
    olay = random.choice(olaylar)
    o["olay"] = olay
    o["son_oda_olayi"] = olay

    if olay == "canavar":
        ad = random.choice(["Goblin", "İskelet", "Dev Örümcek"])
        can = int((random.randint(30, 45) + o["oda"] * 2) * zorluk["dusman_can"])
        max_hasar = max(5, int((13 + o["oda"]) * zorluk["dusman_hasar"]))
        canavar_baslat(ad, can, max_hasar, True)
    elif olay == "sandik":
        # Dört ödül türünden ağırlıklı rastgele üç farklı seçenek hazırla.
        odul_turleri = ["can", "hiz", "kacinma", "altin"]
        agirliklar = [25, 15, 15, 45]
        secenekler = []
        while len(secenekler) < 3:
            odul = random.choices(odul_turleri, weights=agirliklar, k=1)[0]
            if odul not in secenekler:
                secenekler.append(odul)
        o["sandik_secimleri"] = secenekler
        yaz("Sandıkta üç farklı ödül var. Birini seç!")
    elif olay == "sifaci":
        if o["can"] >= o["maks_can"]:
            yaz("Şifacıyla karşılaştın ama canın dolu; altınını sakladın.")
            o["olay"] = "bos"
        else:
            yaz("Yaralı bir şifacı sana yaklaştı. 10 altına 30 can teklif ediyor.")
            yaz("Kabul için 1, reddetmek için 2 tuşuna bas veya ekrandan seç.")
    elif olay == "gezgin":
        yaz("Gezgin: Yolumda bulduğum ödüllerden birini seninle paylaşayım.")
        yaz("Rastgele iksir için 1, altın için 2 tuşuna bas veya ekrandan seç.")
    elif olay == "gizli":
        yaz("Duvarın ardında gizli bir oda buldun. İçeriyi araştıracak mısın?")
        yaz("Araştırmak için 1, geçmek için 2 tuşuna bas veya ekrandan seç.")
    elif olay == "tuzak":
        hasar = random.randint(5, 20)
        o["can"] -= hasar
        o["k_sallan"] = 12
        yaz("Tuzağa bastın! Sivri oklar " + str(hasar) + " can götürdü.")
        ucan_ekle("-" + str(hasar), 200, 250, (255, 90, 90))
        if o["can"] <= 0:
            o["can"] = 0
            bitir(False)
    else:
        yaz("Oda bomboş. Rahat bir nefes aldın.")


def saldir():
    if not zehir_turu_basla():
        return
    c = o["canavar"]
    hizli = o["hizli_tur"] > 0
    vurus_sayisi = 2 if hizli else 1

    for i in range(vurus_sayisi):
        if c["can"] <= 0:
            break
        vurus = random.randint(o["min_vurus"], o["max_vurus"]) + o["kilic"] * 3
        if o["kalinti"] == "guc":
            vurus += 2
        krit = random.randint(1, 100) <= o["kritik sans"]
        if krit:
            vurus *= 2
            yaz("KRİTİK VURUŞ!")
        if c["ad"] == "İskelet":
            vurus = max(1, vurus - 4)
        c["can"] -= vurus
        o["c_sallan"] = 12
        if ATTACK_FRAMES:
            o["efekt"] = {"kare": 0, "bekle": 0, "merkez": (600, 280)}
        ucan_ekle(("KRİTİK! " if krit else "") + "-" + str(vurus), 600, 150,
                  (255, 220, 80) if krit else (255, 255, 255))
        yaz("Vurdun! " + c["ad"] + " " + str(vurus) + " hasar aldı.")

    if hizli:
        o["hizli_tur"] -= 1
        if o["hizli_tur"] > 0:
            yaz("Hızlı vuruş etkisi: " + str(o["hizli_tur"]) + " saldırı turu kaldı.")
        else:
            yaz("Hızlı vuruş etkisi sona erdi.")

    if c["can"] <= 0:
        if c["ad"] == "Ejderha":
            kazanc = random.randint(60, 90)
        elif c["ad"] in ("Taş Golem", "Gölge Şövalye"):
            kazanc = random.randint(35, 55)
        else:
            kazanc = random.randint(10, 30)
        kazanc = altin_kazandir(kazanc)
        yaz(c["ad"] + " yenildi! " + str(kazanc) + " altın düşürdü.")
        ucan_ekle("+" + str(kazanc) + " altın", 600, 120, (255, 215, 0))
        o["canavar"] = None
        o["zehirli_tur"] = 0
        o["olay"] = "bos"
        if o["oda"] == TOPLAM_ODA:
            bitir(True)
    else:
        canavar_vurur()


def savun():
    if o["canavar"] is None or not zehir_turu_basla():
        return
    yaz("Savunmaya geçtin!")
    o["savunuyor"] = True
    canavar_vurur()


def kac():
    if not zehir_turu_basla():
        return
    if random.randint(1, 100) <= 40:
        yaz("Kaçmayı başardın!")
        o["canavar"] = None
        o["zehirli_tur"] = 0
        o["olay"] = "bos"
    else:
        yaz("Kaçamadın!")
        canavar_vurur()


def sandik_odul_al(indeks):
    odul = o["sandik_secimleri"][indeks]
    if odul == "altin":
        miktar = random.randint(15, 40)
        miktar = altin_kazandir(miktar)
        yaz("Sandıktan " + str(miktar) + " altın aldın.")
        ucan_ekle("+" + str(miktar) + " altın", 600, 250, (255, 215, 0))
    else:
        o["envanter"][odul] += 1
        adlar = {"can": "Can iksiri", "hiz": "Hızlı vuruş iksiri",
                 "kacinma": "Kaçınma iksiri"}
        yaz("Sandıktan " + adlar[odul] + " aldın. Envanterine eklendi.")
    o["sandik_secimleri"] = None
    o["olay"] = "bos"


def envanter_ac_kapat():
    if o["son"] is None and o["olay"] not in ("sifaci", "gezgin", "gizli", "kalinti") and o["sandik_secimleri"] is None and o["kalinti_secimleri"] is None and not o["dukkan"]:
        o["envanter_acik"] = not o["envanter_acik"]


def envanter_kullan(tur):
    if o["envanter"][tur] <= 0:
        yaz("Bu iksir envanterinde yok.")
        return
    if tur == "can" and o["can"] >= o["maks_can"]:
        yaz("Canın zaten dolu; can iksirini sakladın.")
        return
    if tur in ("hiz", "kacinma") and o["canavar"] is None:
        yaz("Hızlı vuruş ve kaçınma iksirleri sadece savaşta kullanılabilir.")
        return
    if o["canavar"] is not None and not zehir_turu_basla():
        return

    o["envanter"][tur] -= 1
    if tur == "can":
        onceki_can = o["can"]
        o["can"] = min(o["can"] + 40, o["maks_can"])
        iyilesen = o["can"] - onceki_can
        yaz("Can iksiri kullandın: +" + str(iyilesen) + " can.")
        ucan_ekle("+" + str(iyilesen), 200, 250, (120, 255, 140))
        if o["canavar"]:
            canavar_vurur()
    elif tur == "hiz":
        o["hizli_tur"] = 3
        yaz("Hızlı vuruş! Sonraki 3 saldırı turunda iki kez vuracaksın.")
        canavar_vurur()
    else:
        o["kacinma_tur"] = 3
        yaz("Kaçınma hazır! Sonraki 3 düşman saldırısını atlatabilirsin.")
        canavar_vurur()



def ekipman_al(tur):
    seviye = o[tur]
    if seviye >= 3:
        yaz("Bu ekipman en yüksek seviyede.")
        return
    fiyat = (30 if tur == "kilic" else 25) + seviye * 20
    if o["altin"] < fiyat:
        yaz("Yeterli altının yok. Gereken: " + str(fiyat) + " altın.")
        return
    o["altin"] -= fiyat
    o[tur] += 1
    if tur == "kilic":
        yaz("Kılıcını geliştirdin! Vuruş gücün +3 oldu.")
    else:
        yaz("Zırhını geliştirdin! Gelen hasar 1 azalacak.")


def sifaci_sec(kabul):
    if kabul:
        if o["altin"] < 10:
            yaz("Şifacıya yetecek altının yok. Teklif hâlâ geçerli.")
            return
        onceki_can = o["can"]
        o["altin"] -= 10
        o["can"] = min(o["can"] + 30, o["maks_can"])
        iyilesen = o["can"] - onceki_can
        yaz("Şifacıya 10 altın verdin. " + str(iyilesen) + " can yeniledin.")
        ucan_ekle("+" + str(iyilesen) + " can", 200, 250, (120, 255, 140))
    else:
        yaz("Şifacının teklifini reddettin.")
    o["olay"] = "bos"


def gezgin_sec(secim):
    if secim == "iksir":
        tur = random.choice(["can", "hiz", "kacinma"])
        o["envanter"][tur] += 1
        adlar = {"can": "Can iksiri", "hiz": "Hızlı vuruş iksiri",
                 "kacinma": "Kaçınma iksiri"}
        yaz("Gezgin sana rastgele " + adlar[tur] + " verdi!")
    else:
        miktar = random.randint(12, 24)
        miktar = altin_kazandir(miktar)
        yaz("Gezgin sana " + str(miktar) + " altın verdi!")
    o["olay"] = "bos"


def gizli_oda_sec(secim):
    if secim == "ara":
        if o["kalinti"] is None:
            oduller = ["altin", "iksir", "iyilesme", "kalinti"]
            agirliklar = [30, 20, 25, 25]
        else:
            oduller = ["altin", "iksir", "iyilesme"]
            agirliklar = [40, 25, 35]
        odul = random.choices(oduller, weights=agirliklar, k=1)[0]
        if odul == "kalinti":
            o["kalinti_secimleri"] = ["guc", "koruma", "sans"]
            o["olay"] = "kalinti"
            yaz("Gizli odada üç kalıntı buldun. Yalnızca birini seçebilirsin!")
            return
        if odul == "altin":
            miktar = altin_kazandir(random.randint(25, 45))
            yaz("Gizli odada " + str(miktar) + " altın buldun!")
        elif odul == "iksir":
            tur = random.choice(["can", "hiz", "kacinma"])
            o["envanter"][tur] += 1
            adlar = {"can": "Can iksiri", "hiz": "Hızlı vuruş iksiri",
                     "kacinma": "Kaçınma iksiri"}
            yaz("Gizli odada " + adlar[tur] + " buldun!")
        else:
            onceki_can = o["can"]
            o["can"] = min(o["can"] + 25, o["maks_can"])
            yaz("Gizli odadaki pınar " + str(o["can"] - onceki_can) + " can yeniledi!")
    else:
        yaz("Gizli odayı araştırmadan yoluna devam ettin.")
    o["olay"] = "bos"


def kalinti_sec(indeks):
    secilen = o["kalinti_secimleri"][indeks]
    o["kalinti"] = secilen
    adlar = {"guc": "Güç Rünü", "koruma": "Koruyucu Rün", "sans": "Şanslı Para"}
    aciklamalar = {"guc": "Her saldırına +2 hasar.",
                   "koruma": "Gelen her vuruştan 1 hasar azaltır.",
                   "sans": "Bulduğun altınlara +10 ekler."}
    yaz(adlar[secilen] + " seçtin! " + aciklamalar[secilen])
    o["kalinti_secimleri"] = None
    o["olay"] = "bos"


def dukkan_ac():
    if o["son"] is None and o["canavar"] is None and o["olay"] not in ("sifaci", "gezgin", "gizli", "kalinti"):
        o["dukkan"] = True
        yaz("Dükkan açıldı. Kılıç için 1, zırh için 2; kapatmak için Esc.")


def ilerle_veya_yeniden():
    if o["son"] is not None:
        yeni_oyun(o["sinif"], o["zorluk"])
    else:
        ilerle()


def aktifler():
    savasta = o["canavar"] is not None and o["son"] is None
    return [
        savasta,
        savasta,
        savasta and o["canavar"]["kacabilir"],
        o["son"] is None,
        o["son"] is not None or (not savasta and o["olay"] not in ("sifaci", "gezgin", "gizli", "kalinti")
                                  and o["sandik_secimleri"] is None
                                  and o["kalinti_secimleri"] is None
                                  and not o["envanter_acik"] and not o["dukkan"]),
    ]


def vurus_efekti_ciz():
    efekt = o.get("efekt")
    if efekt is None or not ATTACK_FRAMES:
        return
    kare_no = efekt["kare"]
    if kare_no >= len(ATTACK_FRAMES):
        o["efekt"] = None
        return
    sprite_ciz(ATTACK_FRAMES[kare_no], efekt["merkez"], 96)
    efekt["bekle"] += 1
    if efekt["bekle"] >= 3:
        efekt["bekle"] = 0
        efekt["kare"] += 1


# ------------------------------------------------------------
#  BUTONLAR
# ------------------------------------------------------------
BUTONLAR = [
    (pygame.Rect(530, 393, 125, 58), "Saldır", "[1 / A]", (200, 70, 80)),
    (pygame.Rect(665, 393, 125, 58), "Savun", "[2 / S]", (80, 120, 200)),
    (pygame.Rect(530, 458, 125, 58), "Kaç", "[3 / K]", (220, 140, 60)),
    (pygame.Rect(665, 458, 125, 58), "Çanta", "[4 / I]", (70, 170, 90)),
    (pygame.Rect(530, 523, 260, 58), "İlerle", "[5 / Enter]", (70, 120, 210)),
]
EYLEMLER = [saldir, savun, kac, envanter_ac_kapat, ilerle_veya_yeniden]


def buton_ciz(i, aktif):
    rect, ad, tus, renk = BUTONLAR[i]
    if i == 4 and o["son"] is not None:
        ad = "Yeniden Oyna"
    fare_ustunde = rect.collidepoint(pygame.mouse.get_pos())
    if not aktif:
        renk = (70, 70, 80)
    elif fare_ustunde:
        renk = tuple(min(c + 35, 255) for c in renk)
    renk_kutusu = ("saldir", "savun", "kac", "canta", "ilerle")[i]
    pixel_buton_ciz(rect, renk, renk_kutusu)
    ikon_adi = ("kilic", "zirh", "bot", "canta", "gir")[i]
    ikon_ciz(ikon_adi, (rect.x + 8, rect.centery - 13), 26)
    yazi(ad, F_ORTA, (255, 255, 255) if aktif else (140, 140, 150),
         (rect.centerx + 10, rect.centery - 8), True)
    yazi(tus, F_MINIK, (230, 230, 240) if aktif else (120, 120, 130),
         (rect.centerx, rect.centery + 20), True)


def bar_ciz(x, y, w, h, oran, renk):
    oran = max(0, min(1, oran))
    pygame.draw.rect(ekran, (20, 20, 30), (x, y, w, h), border_radius=6)
    if oran > 0:
        pygame.draw.rect(ekran, renk, (x, y, int(w * oran), h), border_radius=6)
    pygame.draw.rect(ekran, (255, 255, 255), (x, y, w, h), 2, border_radius=6)


# ------------------------------------------------------------
#  ANA DÖNGÜ
# ------------------------------------------------------------
# Önce macera, sonra zorluk ve sınıf seçilir.
def macera_menusu():
    macera_kartlari = [
        (pygame.Rect(55, 210, 220, 190), "Zindan Macerası", "Şimdi oynanabilir"),
        (pygame.Rect(290, 210, 220, 190), "Macera 2", "Yakında"),
        (pygame.Rect(525, 210, 220, 190), "Macera 3", "Yakında"),
    ]
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_1:
                return
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if macera_kartlari[0][0].collidepoint(e.pos):
                    return

        ekran.blit(ARKA, (0, 0))
        ekran.fill((18, 18, 28), (0, 380, W, 220))
        yazi("MACERA SEÇ", F_BUYUK, (255, 220, 130), (W // 2, 125), True)
        for i, (kart, ad, bilgi) in enumerate(macera_kartlari):
            renk = (65, 80, 105) if i == 0 else (48, 48, 58)
            yazi_renk = (255, 255, 255) if i == 0 else (155, 155, 165)
            panel_ciz(kart, renk, (230, 195, 115) if i == 0 else (95, 95, 105))
            yazi("[1] " + ad if i == 0 else ad, F_ORTA, yazi_renk,
                 (kart.centerx, 270), True)
            yazi(bilgi, F_KUCUK, yazi_renk, (kart.centerx, 320), True)
        yazi("Zindan Macerası'nı seçmek için karta tıkla veya 1'e bas.",
             F_KUCUK, (235, 235, 245), (W // 2, 470), True)
        saat.tick(60)
        pygame.display.flip()


def zorluk_menusu():
    zorluk_kartlari = [
        (pygame.Rect(180, 175, 440, 75), "Esir", "Kolay - daha az can ve hasar"),
        (pygame.Rect(180, 270, 440, 75), "Maceracı", "Normal - önerilen denge"),
        (pygame.Rect(180, 365, 440, 75), "Bilgili", "Zor - daha dayanıklı ve sert düşmanlar"),
    ]
    tuslar = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return None
                if e.key in tuslar:
                    return zorluk_kartlari[tuslar[e.key]][1]
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for kart, ad, aciklama in zorluk_kartlari:
                    if kart.collidepoint(e.pos):
                        return ad

        ekran.blit(ARKA, (0, 0))
        ekran.fill((18, 18, 28), (0, 380, W, 220))
        yazi("ZORLUK SEÇ", F_BUYUK, (255, 220, 130), (W // 2, 105), True)
        for i, (kart, ad, aciklama) in enumerate(zorluk_kartlari):
            panel_ciz(kart, (55, 48, 72), (220, 190, 120))
            yazi("[" + str(i + 1) + "] " + ad, F_ORTA,
                 (255, 225, 150), (kart.centerx, kart.centery - 11), True)
            yazi(aciklama, F_MINIK, (220, 220, 235),
                 (kart.centerx, kart.centery + 17), True)
        yazi("Geri dönmek için Esc'e bas.", F_KUCUK,
             (235, 235, 245), (W // 2, 490), True)
        saat.tick(60)
        pygame.display.flip()


zorluk_secimi = None
while zorluk_secimi is None:
    macera_menusu()
    zorluk_secimi = zorluk_menusu()

sinif_kartlari = [
    (pygame.Rect(65, 190, 210, 220), "Savaşçı", "120 can", "Dengeli ve dayanıklı"),
    (pygame.Rect(295, 190, 210, 220), "Okçu", "95 can", "Daha yüksek normal vuruş"),
    (pygame.Rect(525, 190, 210, 220), "Büyücü", "85 can", "En yüksek kritik şansı"),
]
sinif_tuslari = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
sinif_secimi = None
while sinif_secimi is None:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and e.key in sinif_tuslari:
            sinif_secimi = sinif_kartlari[sinif_tuslari[e.key]][1]
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for kart, ad, aciklama, detay in sinif_kartlari:
                if kart.collidepoint(e.pos):
                    sinif_secimi = ad

    ekran.blit(ARKA, (0, 0))
    ekran.fill((18, 18, 28), (0, 380, W, 220))
    yazi("ZİNDAN MACERASI - SINIFINI SEÇ", F_ORTA, (255, 220, 130), (W // 2, 115), True)
    for i, (kart, ad, aciklama, detay) in enumerate(sinif_kartlari):
        panel_ciz(kart, (55, 48, 72), (220, 190, 120))
        sinif_sprite = KAHRAMAN_SPRITELERI.get(ad)
        if sinif_sprite is not None:
            sprite_ciz(sinif_sprite, (kart.centerx, 255), 76)
        yazi("[" + str(i + 1) + "] " + ad, F_ORTA, (255, 225, 150), (kart.centerx, 310), True)
        yazi(aciklama, F_KUCUK, (255, 255, 255), (kart.centerx, 350), True)
        for satir_no, satir in enumerate(sar(detay, F_KUCUK, 180)):
            yazi(satir, F_KUCUK, (205, 205, 220), (kart.centerx, 375 + satir_no * 20), True)
    yazi("Seçmek için karta tıkla veya 1, 2, 3 tuşuna bas.", F_KUCUK,
         (235, 235, 245), (W // 2, 470), True)
    saat.tick(60)
    pygame.display.flip()

yeni_oyun(sinif_secimi, zorluk_secimi)

while True:
    aktif = aktifler()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if o["kalinti_secimleri"] is not None:
                for i in range(3):
                    if pygame.Rect(105 + i * 205, 250, 180, 100).collidepoint(e.pos):
                        kalinti_sec(i)
            elif o["envanter_acik"]:
                for i, tur in enumerate(["can", "hiz", "kacinma"]):
                    rect = pygame.Rect(105 + i * 205, 250, 180, 100)
                    if rect.collidepoint(e.pos):
                        envanter_kullan(tur)
                        o["envanter_acik"] = False
                if pygame.Rect(345, 365, 110, 38).collidepoint(e.pos):
                    o["envanter_acik"] = False
            elif o["sandik_secimleri"] is not None:
                for i in range(3):
                    if pygame.Rect(105 + i * 205, 250, 180, 100).collidepoint(e.pos):
                        sandik_odul_al(i)
            elif o["olay"] == "gizli":
                if pygame.Rect(235, 265, 160, 58).collidepoint(e.pos):
                    gizli_oda_sec("ara")
                elif pygame.Rect(405, 265, 160, 58).collidepoint(e.pos):
                    gizli_oda_sec("gec")
            elif o["olay"] == "gezgin":
                if pygame.Rect(235, 265, 160, 58).collidepoint(e.pos):
                    gezgin_sec("iksir")
                elif pygame.Rect(405, 265, 160, 58).collidepoint(e.pos):
                    gezgin_sec("altin")
            elif o["olay"] == "sifaci":
                if pygame.Rect(235, 265, 160, 58).collidepoint(e.pos):
                    sifaci_sec(True)
                elif pygame.Rect(405, 265, 160, 58).collidepoint(e.pos):
                    sifaci_sec(False)
            elif o["dukkan"]:
                if pygame.Rect(235, 250, 160, 54).collidepoint(e.pos):
                    ekipman_al("kilic")
                elif pygame.Rect(405, 250, 160, 54).collidepoint(e.pos):
                    ekipman_al("zirh")
                elif pygame.Rect(345, 320, 110, 42).collidepoint(e.pos):
                    o["dukkan"] = False
            else:
                for i, b in enumerate(BUTONLAR):
                    if b[0].collidepoint(e.pos) and aktif[i]:
                        EYLEMLER[i]()
        if e.type == pygame.KEYDOWN:
            if o["kalinti_secimleri"] is not None:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    kalinti_sec(e.key - pygame.K_1)
            elif o["envanter_acik"]:
                if e.key == pygame.K_1:
                    envanter_kullan("can")
                    o["envanter_acik"] = False
                elif e.key == pygame.K_2:
                    envanter_kullan("hiz")
                    o["envanter_acik"] = False
                elif e.key == pygame.K_3:
                    envanter_kullan("kacinma")
                    o["envanter_acik"] = False
                elif e.key in (pygame.K_ESCAPE, pygame.K_i, pygame.K_4):
                    o["envanter_acik"] = False
            elif o["sandik_secimleri"] is not None:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    sandik_odul_al(e.key - pygame.K_1)
            elif o["olay"] == "gizli":
                if e.key == pygame.K_1:
                    gizli_oda_sec("ara")
                elif e.key == pygame.K_2 or e.key == pygame.K_ESCAPE:
                    gizli_oda_sec("gec")
            elif o["olay"] == "gezgin":
                if e.key == pygame.K_1:
                    gezgin_sec("iksir")
                elif e.key == pygame.K_2 or e.key == pygame.K_ESCAPE:
                    gezgin_sec("altin")
            elif o["olay"] == "sifaci":
                if e.key == pygame.K_1:
                    sifaci_sec(True)
                elif e.key == pygame.K_2 or e.key == pygame.K_ESCAPE:
                    sifaci_sec(False)
            elif o["dukkan"]:
                if e.key == pygame.K_1:
                    ekipman_al("kilic")
                elif e.key == pygame.K_2:
                    ekipman_al("zirh")
                elif e.key == pygame.K_ESCAPE:
                    o["dukkan"] = False
            elif e.key == pygame.K_e:
                dukkan_ac()
            else:
                tuslar = {
                                pygame.K_1: 0, pygame.K_a: 0,
                pygame.K_2: 1, pygame.K_s: 1,
                pygame.K_3: 2, pygame.K_k: 2,
                pygame.K_4: 3, pygame.K_i: 3,
                pygame.K_5: 4, pygame.K_SPACE: 4, pygame.K_RETURN: 4,
            }
                if e.key in tuslar and aktif[tuslar[e.key]]:
                    EYLEMLER[tuslar[e.key]]()

    aktif = aktifler()

    # --- sahne ---
    ekran.blit(arka_plan_yap(o["oda"]), (0, 0))
    mesale(80)
    mesale(720)

    if o["olay"] == "giris":
        kapi_ciz(600, 365)
    elif o["olay"] == "sandik":
        sandik_ciz(600, 365)
    elif o["olay"] == "tuzak":
        tuzak_ciz(600, 365)
    elif o["olay"] == "sifaci":
        sifaci_ciz(600, 365)
    elif o["olay"] == "gezgin":
        gezgin_ciz(600, 365)
    elif o["olay"] == "gizli":
        gizli_gecit_ciz(600, 365)
    elif o["olay"] == "kalinti":
        if not sprite_ciz(IKONLAR.get("kalinti"), (600, 315), 72):
            pygame.draw.circle(ekran, (100, 75, 140), (600, 315), 46)
            pygame.draw.circle(ekran, (210, 190, 255), (600, 315), 30, 3)
            pygame.draw.polygon(ekran, (180, 150, 235), [(600, 285), (620, 315), (600, 345), (580, 315)])

    kx = 200
    if o["k_sallan"] > 0:
        kx += random.randint(-7, 7)
        o["k_sallan"] -= 1
    kahraman_sprite = KAHRAMAN_SPRITELERI.get(o["sinif"])
    if kahraman_sprite is not None:
        kahraman_sprite = piksel_buyut(kahraman_sprite, (112, 112))
    else:
        kahraman_sprite = KAHRAMAN
    ekran.blit(kahraman_sprite, kahraman_sprite.get_rect(midbottom=(kx, 372)))

    c = o["canavar"]
    if c:
        cx = 600
        if o["c_sallan"] > 0:
            cx += random.randint(-8, 8)
            o["c_sallan"] -= 1
        resim = CANAVAR_RESIM[c["ad"]]
        ekran.blit(resim, resim.get_rect(midbottom=(cx, 378)))

    vurus_efekti_ciz()

    # --- ÜST BİLGİ ---
    yazi(o["isim"] if "isim" in o else "Kahraman", F_KUCUK, (255, 255, 255), (20, 12))
    renk = (80, 200, 100) if o["can"] > o["maks_can"] * 0.5 else (230, 190, 60) if o["can"] > o["maks_can"] * 0.25 else (220, 60, 60)
    ikon_ciz("kalp", (18, 34), 22)
    bar_ciz(44, 36, 222, 20, o["can"] / o["maks_can"], renk)
    yazi(str(o["can"]) + " / " + str(o["maks_can"]), F_MINIK, (255, 255, 255), (155, 46), True)
    ikon_ciz("altin", (18, 61), 21)
    yazi("Altın: " + str(o["altin"]) + "    Envanter: I", F_KUCUK,
         (255, 220, 120), (44, 62))
    ikon_ciz("can", (20, 82), 18)
    yazi(str(o["envanter"]["can"]), F_MINIK, (210, 235, 210), (41, 83))
    ikon_ciz("hiz", (78, 82), 18)
    yazi(str(o["envanter"]["hiz"]), F_MINIK, (210, 235, 210), (99, 83))
    ikon_ciz("kacinma", (137, 82), 18)
    yazi(str(o["envanter"]["kacinma"]), F_MINIK, (210, 235, 210), (158, 83))
    etki_yazi = "Kılıç +" + str(o["kilic"] * 3) + "  Zırh -" + str(o["zirh"]) + "  Dükkan: E"
    if o["hizli_tur"] > 0:
        etki_yazi += "  Hızlı: " + str(o["hizli_tur"])
    if o["kacinma_tur"] > 0:
        etki_yazi += "  Kaçınma: " + str(o["kacinma_tur"])
    kalinti_adlari = {"guc": "Güç Rünü", "koruma": "Koruyucu Rün", "sans": "Şanslı Para"}
    if o["kalinti"] is not None:
        etki_yazi += "  " + kalinti_adlari[o["kalinti"]]
    if o["zehirli_tur"] > 0:
        etki_yazi += "  Zehir: " + str(o["zehirli_tur"])
    yazi(etki_yazi, F_MINIK, (210, 210, 230), (20, 105))
    yazi("ODA " + str(o["oda"]) + " / " + str(TOPLAM_ODA), F_ORTA, (200, 170, 255), (W // 2, 25), True)
    yazi("Zorluk: " + o["zorluk"], F_MINIK, (215, 215, 230), (W // 2, 51), True)

    if c:
        canavar_adi = c["ad"]
        if c["ad"] in ("Taş Golem", "Gölge Şövalye", "Ejderha"):
            canavar_adi = "PATRON: " + c["ad"]
        yazi(canavar_adi, F_KUCUK, (255, 140, 140), (520, 12))
        bar_ciz(520, 36, 260, 20, c["can"] / c["maks"], (210, 60, 60))
        yazi(str(max(c["can"], 0)) + " / " + str(c["maks"]), F_MINIK, (255, 255, 255), (650, 46), True)

    # --- uçan yazılar ---
    for u in o["ucan"][:]:
        u[2] -= 1
        u[4] -= 1
        yazi(u[0], F_ORTA, u[3], (u[1], u[2]), True)
        if u[4] <= 0:
            o["ucan"].remove(u)

    # --- bitiş perdesi ---
    if o["son"]:
        perde = pygame.Surface((W, 380), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 150))
        ekran.blit(perde, (0, 0))
        if o["son"] == "kazandi":
            yazi("ZAFER!", F_BUYUK, (255, 215, 0), (W // 2, 160), True)
            yazi("Zindandan çıktın! Toplam altın: " + str(o["altin"]),
                 F_ORTA, (255, 255, 255), (W // 2, 220), True)
        else:
            yazi("OYUN BİTTİ", F_BUYUK, (230, 70, 70), (W // 2, 160), True)
            yazi(str(o["oda"]) + ". odada can verdin. Altın: " + str(o["altin"]),
                 F_ORTA, (255, 255, 255), (W // 2, 220), True)

    # --- alt panel ---
    pygame.draw.rect(ekran, (18, 18, 28), (0, 380, W, 220))
    pygame.draw.line(ekran, (120, 100, 160), (0, 380), (W, 380), 3)
    panel_ciz((10, 392, 505, 198), (10, 10, 18))

    satirlar = []
    for m in o["log"]:
        satirlar += sar(m, F_KUCUK, 480)
    satirlar = satirlar[-8:]
    for i, s in enumerate(satirlar):
        renk = (255, 255, 255) if i == len(satirlar) - 1 else (150, 150, 170)
        yazi(s, F_KUCUK, renk, (22, 400 + i * 23))

    for i in range(5):
        buton_ciz(i, aktif[i])

    if o["sandik_secimleri"] is not None:
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 190))
        ekran.blit(perde, (0, 0))
        panel_ciz((75, 185, 650, 220), (55, 43, 32), (235, 190, 90))
        yazi("SANDIKTAN BİR ÖDÜL SEÇ", F_ORTA, (255, 220, 130), (400, 215), True)
        adlar = {"can": "Can iksiri +40", "hiz": "Hızlı vuruş",
                 "kacinma": "Kaçınma", "altin": "Altın (daha sık)"}
        odul_ikonlari = {"can": "can", "hiz": "hiz", "kacinma": "kacinma", "altin": "altin"}
        for i, odul in enumerate(o["sandik_secimleri"]):
            rect = pygame.Rect(105 + i * 205, 250, 180, 100)
            panel_ciz(rect, (95, 75, 45), (255, 220, 130))
            ikon_ciz(odul_ikonlari[odul], (rect.x + 10, rect.y + 28), 36)
            yazi("[" + str(i + 1) + "] " + adlar[odul], F_MINIK,
                 (255, 255, 255), (rect.centerx + 20, 280), True)
            if odul == "hiz":
                yazi("3 saldırı turu çift vuruş", F_MINIK, (220, 235, 220), (rect.centerx, 322), True)
            elif odul == "kacinma":
                yazi("3 düşman saldırısından kaçın", F_MINIK, (220, 235, 220), (rect.centerx, 322), True)
            elif odul == "altin":
                yazi("15-40 altın (sık çıkar)", F_MINIK, (255, 230, 150), (rect.centerx, 322), True)
            else:
                yazi("Anında 40 cana kadar", F_MINIK, (220, 235, 220), (rect.centerx, 322), True)

    if o["envanter_acik"]:
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 190))
        ekran.blit(perde, (0, 0))
        panel_ciz((75, 185, 650, 235), (42, 50, 48), (150, 210, 160))
        yazi("ENVANTER - KULLANMAK İÇİN SEÇ", F_ORTA, (190, 245, 180), (400, 215), True)
        envanter_adlari = [("can", "Can iksiri +40"), ("hiz", "Hızlı vuruş"),
                           ("kacinma", "Kaçınma iksiri")]
        for i, (tur, ad) in enumerate(envanter_adlari):
            rect = pygame.Rect(105 + i * 205, 250, 180, 100)
            renk = (65, 115, 85) if o["envanter"][tur] > 0 else (75, 75, 82)
            panel_ciz(rect, renk, (220, 230, 210))
            ikon_ciz(tur, (rect.x + 14, rect.y + 28), 36)
            yazi("[" + str(i + 1) + "] " + ad, F_MINIK,
                 (255, 255, 255), (rect.centerx + 20, 280), True)
            yazi("Adet: " + str(o["envanter"][tur]), F_KUCUK,
                 (255, 230, 150), (rect.centerx + 20, 315), True)
        yazi("Kapat: Esc veya I", F_MINIK, (230, 230, 235), (400, 385), True)

    if o["kalinti_secimleri"] is not None:
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 195))
        ekran.blit(perde, (0, 0))
        panel_ciz((75, 185, 650, 220), (48, 40, 65), (205, 175, 245))
        yazi("BİR KALINTI SEÇ - MACERA BOYUNCA SENİNLE", F_ORTA,
             (225, 205, 255), (400, 215), True)
        secenekler = [
            ("Güç Rünü", "Her saldırıya +2 hasar"),
            ("Koruyucu Rün", "Gelen vuruş -1 hasar"),
            ("Şanslı Para", "Bulduğun altın +10"),
        ]
        for i, (ad, bilgi) in enumerate(secenekler):
            rect = pygame.Rect(105 + i * 205, 250, 180, 100)
            panel_ciz(rect, (85, 67, 110), (220, 200, 255))
            ikon_ciz("kilic" if i == 0 else "zirh" if i == 1 else "altin",
                     (rect.x + 12, rect.y + 30), 34)
            yazi("[" + str(i + 1) + "] " + ad, F_MINIK,
                 (255, 255, 255), (rect.centerx + 20, 285), True)
            yazi(bilgi, F_MINIK, (230, 220, 245), (rect.centerx + 20, 320), True)

    if o["olay"] == "gizli":
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 185))
        ekran.blit(perde, (0, 0))
        panel_ciz((190, 185, 420, 190), (42, 38, 54), (180, 155, 215))
        yazi("GİZLİ ODA", F_ORTA, (220, 200, 255), (400, 215), True)
        yazi("İçeride rastgele bir hazine ya da iyileştirici pınar olabilir.", F_MINIK,
             (255, 255, 255), (400, 245), True)
        pixel_buton_ciz((235, 265, 160, 58), (90, 125, 75), "ilerle")
        pixel_buton_ciz((405, 265, 160, 58), (90, 85, 105), "kac")
        yazi("Araştır [1]", F_KUCUK, (255, 255, 255), (315, 294), True)
        yazi("Geç [2]", F_KUCUK, (255, 255, 255), (485, 294), True)

    if o["olay"] == "gezgin":
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 185))
        ekran.blit(perde, (0, 0))
        panel_ciz((190, 185, 420, 190), (42, 48, 64), (160, 185, 230))
        yazi("GEZGİNİN TEKLİFİ", F_ORTA, (200, 220, 255), (400, 215), True)
        yazi("Bir ödül seç: rastgele iksir ya da altın.", F_KUCUK,
             (255, 255, 255), (400, 245), True)
        pixel_buton_ciz((235, 265, 160, 58), (65, 115, 85), "ilerle")
        pixel_buton_ciz((405, 265, 160, 58), (135, 100, 55), "kac")
        yazi("Rastgele iksir [1]", F_MINIK, (255, 255, 255), (315, 294), True)
        yazi("Altın [2]", F_KUCUK, (255, 255, 255), (485, 294), True)

    if o["olay"] == "sifaci":
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 185))
        ekran.blit(perde, (0, 0))
        panel_ciz((190, 185, 420, 190), (42, 50, 48), (150, 210, 160))
        yazi("ŞİFACININ TEKLİFİ", F_ORTA, (190, 245, 180), (400, 215), True)
        yazi("10 altın ver, en fazla 30 can yenile.", F_KUCUK,
             (255, 255, 255), (400, 245), True)
        pixel_buton_ciz((235, 265, 160, 58), (65, 135, 85), "ilerle")
        pixel_buton_ciz((405, 265, 160, 58), (100, 90, 110), "kac")
        yazi("Kabul [1]", F_KUCUK, (255, 255, 255), (315, 294), True)
        yazi("Reddet [2]", F_KUCUK, (255, 255, 255), (485, 294), True)

    if o["dukkan"]:
        perde = pygame.Surface((W, H), pygame.SRCALPHA)
        perde.fill((0, 0, 0, 185))
        ekran.blit(perde, (0, 0))
        panel_ciz((190, 185, 420, 205), (42, 35, 58), (220, 190, 120))
        yazi("EKİPMAN DÜKKANI", F_ORTA, (255, 220, 130), (400, 212), True)
        kilic_fiyat = 30 + o["kilic"] * 20
        zirh_fiyat = 25 + o["zirh"] * 20
        kilic_yazi = "Kılıç +3 | " + ("Maksimum" if o["kilic"] >= 3 else str(kilic_fiyat) + " altın")
        zirh_yazi = "Zırh -1 | " + ("Maksimum" if o["zirh"] >= 3 else str(zirh_fiyat) + " altın")
        pixel_buton_ciz((235, 250, 160, 54), (150, 80, 65), "saldir")
        pixel_buton_ciz((405, 250, 160, 54), (65, 115, 90), "canta")
        ikon_ciz("kilic", (245, 263), 28)
        ikon_ciz("zirh", (415, 263), 28)
        yazi(kilic_yazi, F_KUCUK, (255, 255, 255), (330, 277), True)
        yazi(zirh_yazi, F_KUCUK, (255, 255, 255), (500, 277), True)
        pixel_buton_ciz((345, 320, 110, 42), (80, 85, 115), "ilerle")
        yazi("Kapat [Esc]", F_MINIK, (255, 255, 255), (400, 341), True)

    pygame.display.flip()
    saat.tick(60)
