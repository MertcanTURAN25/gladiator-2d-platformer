import pygame
import os
from .enemy import TemelDusman 

class Ari(TemelDusman):
    def __init__(self, x, y):
        super().__init__(x, y, max_can=60, hiz=2)
        
        self.durum = 'fly'
        
        self.saldiri_bekleme = 0
        self.saldiri_mesafesi = 75
        self.vurus_yapildi = False 
        
        # devriye sistemi

        self.sol_sinir = x - 100   # sayı küçülürse sola açılıyo
        self.sag_sinir = x + 160   # artarsa sağa açılıyo
        self.ust_sinir = y - 5     # artarsa platformun üstündeyken daha yakın
        self.alt_sinir = y + 150   # azalırsa platformun altından geçerken yaklaşır platforma
        
        # 0 Sağa, 1 Aşağı, 2 Sola, 3 Yukarı
        self.devriye_asamasi = 0

        base_path = os.path.join("assets", "enemys", "ari")
        if not os.path.exists(base_path): 
            base_path = os.path.join("assets", "enemys", "arı")

        self.animasyon_yukle('fly',    os.path.join(base_path, 'Fly-Sheet.png'), 4)
        self.animasyon_yukle('attack', os.path.join(base_path, 'Attack-Sheet.png'), 4)
        self.animasyon_yukle('hit',    os.path.join(base_path, 'Hit-Sheet.png'), 4)

        self.image = self.animasyonlar['fly'][0] if 'fly' in self.animasyonlar else pygame.Surface((40, 40))
        self.rect = self.image.get_rect(center=(int(self.konum.x), int(self.konum.y)))

    def update(self, oyuncu=None):
        if self.hasar_bekleme > 0: self.hasar_bekleme -= 1
        if self.saldiri_bekleme > 0: self.saldiri_bekleme -= 1
        
        if self.durum != 'hit':
            dibinde_mi = False
            dx = 0
            if oyuncu:
                dx = oyuncu.rect.centerx - self.rect.centerx
                dy = abs(oyuncu.rect.centery - self.rect.centery)
                if abs(dx) < self.saldiri_mesafesi and dy < 80:
                    dibinde_mi = True
                    if abs(dx) > 5:
                        self.sola_bakiyor = dx < 0 

            # SALDIRI
            if self.durum == 'attack':
                if not self.vurus_yapildi and self.kare_index >= (len(self.animasyonlar['attack']) / 2):
                    self.vurus_yapildi = True
                    if oyuncu and self.rect.colliderect(oyuncu.rect):
                        oyuncu.hasar_al(15) 

            #  OYUNCU YAKINDA SALDIR
            elif dibinde_mi:
                if self.saldiri_bekleme == 0:
                    self.durum = 'attack'
                    self.kare_index = 0
                    self.vurus_yapildi = False 
                    self.saldiri_bekleme = 80  
                else:
                    self.durum = 'fly'
                    if abs(dx) > 10:
                        self.konum.x += 1 if dx > 0 else -1

            # DEVRİYE KUTUSU 
            else:
                self.durum = 'fly'
                
                # AŞAMA 0 SAĞA GİT 
                if self.devriye_asamasi == 0:
                    self.konum.x += self.hiz
                    self.sola_bakiyor = False
                    if self.konum.x >= self.sag_sinir:
                        self.devriye_asamasi = 1 
                        
                # AŞAMA 1 AŞAĞI İN 
                elif self.devriye_asamasi == 1:
                    self.konum.y += self.hiz
                    if self.konum.y >= self.alt_sinir:
                        self.devriye_asamasi = 2 
                        
                # AŞAMA 2 SOLA GİT 
                elif self.devriye_asamasi == 2:
                    self.konum.x -= self.hiz
                    self.sola_bakiyor = True
                    if self.konum.x <= self.sol_sinir:
                        self.devriye_asamasi = 3 
                        
                # AŞAMA 3 YUKARI ÇIK 
                elif self.devriye_asamasi == 3:
                    self.konum.y -= self.hiz
                    if self.konum.y <= self.ust_sinir:
                        self.devriye_asamasi = 0 # BAŞA DÖN

        # animasyon
        frame, bitti_mi = self.kare_ilerlet_ve_al()
        if frame:
            self.image = frame
            self.rect = self.image.get_rect(center=(int(self.konum.x), int(self.konum.y)))
            if bitti_mi and self.durum in ['hit', 'attack']:
                self.durum = 'fly'