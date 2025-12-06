# Python Kurulum Rehberi

## Durum
Python sisteminizde kurulu değil veya PATH'e eklenmemiş.

## Hızlı Kurulum Seçenekleri

### Seçenek 1: Microsoft Store (Önerilen - En Kolay)
1. Windows tuşuna basın ve "Microsoft Store" yazın
2. "Python 3.12" veya "Python 3.11" aratın
3. "Get" veya "Al" butonuna tıklayın
4. Kurulum otomatik olarak PATH'e eklenecektir

### Seçenek 2: Chocolatey (Eğer yüklüyse)
```powershell
choco install python
```

### Seçenek 3: Resmi Python Web Sitesi
1. https://www.python.org/downloads/ adresine gidin
2. "Download Python 3.12.x" butonuna tıklayın
3. İndirilen `.exe` dosyasını çalıştırın
4. **ÖNEMLİ**: Kurulum sırasında "Add Python to PATH" kutucuğunu işaretleyin!

## Kurulum Sonrası Doğrulama

PowerShell'i **yeniden başlatın** ve şu komutu çalıştırın:
```powershell
python --version
```

Veya:
```powershell
py --version
```

## Sonraki Adımlar

Python kurulumundan sonra:

1. **Virtual Environment Oluştur**:
   ```powershell
   cd c:\Users\unall\onreeline\backend\python
   python -m venv venv
   ```

2. **Virtual Environment'ı Aktive Et**:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   
   Not: PowerShell execution policy hatası alırsanız:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

3. **Paketleri Kur**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **FFmpeg Kur** (video işleme için gerekli):
   ```powershell
   choco install ffmpeg
   ```
   
   Veya manuel: https://www.gyan.dev/ffmpeg/builds/ (essentials release)

5. **Backend'i Test Et**:
   ```powershell
   # Scraper testi
   python scrapers/weather.py
   
   # API sunucusunu başlat
   python app.py
   ```

## Sorun Giderme

### "Add Python to PATH" seçeneğini işaretlemeyi unuttuysanız:
1. Python'u kaldırın (Ayarlar → Apps)
2. Tekrar yükleyin ve bu sefer kutucuğu işaretleyin

### Hala çalışmıyorsa:
PowerShell'i **yönetici olarak** çalıştırıp tekrar deneyin.

## Hazır mısınız?
Python kurulumunu tamamladıktan sonra bana haber verin, virtual environment kurulumuna devam edelim! 🚀
