import pygame
import os

class TemelDusman(pygame.sprite.Sprite):
    def __init__(self, x, y, max_can, hiz):
        super().__init__()
        self.animasyonlar = {}
        self.durum = 'idle'
        self.kare_index = 0
        
        # varsayılan animasyon hızları
        self.animasyon_hizlari = {'idle': 0.05, 'attack': 0.12, 'walk': 0.15, 'hit': 0.15, 'fly': 0.20}
        
        self.max_can = max_can
        self.can = max_can
        self.oldu_mu = False
        
        self.sola_bakiyor = True
        self.hiz = hiz
        self.konum = pygame.math.Vector2(x, y)
        self.hasar_bekleme = 0

    # ORTAK: Sprite Bölme Mantığı
    def animasyon_yukle(self, aksiyon, yol, kare_sayisi):
        self.animasyonlar.setdefault(aksiyon, [])
        try:
            if not os.path.exists(yol):
                raise FileNotFoundError
            sheet = pygame.image.load(yol).convert_alpha()
            kare_gen = sheet.get_width() // kare_sayisi
            kare_yuk = sheet.get_height()
            
            for i in range(kare_sayisi):
                kare = sheet.subsurface(pygame.Rect(i * kare_gen, 0, kare_gen, kare_yuk))
                kare = pygame.transform.scale(kare, (kare_gen * 2, kare_yuk * 2))
                self.animasyonlar[aksiyon].append(kare)
        except:
            bos = pygame.Surface((40, 40))
            bos.fill((255, 255, 0)) # Hata durumunda sarı kutu
            self.animasyonlar[aksiyon].append(bos)

    # ORTAK: Hasar Alma Sistemi
    def hasar_al(self, miktar):
        if self.hasar_bekleme > 0: return False
        self.can -= miktar
        self.durum = 'hit'
        self.kare_index = 0
        
        hiz = self.animasyon_hizlari.get('hit', 0.15)
        kareler = self.animasyonlar.get('hit', [1])
        self.hasar_bekleme = len(kareler) / hiz
        
        if self.can <= 0:
            self.oldu_mu = True
            self.kill()
            return True
        return False

    # ORTAK: Can Barı Çizimi
    def can_bari_ciz(self, surface):
        if self.can <= 0: return
        bar_w = 40
        bar_h = 5
        bar_rect = pygame.Rect(self.rect.centerx - bar_w // 2, self.rect.top - 10, bar_w, bar_h)
        pygame.draw.rect(surface, (200, 0, 0), bar_rect)
        ratio = max(0, self.can / self.max_can)
        fill_rect = pygame.Rect(bar_rect.x, bar_rect.y, bar_w * ratio, bar_h)
        pygame.draw.rect(surface, (0, 200, 0), fill_rect)
        pygame.draw.rect(surface, (0, 0, 0), bar_rect, 1)

    # ORTAK: Kare İlerletme ve Çevirme Aracı
    def kare_ilerlet_ve_al(self):
        anim = self.animasyonlar.get(self.durum, [])
        if not anim: return None, False
        
        self.kare_index += self.animasyon_hizlari.get(self.durum, 0.15)
        bitti_mi = False
        
        if self.kare_index >= len(anim):
            self.kare_index = 0
            bitti_mi = True

        frame = anim[int(self.kare_index)]
        if not self.sola_bakiyor:
            frame = pygame.transform.flip(frame, True, False)
            
        return frame, bitti_mi