import pygame
import sys
import os
import math
import random
import io

import platform
import subprocess
import requests
from player import Oyuncu
from world import Zemin, Platform 
from dusmanlar.topatan import Dusman
from dusmanlar.ari import Ari
from database import Veritabani

pygame.init()

res_listesi = [(1000, 700), (1280, 720), (1366, 768)]
res_index = 0
GENISLIK, YUKSEKLIK = res_listesi[res_index]
sfx_vol = 0.50 

ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("Gladiator")
saat = pygame.time.Clock()

font_skor = pygame.font.Font(None, 32)
font_buyuk = pygame.font.Font(None, 74)

db = Veritabani()

kilic_sesi = None
hasar_sesi = None
zipla_sesi = None
simsek_sesi = None 
yurume_sesleri = []

pygame.mixer.init()

try:
    kilic_sesi = pygame.mixer.Sound(os.path.join("assets", "sesler", "kilic.wav"))
    hasar_sesi = pygame.mixer.Sound(os.path.join("assets", "sesler", "hasaraldi.ogg"))
    zipla_sesi = pygame.mixer.Sound(os.path.join("assets", "sesler", "zipla.wav"))
    
    yol_wav = os.path.join("assets", "sesler", "simsek.wav")
    yol_ogg = os.path.join("assets", "sesler", "simsek.ogg")
    if os.path.exists(yol_wav): simsek_sesi = pygame.mixer.Sound(yol_wav)
    elif os.path.exists(yol_ogg): simsek_sesi = pygame.mixer.Sound(yol_ogg)

    yurume_sesleri = [
        pygame.mixer.Sound(os.path.join("assets", "sesler", "footstep_grass_000.ogg")),
        pygame.mixer.Sound(os.path.join("assets", "sesler", "footstep_grass_001.ogg")),
        pygame.mixer.Sound(os.path.join("assets", "sesler", "footstep_grass_002.ogg")),
        pygame.mixer.Sound(os.path.join("assets", "sesler", "footstep_grass_003.ogg")),
        pygame.mixer.Sound(os.path.join("assets", "sesler", "footstep_grass_004.ogg"))
    ]
except Exception as e:
    print(f"Ses yükleme hatası: {e}")

arka_plan = None
kullanici_adi = "" 

uzayli_portre = None
try:
    yol = os.path.join("assets", "uzayli_portre.png") 
    uzayli_portre = pygame.image.load(yol).convert_alpha()
    uzayli_portre = pygame.transform.scale(uzayli_portre, (100, 100))
except:
    uzayli_portre = pygame.Surface((100, 100))
    uzayli_portre.fill((150, 0, 150))

yerel_foto_yolu = "" 
aktif_profil_img = pygame.Surface((60, 60))
aktif_profil_img.fill((100, 100, 100))

# MAC ÇÖKMESİNİ ÖNLE
def dosya_secici():
    if platform.system() == 'Darwin':  
        script = '''
        try
            set dosya to choose file with prompt "Fotograf Sec:" of type {"public.jpeg", "public.png"}
            return POSIX path of dosya
        on error
            return ""
        end try
        '''
        try:
            res = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            return res.stdout.strip()
        except:
            return ""
    else:  
        from tkinter import filedialog, Tk
        root = Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        dosya = filedialog.askopenfilename(filetypes=[("Resim Dosyalari", "*.png *.jpg *.jpeg")])
        root.update()
        root.destroy()
        return dosya

def url_to_surface(url, boyut=(60, 60)):
    if not url or url == "default_url":
        s = pygame.Surface(boyut)
        s.fill((100, 100, 100))
        return s
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        img_data = io.BytesIO(response.content)
        img = pygame.image.load(img_data).convert_alpha()
        return pygame.transform.scale(img, boyut)
    except:
        s = pygame.Surface(boyut)
        s.fill((100, 100, 100))
        return s





