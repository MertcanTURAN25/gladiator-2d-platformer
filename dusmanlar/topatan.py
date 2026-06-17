import pygame
import os
from .enemy import TemelDusman

class TopMermisi(pygame.sprite.Sprite):
    def __init__(self, x, y, yon):
        super().__init__()
        try:
            mermi_yolu = os.path.join("assets", "enemys", "topatan", "Cannonball1.png")
            self.image = pygame.image.load(mermi_yolu).convert_alpha()
        except:
            self.image = pygame.Surface((15, 15))
            self.image.fill((200, 200, 200))
        self.image = pygame.transform.scale(self.image, (30, 30))
        self.rect = self.image.get_rect(center=(x, y))
        self.hiz = 6 * yon

    def update(self):
        self.rect.x += self.hiz
        if self.rect.right < 0 or self.rect.left > 1200:
            self.kill()

class Dusman(TemelDusman):
    def __init__(self, x, y, mermi_grubu):
        super().__init__(x, y, max_can=100, hiz=1.5)
        
        self.durum = 'walk'
        self.mermi_grubu = mermi_grubu
        self.ates_bekleme = 0
        self.bekleme_suresi = 0
        self.gorus_mesafesi = 350
        
        base_path = os.path.join("assets", "enemys", "topatan")
        self.animasyon_yukle('idle',   os.path.join(base_path, 'Idle.png'), 11)
        self.animasyon_yukle('attack', os.path.join(base_path, 'Attack.png'), 7)
        self.animasyon_yukle('walk',   os.path.join(base_path, 'Walk.png'), 12)
        self.animasyon_yukle('hit',    os.path.join(base_path, 'Hit.png'), 5)

        self.image = self.animasyonlar['walk'][0] if 'walk' in self.animasyonlar else pygame.Surface((50, 50))
        self.rect = self.image.get_rect(midbottom=(int(self.konum.x), int(self.konum.y)))

    def ates_et(self):
        self.durum = 'attack'
        self.kare_index = 0
        yon = -1 if self.sola_bakiyor else 1
        spawn_x = self.rect.centerx + (-35 if self.sola_bakiyor else 35)
        spawn_y = self.rect.centery
        m = TopMermisi(spawn_x, spawn_y, yon)
        self.mermi_grubu.add(m)
        self.ates_bekleme = 80

    def update(self, oyuncu=None):
        if self.ates_bekleme > 0: self.ates_bekleme -= 1
        if self.hasar_bekleme > 0: self.hasar_bekleme -= 1

        if self.durum != 'hit':
            goruldu = False
            
            if oyuncu:
                dx = oyuncu.rect.centerx - self.rect.centerx
                dy = abs(oyuncu.rect.centery - self.rect.centery)
                
                # sadece mesafedeyse kontrole başla
                if abs(dx) < self.gorus_mesafesi and dy < 60:
                    
                    # Oyuncu nerede
                    oyuncu_solda = dx < 0
                    oyuncu_sagda = dx > 0
                    
                    # Eğer sola bakıyorsa oyuncu soldaysa 
                    if self.sola_bakiyor and oyuncu_solda:
                        goruldu = True
                    # Eğer sağa bakıyorsa oyuncu sağdaysa 
                    elif not self.sola_bakiyor and oyuncu_sagda:
                        goruldu = True

            if self.durum == 'attack' and self.kare_index < len(self.animasyonlar['attack']) - 1:
                pass
            elif goruldu:
                if self.ates_bekleme == 0: self.ates_et()
                else: self.durum = 'idle'
            else:
                if self.bekleme_suresi > 0:
                    self.durum = 'idle'
                    self.bekleme_suresi -= 1
                else:
                    self.durum = 'walk'
                    left_bound, right_bound = 50, 950
                    if self.sola_bakiyor:
                        self.konum.x -= self.hiz
                        if self.konum.x <= left_bound:
                            self.sola_bakiyor = False
                            self.bekleme_suresi = 30
                    else:
                        self.konum.x += self.hiz
                        if self.konum.x >= right_bound:
                            self.sola_bakiyor = True
                            self.bekleme_suresi = 30

        # animasyon
        frame, bitti_mi = self.kare_ilerlet_ve_al()
        if frame:
            self.image = frame
            self.rect = self.image.get_rect(midbottom=(int(self.konum.x), int(self.konum.y)))
            if bitti_mi and self.durum in ['hit', 'attack']:
                self.durum = 'idle'