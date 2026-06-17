import pygame
import os

class Zemin(pygame.sprite.Sprite):
    def __init__(self, x, y, boyut, seviye=1):
        super().__init__()
        try:
            yol = os.path.join("assets", "Tileset.png")
            self.tileset = pygame.image.load(yol).convert_alpha()
            
            # SEVİYELERE GÖRE ALT ZEMİN KESİMİ
            if seviye == 1:
                
                kesim_alani = pygame.Rect(0, 0, 48, 48)
                
            elif seviye == 2:
                # tam ortadaki
                kesim_alani = pygame.Rect(100, 48, 45, 62)
                
            elif seviye == 3:
                # sol alt kosedeki kısım
                kesim_alani = pygame.Rect(0, 115, 48, 59)
                
            else:
                kesim_alani = pygame.Rect(0, 0, 48, 48)
                
            parca = self.tileset.subsurface(kesim_alani)
            
        except Exception as e:
            print("Zemin görsel hatası:", e)
            parca = pygame.Surface((48, 48))
            parca.fill((100, 200, 100))
            
        # Parçayı, main.py'den gelen 'boyut' değerine (70x70) ölçekliyoruz
        self.image = pygame.transform.scale(parca, (boyut, boyut))
        self.rect = self.image.get_rect(topleft=(x, y))

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, genislik, yukseklik, seviye=1):
        super().__init__()
        try:
            yol = os.path.join("assets", "Tileset.png")
            tileset = pygame.image.load(yol).convert_alpha()
            
            if seviye == 1:
                
                kesim_alani = pygame.Rect(0, 48, 48, 48)
                
            elif seviye == 2:
                
                kesim_alani = pygame.Rect(96, 115, 48, 29) 
                
            elif seviye == 3:
                
                kesim_alani = pygame.Rect(192, 48, 48, 31.5)
                
            else:
                kesim_alani = pygame.Rect(0, 48, 48, 48)
                
            parca = tileset.subsurface(kesim_alani)
            
        except Exception as e:
            print("Platform görsel hatası:", e)
            parca = pygame.Surface((48, 48))
            parca.fill((120, 120, 120))
            
        self.image = pygame.transform.scale(parca, (genislik, yukseklik))
        self.rect = self.image.get_rect(topleft=(x, y))