def ayarlari_uygula():
    global ekran, arka_plan, GENISLIK, YUKSEKLIK
    GENISLIK, YUKSEKLIK = res_listesi[res_index]
    ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
    
    try:
        bg_temp = pygame.image.load(os.path.join("assets", "background.png")).convert()
        arka_plan = pygame.transform.scale(bg_temp, (GENISLIK, YUKSEKLIK))
    except:
        arka_plan = pygame.Surface((GENISLIK, YUKSEKLIK))
        arka_plan.fill((30, 30, 30))
        
    if kilic_sesi: kilic_sesi.set_volume(sfx_vol)
    if hasar_sesi: hasar_sesi.set_volume(sfx_vol)
    if zipla_sesi: zipla_sesi.set_volume(sfx_vol)
    if simsek_sesi: simsek_sesi.set_volume(sfx_vol) 
    for ses in yurume_sesleri:
        ses.set_volume(sfx_vol * 0.5)

    if kullanici_adi and hasattr(db, 'ayarlari_guncelle'):
        db.ayarlari_guncelle(kullanici_adi, sfx_vol, res_index)

ayarlari_uygula()

adim_sayaci = 0
son_adim_zamani = 0

oyun_durumu = "LOGIN"
sifre = ""
aktif_alan = "isim"
bildirim_mesaji = "Giris yapin veya kayit olun"
liderlik_tablosu = []
toplam_puan = 0
baslangic_zamani = 0

son_hasar_verme_zamani = 0
uzayli_mesaj_aktif = False
uzayli_mesaj_baslangic = 0
aktif_mesaj = ""

lazer_aktif = False
lazer_asama = 0 
lazer_baslangic = 0
lazer_x = 0

guncel_level = 1
son_spawn_zamani = 0

zeminler = pygame.sprite.Group()
dusmanlar = pygame.sprite.Group()
mermiler = pygame.sprite.Group()
oyuncu_grubu = pygame.sprite.GroupSingle()

