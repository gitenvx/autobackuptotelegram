# Auto Backup Telegram (Unlimited Storage 🚀)

Gue bikin script ini gara-gara butuh tempat backup file/foto dari HP yang unlimited. Daripada langganan cloud mahal, mending manfaatin grup Telegram! 

Script ini bakal mantau satu folder di HP/PC lu, dan kalau ada file baru, bakal otomatis di-upload ke Grup Telegram. Kerennya lagi, script ini support **Dual-Client** dan fitur **Topics (Forum)** biar backup lu nggak berantakan.

## Kenapa script ini kepake banget?
- **Bypass Limit 2GB:** Normalnya bot Telegram cuma bisa upload maksimal 2GB. Nah, script ini bisa otomatis switch ke akun Premium lu (pake User Session) buat ngehajar file raksasa sampai **4GB**. Kalau file di bawah 2GB, tetep aman di-handle sama bot biasa.
- **Rapi pakai Topik:** Nggak asal lempar ke grup. File lu bakal dikelompokin ke Topik/Forum berdasarkan *tanggal* file itu dibuat/dimodif. (Misal: Topik `04 Juni 2026`). Kalau topiknya belum ada, bot bakal bikinin otomatis.
- **Log Harian:** Tiap jam 23:59, bot bakal ngirim laporan (berapa file & total ukuran yang ke-backup hari itu) ke topik khusus `System Logs`.
- **Nggak Ada File Ganda:** Script bakal nyatet file apa aja yang udah sukses di-upload ke `sent_files.txt`. Jadi kalau scriptnya di-restart, dia nggak bakal ngulang upload file yang sama.

## Syarat
1. Python 3.8+
2. Punya grup Telegram dan pastiin fitur **Topics**-nya udah nyala.
3. Bikin Bot di [@BotFather](https://t.me/BotFather) dan masukin botnya ke grup itu sebagai Admin (wajib, biar dia bisa bikin topik).
4. *(Opsional)* Akun Telegram Premium buat dapetin fitur upload 4GB.

## Cara Pemasangan & Setup

1. Clone aja reponya:
   ```bash
   git clone https://github.com/username/autobackuptotelegram.git
   cd autobackuptotelegram
   ```

2. Atur konfigurasi di `.env`
   Tinggal copy dari template yang ada:
   ```bash
   cp .env.example .env
   ```
   Terus isi data-datanya di file `.env` itu:
   - `API_ID` & `API_HASH` (Bisa ambil di my.telegram.org)
   - `BOT_TOKEN` (Dari BotFather)
   - `TG_USER_SESSION` (Kosongin aja kalau lu nggak pake akun Premium/User API)
   - `CHANNEL_ID` (ID grup lu, jangan lupa minus di depannya misal `-100123456789`)
   - `FOLDER_TO_WATCH` (Lokasi folder yang mau lu pantau & backup)

## Cara Jalaninnya (Tinggal Klik)

Gue udah nyediain script biar lu nggak perlu repot setup environment Python manual. 

- **Buat lu yang pake Windows:** 
  Tinggal *double-click* file `start.bat`. Dia bakal otomatis bikin venv, install *requirements*, dan jalanin botnya.
  
- **Buat lu yang pake Linux / Termux (Android):**
  Jalanin perintah ini di terminal:
  ```bash
  bash start.sh
  ```

Dah gitu aja, biarin scriptnya jalan di *background*, dan semua memori lu aman tersimpan di Telegram! 🍻
