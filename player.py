import pygame
import os


class Oyuncu(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()

        # animasyonları tanımla
        self.animasyonlar = {
            'idle': [],
            'run': [],
            'jump': [],
            'land': [],
            'attack': [],
            'hurt': []
        }

        self.durum = 'idle'
        self.kare_index = 0

        # animasyon hızları
        self.animasyon_hizlari = {
            'idle': 0.15,
            'run': 0.15,
            'jump': 0.15,
            'land': 0.15,
            'attack': 0.20,
            'hurt': 0.10
        }

        # canı kaç olacak
        self.max_can = 1000
        self.can = 1000

        # durum tanımla
        self.saldiriyor_mu = False
        self.hasar_aldi_mi = False
        
        # maindeki saldırı sistemi için 
        self.vurus_yapildi = False 

        self.hasar_suresi = 0
        self.saldiri_bekleme = 0

        # yolları klasörden almaya göre güncelle
        base = os.path.join("assets", "anakarakter")
        self.animasyon_yukle('idle',  os.path.join(base, 'Idle (48 x 48).png'), 48, 48)
        self.animasyon_yukle('run',   os.path.join(base, 'Running (48 x 48).png'), 48, 48)
        self.animasyon_yukle('jump',  os.path.join(base, 'Jump (48 x 64).png'), 48, 64)
        self.animasyon_yukle('attack',os.path.join(base, 'Down_swing (80 x 64).png'), 80, 64)
        self.animasyon_yukle('hurt',  os.path.join(base, 'Hurt (48 x 48).png'), 48, 48)

        # fallback image yani çalışmazsa bir şey gözüksün
        if self.animasyonlar['idle']:
            self.image = self.animasyonlar['idle'][0]
        else:
            self.image = pygame.Surface((48, 48))
            self.image.fill((0, 0, 255))  # iddle da yoksa mavi kutu şeklinde gözüksün

        self.rect = self.image.get_rect(topleft=(x, y))

        # hareket değişkenleri
        self.hareket = pygame.math.Vector2(0, 0)

        self.hiz = 5
        self.yercekimi = 0.8

        # zıplama gücü
        self.ziplama_hizi = -19

        self.sola_bakiyor = False

    # hasar alma sistemi 
    def hasar_al(self, miktar):

        # üst üste hasar yemesin diye 
        if self.hasar_aldi_mi:
            return False

        self.can -= miktar

        # can sıfırın altına düşmesin
        if self.can < 0:
            self.can = 0

        self.hasar_aldi_mi = True
        self.durum = 'hurt'
        self.kare_index = 0

        self.hasar_suresi = 30
        self.saldiriyor_mu = False

        return True

    # sprite sheet yükleme (SENİN ORİJİNAL ÇALIŞAN MANTIĞIN)
    def animasyon_yukle(self, aksiyon, yol, genislik, yukseklik):

        if not os.path.exists(yol):
            gecici = pygame.Surface((genislik, yukseklik))
            gecici.fill((255, 0, 255))
            self.animasyonlar[aksiyon].append(gecici)
            return

        sheet = pygame.image.load(yol).convert_alpha()
        kare_sayisi = sheet.get_width() // genislik

        for i in range(kare_sayisi):
            kare = sheet.subsurface(
                pygame.Rect(i * genislik, 0, genislik, yukseklik)
            )
            self.animasyonlar[aksiyon].append(kare)

    # input kısmı 
    def girdi_al(self):

        tuslar = pygame.key.get_pressed()

        # hasar veya saldırı yoksa hareket al
        if not self.hasar_aldi_mi and not self.saldiriyor_mu:

            if tuslar[pygame.K_RIGHT]:
                self.hareket.x = 1
                self.sola_bakiyor = False

            elif tuslar[pygame.K_LEFT]:
                self.hareket.x = -1
                self.sola_bakiyor = True

            else:
                self.hareket.x = 0

            # zıplama 
            if tuslar[pygame.K_SPACE] and self.hareket.y == 0:
                self.hareket.y = self.ziplama_hizi

            # saldırı (x tuşu)
            if tuslar[pygame.K_x] and self.saldiri_bekleme == 0:
                self.saldiriyor_mu = True
                self.vurus_yapildi = False # yeni saldırı 
                self.durum = 'attack'
                self.kare_index = 0

                # cooldown
                self.saldiri_bekleme = 20

    # durumu ne anlık 
    def durum_guncelle(self):

        if self.hasar_aldi_mi:
            self.durum = 'hurt'

        elif self.saldiriyor_mu:
            self.durum = 'attack'

        elif self.hareket.y < 0 or self.hareket.y > 1:
            self.durum = 'jump'

        else:
            if self.hareket.x != 0:
                self.durum = 'run'
            else:
                self.durum = 'idle'

    # animasyon oynatma
    def animasyon_oynat(self):

        anim = self.animasyonlar[self.durum]
        if not anim:
            return

        self.kare_index += self.animasyon_hizlari[self.durum]

        # animasyon bitince reset
        if self.kare_index >= len(anim):

            # küçük state resetleri
            if self.saldiriyor_mu:
                self.saldiriyor_mu = False

            elif self.hasar_aldi_mi:
                self.hasar_aldi_mi = False

            self.kare_index = 0

        frame = anim[int(self.kare_index)]

        self.image = pygame.transform.flip(frame, self.sola_bakiyor, False)

        # burada tekrar kurmak bazen kayma yapabiliyor
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    # yerçekimi
    def yercekimi_uygula(self):
        self.hareket.y += self.yercekimi
        self.rect.y += self.hareket.y

    def update(self):

        # cooldown sayaçları
        if self.hasar_suresi > 0:
            self.hasar_suresi -= 1

        if self.saldiri_bekleme > 0:
            self.saldiri_bekleme -= 1

        self.girdi_al()
        self.durum_guncelle()
        self.animasyon_oynat()

        # saldırı sırasında hareketi biraz kısıtlıyorum
        if not self.saldiriyor_mu or (self.durum == 'attack' and self.hareket.y != 0):
            self.rect.x += self.hareket.x * self.hiz