def arayuz_ciz(yuzey, oyuncu_ref, guncel_puan):
    pygame.draw.rect(yuzey, (200, 0, 0), (20, 20, 200, 25))
    can_genislik = (oyuncu_ref.can / oyuncu_ref.max_can) * 200
    if can_genislik < 0: can_genislik = 0
    pygame.draw.rect(yuzey, (0, 200, 0), (20, 20, can_genislik, 25))
    pygame.draw.rect(yuzey, (255, 255, 255), (20, 20, 200, 25), 2)
    can_yazi = f"{int(oyuncu_ref.can)} / {oyuncu_ref.max_can}"
    can_surface = font_skor.render(can_yazi, True, (255, 255, 255))
    yuzey.blit(can_surface, (230, 20))
    skor_surface = font_skor.render(f"SKOR: {int(guncel_puan)}", True, (255, 215, 0))
    yuzey.blit(skor_surface, (GENISLIK - 180, 20))
    
    seviye_yazi = font_skor.render(f"LEVEL: {guncel_level}", True, (200, 200, 200))
    yuzey.blit(seviye_yazi, (GENISLIK // 2 - 40, 20))

def uzayli_mesaji_goster(yuzey, metin):
    kutu_genislik = 700
    kutu_yukseklik = 120
    x_pos = (GENISLIK - kutu_genislik) // 2
    y_pos = YUKSEKLIK - kutu_yukseklik - 20 
    
    bg_rect = pygame.Rect(x_pos, y_pos, kutu_genislik, kutu_yukseklik)
    pygame.draw.rect(yuzey, (20, 20, 30), bg_rect)
    pygame.draw.rect(yuzey, (200, 0, 0), bg_rect, 3) 
    yuzey.blit(uzayli_portre, (x_pos + 10, y_pos + 10))
    yazi_surface = font_skor.render(metin, True, (255, 215, 0))
    yuzey.blit(yazi_surface, (x_pos + 130, y_pos + 45))

def dunyayi_olustur(seviye):
    global son_hasar_verme_zamani, uzayli_mesaj_aktif, lazer_aktif, lazer_asama, arka_plan
    try:
        bg_ismi = f"background{seviye}.png" 
        bg_temp = pygame.image.load(os.path.join("assets", bg_ismi)).convert()
        arka_plan = pygame.transform.scale(bg_temp, (GENISLIK, YUKSEKLIK))
        print(f"Level {seviye} arka planı başarıyla yüklendi: {bg_ismi}")
    except Exception as e:
        print(f"Arka plan yükleme hatası (Level {seviye}): {e}")
        arka_plan = pygame.Surface((GENISLIK, YUKSEKLIK))
        arka_plan.fill((30, 30, 30))
    zeminler.empty()
    dusmanlar.empty()
    mermiler.empty()
    
    son_hasar_verme_zamani = pygame.time.get_ticks()
    uzayli_mesaj_aktif = False
    lazer_aktif = False
    lazer_asama = 0
    
    p = oyuncu_grubu.sprite
    if not p:
        p = Oyuncu(100, 300)
        oyuncu_grubu.add(p)
    
    p.rect.topleft = (100, 300)
    p.hareket.y = 0
    p.vurus_yapildi = False

    for x in range(0, GENISLIK, 70):
        zeminler.add(Zemin(x, YUKSEKLIK - 70, 70,seviye))

    if seviye == 1:
        zeminler.add(Platform(300, 500, 150, 85,seviye))
        zeminler.add(Platform(600, 350, 200, 85,seviye))
        zeminler.add(Platform(300, 250, 150, 85,seviye))
        dusmanlar.add(Dusman(800, YUKSEKLIK - 70, mermiler))
        dusmanlar.add(Ari(350, 450))
        dusmanlar.add(Ari(650, 350))
        dusmanlar.add(Ari(350, 250))

    elif seviye == 2:
        zeminler.add(Platform(150, 500, 200, 85,seviye))
        zeminler.add(Platform(450, 350, 150, 85,seviye))
        zeminler.add(Platform(700, 200, 200, 85,seviye))
        zeminler.add(Platform(150, 150, 150, 85,seviye))
        dusmanlar.add(Dusman(500, YUKSEKLIK - 70, mermiler)) 
        dusmanlar.add(Dusman(900, YUKSEKLIK - 70, mermiler)) 
        dusmanlar.add(Ari(200, 450))
        dusmanlar.add(Ari(500, 300))
        dusmanlar.add(Ari(750, 150))
        dusmanlar.add(Ari(200, 100))

    elif seviye == 3:
        zeminler.add(Platform(200, 450, 150, 85,seviye))
        zeminler.add(Platform(650, 450, 150, 85,seviye))
        zeminler.add(Platform(425, 250, 150, 85,seviye))
        dusmanlar.add(Dusman(850, YUKSEKLIK - 70, mermiler))
        dusmanlar.add(Dusman(150, YUKSEKLIK - 70, mermiler))
        dusmanlar.add(Ari(450, 200))

def skorlari_guncelle():
    global liderlik_tablosu
    liderlik_tablosu = db.en_iyi_skorlari_getir()

def buton_ciz(yuzey, metin, x, y, w, h, aktif_renk, pasif_renk):
    mouse = pygame.mouse.get_pos()
    tiklama = pygame.mouse.get_pressed()
    rect = pygame.Rect(x, y, w, h)
    renk = aktif_renk if rect.collidepoint(mouse) else pasif_renk
    pygame.draw.rect(yuzey, renk, rect, border_radius=10)
    yazi = font_skor.render(metin, True, (255, 255, 255))
    yuzey.blit(yazi, (rect.centerx - yazi.get_width()//2, rect.centery - yazi.get_height()//2))
    return rect.collidepoint(mouse) and tiklama[0] == 1

fare_basili_once = False

while True:
    fare_basili = pygame.mouse.get_pressed()[0]
    tek_tiklama = fare_basili and not fare_basili_once
    fare_basili_once = fare_basili

    simdiki_zaman = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
            
        # HEM LOGIN HEM REGISTER EKRANI İÇİN YAZI YAZMA İZNİ
        if oyun_durumu in ["LOGIN", "REGISTER"]:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_TAB:
                    aktif_alan = "sifre" if aktif_alan == "isim" else "isim"
                elif event.key == pygame.K_BACKSPACE:
                    if aktif_alan == "isim": kullanici_adi = kullanici_adi[:-1]
                    else: sifre = sifre[:-1]
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                else:
                    if event.unicode.isprintable() and len(event.unicode) > 0:
                        if aktif_alan == "isim" and len(kullanici_adi) < 15: kullanici_adi += event.unicode
                        elif aktif_alan == "sifre" and len(sifre) < 15: sifre += event.unicode
                        
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if oyun_durumu == "OYUN":
                p_gecici = oyuncu_grubu.sprite
                if p_gecici and p_gecici.hareket.y == 0:
                    if zipla_sesi: zipla_sesi.play()
                    
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if oyun_durumu == "OYUN": oyun_durumu = "PAUSE"
            elif oyun_durumu == "PAUSE": oyun_durumu = "OYUN"
            elif oyun_durumu in ["SETTINGS", "AUDIO_SETTINGS"]: oyun_durumu = "MENU"

    ekran.blit(arka_plan, (0, 0))

    #1 GİRİŞ YAPMA EKRANI
    if oyun_durumu == "LOGIN":
        baslik = font_buyuk.render("GLADIATOR - GIRIS", True, (255, 255, 255))
        ekran.blit(baslik, (GENISLIK//2 - baslik.get_width()//2, 80))
        
        c_i = (0, 255, 0) if aktif_alan == "isim" else (150, 150, 150)
        c_s = (0, 255, 0) if aktif_alan == "sifre" else (150, 150, 150)
        
        pygame.draw.rect(ekran, c_i, (GENISLIK//2-150, 180, 300, 45), 2, border_radius=5)
        pygame.draw.rect(ekran, c_s, (GENISLIK//2-150, 240, 300, 45), 2, border_radius=5)
        
        ekran.blit(font_skor.render(f"Isim: {kullanici_adi}", True, (255,255,255)), (GENISLIK//2-140, 192))
        ekran.blit(font_skor.render(f"Sifre: {'*' * len(sifre)}", True, (255,255,255)), (GENISLIK//2-140, 252))

        ekran.blit(font_skor.render(bildirim_mesaji, True, (255, 215, 0)), (GENISLIK//2 - 140, 300))

        t_isim = kullanici_adi.strip()
        t_sifre = sifre.strip()

        if buton_ciz(ekran, "GIRIS YAP", GENISLIK//2-150, 340, 300, 50, (0, 200, 0), (0, 150, 0)):
            if tek_tiklama:
                t_isim = kullanici_adi.strip()
                t_sifre = sifre.strip()
                giris_sonucu = db.giris_yap(t_isim, t_sifre)

                if giris_sonucu: # Eğer veritabanı bizi doğruladıysa
                    if isinstance(giris_sonucu, dict):
                        # 1. Ses ve ekran ayarlarını veritabanından al
                        sfx_vol = giris_sonucu.get('sfx_volume', 50) / 100.0
                        res_str = giris_sonucu.get('resolution', "1000x700")

                        # 2. İŞTE SORUNU ÇÖZEN KISIM: Önce URL'yi çekiyoruz, sonra resme çeviriyoruz.
                        linki_al = giris_sonucu.get('profil_foto_url', "default_url")
                        aktif_profil_img = url_to_surface(linki_al, (60, 60))

                        # 3. Çözünürlüğü uygula
                        try:
                            w, h = map(int, res_str.split('x'))
                            if (w, h) in res_listesi:
                                res_index = res_listesi.index((w, h))
                        except: 
                            pass
                            
                        ayarlari_uygula()

                    # 4. Oyunu menüye geçir
                    skorlari_guncelle()
                    oyun_durumu = "MENU"
                else:
                    # Giriş başarısızsa uyarı ver
                    bildirim_mesaji = "Hatali isim veya sifre!"

        if buton_ciz(ekran, "KAYIT OL", GENISLIK//2-150, 410, 300, 50, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                yerel_foto_yolu = "" # Önceki seçimleri temizle
                bildirim_mesaji = "Lutfen bilgileri girin ve foto secin"
                oyun_durumu = "REGISTER"

    # YENİ KAYIT EKRANI 
    elif oyun_durumu == "REGISTER":
        baslik = font_buyuk.render("YENI KAYIT", True, (255, 255, 255))
        ekran.blit(baslik, (GENISLIK//2 - baslik.get_width()//2, 80))
        
        c_i = (0, 255, 0) if aktif_alan == "isim" else (150, 150, 150)
        c_s = (0, 255, 0) if aktif_alan == "sifre" else (150, 150, 150)
        
        pygame.draw.rect(ekran, c_i, (GENISLIK//2-150, 180, 300, 45), 2, border_radius=5)
        pygame.draw.rect(ekran, c_s, (GENISLIK//2-150, 240, 300, 45), 2, border_radius=5)
        
        ekran.blit(font_skor.render(f"Isim: {kullanici_adi}", True, (255,255,255)), (GENISLIK//2-140, 192))
        ekran.blit(font_skor.render(f"Sifre: {'*' * len(sifre)}", True, (255,255,255)), (GENISLIK//2-140, 252))

        # FOTO SEÇME BUTONU
        if buton_ciz(ekran, "BILGISAYARDAN FOTO SEC", GENISLIK//2-150, 310, 300, 40, (100, 100, 100), (50, 50, 50)):
            if tek_tiklama:
                dosya = dosya_secici() 
                if dosya: 
                    yerel_foto_yolu = dosya
                    bildirim_mesaji = "Foto hazir! Kaydi tamamlayin."

        ekran.blit(font_skor.render(bildirim_mesaji, True, (255, 215, 0)), (GENISLIK//2 - 190, 370))

        t_isim = kullanici_adi.strip()
        t_sifre = sifre.strip()

        if buton_ciz(ekran, "KAYIT ISLEMINI TAMAMLA", GENISLIK//2-150, 420, 300, 50, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                if not yerel_foto_yolu: # FOTOĞRAF KONTROLÜ ZORUNLU
                    bildirim_mesaji = "Lutfen once fotograf secin!"
                elif len(t_isim) > 2 and len(t_sifre) > 2:
                    if db.kayit_ol(t_isim, t_sifre, yerel_foto_yolu):
                        bildirim_mesaji = "Kayit tamam! Simdi giris yapin."
                        yerel_foto_yolu = "" # Sıfırla
                        kullanici_adi = ""
                        sifre = ""
                        oyun_durumu = "LOGIN"
                    else:
                        bildirim_mesaji = "Hata veya isim alinmis!"
                else:
                    bildirim_mesaji = "Isim ve sifre cok kisa!"
                    
        if buton_ciz(ekran, "GERI DON", GENISLIK//2-150, 490, 300, 50, (200, 0, 0), (150, 0, 0)):
            if tek_tiklama:
                bildirim_mesaji = ""
                oyun_durumu = "LOGIN"

    #  MENÜ EKRANI FOTOĞRAF DEĞİŞTİRME 
    elif oyun_durumu == "MENU":
        ekran.blit(aktif_profil_img, (30, 90))
        ekran.blit(font_buyuk.render(f"Hosgeldin, {kullanici_adi}", True, (255, 215, 0)), (100, 100))
        
        if buton_ciz(ekran, "OYUNA BASLA", 100, 200, 250, 50, (0, 200, 0), (0, 150, 0)):
            if tek_tiklama:
                guncel_level = 1
                oyuncu_grubu.empty()
                dunyayi_olustur(guncel_level)
                toplam_puan = 0
                baslangic_zamani = pygame.time.get_ticks()
                oyun_durumu = "OYUN"
                
        # SONRADAN FOTOĞRAF DEĞİŞTİRME BUTONU
        if buton_ciz(ekran, "FOTOGRAFI DEGISTIR", 100, 270, 250, 50, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                yeni_foto = dosya_secici()
                if yeni_foto:
                    yeni_url = db.foto_guncelle(kullanici_adi, yeni_foto)
                    if yeni_url:
                        aktif_profil_img = url_to_surface(yeni_url) # Anında ekranda göster
                
        if buton_ciz(ekran, "AYARLAR", 100, 340, 250, 50, (100, 100, 100), (70, 70, 70)):
            if tek_tiklama:
                oyun_durumu = "SETTINGS"

        if buton_ciz(ekran, "CIKIS", 100, 410, 250, 50, (200, 0, 0), (150, 0, 0)):
            if tek_tiklama:
                pygame.quit(); sys.exit()

        pygame.draw.rect(ekran, (20, 20, 20), (600, 100, 350, 500), border_radius=15)
        pygame.draw.rect(ekran, (255, 215, 0), (600, 100, 350, 500), 2, border_radius=15)
        ekran.blit(font_skor.render("EN IYI 10 GLADYATOR", True, (255, 215, 0)), (640, 120))
        
        for i, veri in enumerate(liderlik_tablosu):
            txt = f"{i+1}. {veri['isim']} - {veri['skor']}"
            ekran.blit(font_skor.render(txt, True, (200, 200, 200)), (630, 170 + (i*40)))
            
    elif oyun_durumu == "SETTINGS":
        ekran.blit(font_buyuk.render("AYARLAR", True, (255, 255, 255)), (100, 100))
        
        res_text = f"Cozunurluk: {GENISLIK}x{YUKSEKLIK}"
        if buton_ciz(ekran, res_text, 100, 220, 400, 50, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                res_index = (res_index + 1) % len(res_listesi)
                ayarlari_uygula()

        if buton_ciz(ekran, "SES AYARLARI", 100, 290, 400, 50, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                oyun_durumu = "AUDIO_SETTINGS"

        if buton_ciz(ekran, "GERI", 100, 400, 150, 50, (150, 150, 150), (100, 100, 100)):
            if tek_tiklama:
                oyun_durumu = "MENU"

    elif oyun_durumu == "AUDIO_SETTINGS":
        ekran.blit(font_buyuk.render("SES AYARLARI", True, (255, 255, 255)), (100, 100))

        ekran.blit(font_skor.render(f"Efekt Seviyesi: %{int(sfx_vol*100)}", True, (255,255,255)), (100, 220))
        if buton_ciz(ekran, "+", 400, 215, 40, 40, (0, 200, 0), (0, 150, 0)):
            if tek_tiklama and sfx_vol <= 0.9: 
                sfx_vol += 0.1
                ayarlari_uygula()
                if kilic_sesi: kilic_sesi.play()
        if buton_ciz(ekran, "-", 450, 215, 40, 40, (200, 0, 0), (150, 0, 0)):
            if tek_tiklama and sfx_vol >= 0.1: 
                sfx_vol -= 0.1
                ayarlari_uygula()
                if kilic_sesi: kilic_sesi.play()

        if buton_ciz(ekran, "GERI", 100, 400, 150, 50, (150, 150, 150), (100, 100, 100)):
            if tek_tiklama:
                oyun_durumu = "SETTINGS"

    elif oyun_durumu == "OYUN":
        hayatta_kalma_puani = (simdiki_zaman - baslangic_zamani) // 3000
        gosterilen_puan = toplam_puan + hayatta_kalma_puani
        
        p = oyuncu_grubu.sprite

        p.update()
        
        if abs(p.hareket.x) > 0.5 and p.hareket.y == 0:
            if simdiki_zaman - son_adim_zamani > 350: 
                if yurume_sesleri: yurume_sesleri[adim_sayaci].play()
                adim_sayaci = (adim_sayaci + 1) % len(yurume_sesleri) 
                son_adim_zamani = simdiki_zaman
                
        dusmanlar.update(p)
        for d in dusmanlar:
            if isinstance(d, Dusman): 
                # Zemin YUKSEKLIK - 70'te başlıyor.
                # Eğer düşman hala havada görünüyorsa sayıyı 70 ten yukarı çek 
                
                if guncel_level == 2:
                    #  Sayı büyüdükçe düşman aşağı  iner.
                    hedef_y = YUKSEKLIK - 50 
                    d.rect.bottom = hedef_y
                    
                elif guncel_level == 3:
                    hedef_y = YUKSEKLIK - 59
                    d.rect.bottom = hedef_y
        mermiler.update()

        if p.rect.left < 0: p.rect.left = 0
        if p.rect.right > GENISLIK: p.rect.right = GENISLIK
        if p.rect.top < 0: p.hareket.y = 0

        p.yercekimi_uygula()

# ÇARPIŞMA oyuncu ilki platform ikinci zemin
        carpismalar = pygame.sprite.spritecollide(p, zeminler, False)
        if carpismalar:
            if p.hareket.y > 0: # Sadece yukarıdan düşerken platforma tutunabilir
                if p.hareket.y > 22:
                    p.hasar_al(int((p.hareket.y - 22) * 5))
                
                zemin = carpismalar[0]
                if isinstance(zemin, Platform):
                    if p.rect.bottom <= zemin.rect.bottom: 
                        
                        # Sadece ayak basma hizasını seviyeye göre değiştiriyoruz
                        if guncel_level == 1:
                            p.rect.bottom = zemin.rect.top + 25 # Orijinal kalın taş
                        elif guncel_level == 2:
                            p.rect.bottom = zemin.rect.top + 31  # 2. seviye havada uçmayı önler
                        elif guncel_level == 3:
                            p.rect.bottom = zemin.rect.top + 31  # 3. seviye havada uçmayı önler
                            
                        p.hareket.y = 0
                else:
                    if p.rect.bottom <= zemin.rect.top + p.hareket.y + 20: 
                        # çok küçük sayılar kullanıyoruz ki batmasın
                        if guncel_level == 1:
                            p.rect.bottom = zemin.rect.top + 2  # 1. seviye batma sorunu için
                        elif guncel_level == 2:
                            p.rect.bottom = zemin.rect.top + 13 
                        elif guncel_level == 3:
                            p.rect.bottom = zemin.rect.top + 10
                        
                        p.hareket.y = 0
        mermi_vuruslari = pygame.sprite.spritecollide(p, mermiler, True)
        if mermi_vuruslari:
            p.hasar_al(15)
            if hasar_sesi: hasar_sesi.play()

        for d in dusmanlar:
            if isinstance(d, Ari):
                mesafe = math.hypot(p.rect.centerx - d.rect.centerx, p.rect.centery - d.rect.centery)
                if mesafe < 75: 
                    if not hasattr(d, 'son_sokma_zamani'):
                        d.son_sokma_zamani = 0
                    if simdiki_zaman - d.son_sokma_zamani > 1200: 
                        p.hasar_al(20) 
                        d.son_sokma_zamani = simdiki_zaman

        if p.durum == 'attack' and int(p.kare_index) == 3:
            if kilic_sesi and not p.vurus_yapildi: 
                kilic_sesi.play()
                p.vurus_yapildi = True 
                
            saldiri_alani = pygame.Rect(0, 0, 40, 80)
            if not p.sola_bakiyor: saldiri_alani.midleft = p.rect.midright
            else: saldiri_alani.midright = p.rect.midleft

            for dusman in dusmanlar:
                if saldiri_alani.colliderect(dusman.rect):
                    if dusman.hasar_al(45):
                        toplam_puan += 30
                        son_hasar_verme_zamani = simdiki_zaman 

        if p.durum != 'attack':
            p.vurus_yapildi = False

        if len(dusmanlar) == 0 and guncel_level < 3:
            guncel_level += 1
            try: db.db.collection('oyuncu').document(kullanici_adi).update({'reached_level': guncel_level})
            except: pass
            dunyayi_olustur(guncel_level)
            
        if guncel_level == 3:
            if simdiki_zaman - son_spawn_zamani > 1500: 
                r_x = random.randint(50, GENISLIK - 50)
                r_y = random.randint(50, 500)
                dusmanlar.add(Ari(r_x, r_y))
                son_spawn_zamani = simdiki_zaman
                toplam_puan += 10 

        if p.can <= 0:
            db.skor_kaydet(kullanici_adi, gosterilen_puan)
            oyun_durumu = "GAMEOVER"

        zeminler.draw(ekran)
        oyuncu_grubu.draw(ekran)
        dusmanlar.draw(ekran)
        mermiler.draw(ekran)

        for d in dusmanlar: d.can_bari_ciz(ekran)

        # UZAYLI HİKAYE VE LAZER KONTROLÜ
        if simdiki_zaman - son_hasar_verme_zamani > 15000 and (simdiki_zaman - baslangic_zamani > 15000):
            if not lazer_aktif:
                uzayli_mesaj_aktif = True; uzayli_mesaj_baslangic = simdiki_zaman
                aktif_mesaj = "Sıkıcı bir gladyator! infaz islemini baslatin!"
                
                # LAZERİ HEDEFLE
                lazer_aktif = True
                lazer_asama = 1 
                lazer_baslangic = simdiki_zaman
                lazer_x = p.rect.centerx 

        if uzayli_mesaj_aktif:
            if simdiki_zaman - uzayli_mesaj_baslangic < 4000:
                uzayli_mesaji_goster(ekran, aktif_mesaj)
            else:
                uzayli_mesaj_aktif = False

        # LAZER ÇİZİMİ
        if lazer_aktif:
            if lazer_asama == 1:
                # ilk ince kırmızı çizgi 
                pygame.draw.line(ekran, (255, 0, 0), (lazer_x, 0), (lazer_x, YUKSEKLIK), 4)
                
                # Kaçış süresi kısa tut
                if simdiki_zaman - lazer_baslangic > 50:
                    lazer_asama = 2
                    lazer_baslangic = simdiki_zaman
                    if simsek_sesi: simsek_sesi.play()
                    
            elif lazer_asama == 2:
                lazer_genislik = 140
                lazer_rect = pygame.Rect(lazer_x - lazer_genislik//2, 0, lazer_genislik, YUKSEKLIK)
                
                pygame.draw.rect(ekran, (100, 200, 255), lazer_rect)
                pygame.draw.rect(ekran, (255, 255, 255), (lazer_x - lazer_genislik//4, 0, lazer_genislik//2, YUKSEKLIK))
                
                # Ciddi bir hasar ver
                if p.rect.colliderect(lazer_rect):
                    if p.hasar_al(100):
                        if hasar_sesi: hasar_sesi.play()
                
                if simdiki_zaman - lazer_baslangic > 500:
                    lazer_aktif = False
                    lazer_asama = 0
                    son_hasar_verme_zamani = simdiki_zaman 

        arayuz_ciz(ekran, p, gosterilen_puan)

    elif oyun_durumu in ["PAUSE", "GAMEOVER"]:
        overlay = pygame.Surface((GENISLIK, YUKSEKLIK))
        overlay.set_alpha(180); overlay.fill((0,0,0))
        ekran.blit(overlay, (0,0))
        
        txt = "DURAKLATILDI" if oyun_durumu == "PAUSE" else "OYUN BITTI!"
        msg = font_buyuk.render(txt, True, (255, 255, 255))
        ekran.blit(msg, (GENISLIK//2-msg.get_width()//2, 200))
        
        if oyun_durumu == "GAMEOVER":
            skor_bilgi = font_skor.render(f"Final Skorun: {int(gosterilen_puan)}", True, (255, 215, 0))
            ekran.blit(skor_bilgi, (GENISLIK//2 - skor_bilgi.get_width()//2, 280))
        
        if buton_ciz(ekran, "MENUYE DON", GENISLIK//2-125, 350, 250, 60, (0, 150, 200), (0, 100, 150)):
            if tek_tiklama:
                skorlari_guncelle()
                oyun_durumu = "MENU"

    pygame.display.flip()
    saat.tick(60)