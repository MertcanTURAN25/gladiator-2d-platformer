# Gladiator - 2D Platform Oyunu

Bu proje, Python kullanılarak geliştirilmiş bir 2D platform oyunudur. Geleneksel masaüstü oyun mimarisini, modern backend teknolojileriyle entegre edecek şekilde tasarlanmıştır.

## Teknolojiler ve Araçlar
* Geliştirme Dili: Python
* Oyun Motoru: Pygame
* Veritabanı: Firebase (Kullanıcı kayıtları, kimlik doğrulama ve skor tabloları)
* Medya Yönetimi: Cloudinary (Bulut tabanlı görsel depolama)
* Güvenlik: python-dotenv (Hassas verilerin ortam değişkenleri ile korunması)

## Kurulum ve Çalıştırma

1. Repoyu klonlayın:
git clone https://github.com/MertcanTURAN25/Gladiator-2d-platformer.git

2. Gerekli kütüphaneleri yükleyin:
pip install pygame firebase-admin cloudinary python-dotenv

3. Ortam Değişkenleri ve Veritabanı:
Projenin çalışması için ana dizine bir .env dosyası oluşturarak Cloudinary API bilgilerinizi girmelisiniz. Ayrıca Firebase yetkilendirmesi için serviceAccountKey.json dosyanızı ana dizine eklemeniz gerekmektedir.

4. Oyunu başlatın:
python main.py
