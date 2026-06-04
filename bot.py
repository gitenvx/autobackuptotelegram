import os
import asyncio
import time
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
from kurigram import Client

# Load environment variables dari .env
load_dotenv()

# ================= KONFIGURASI =================
API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
TG_USER_SESSION = os.getenv("TG_USER_SESSION", "")

CHANNEL_ID = os.getenv("CHANNEL_ID")
try:
    CHANNEL_ID = int(CHANNEL_ID)
except (TypeError, ValueError):
    pass

FOLDER_TO_WATCH = os.getenv("FOLDER_TO_WATCH", "./backup")

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))
UPLOAD_PER_SESSION = int(os.getenv("UPLOAD_PER_SESSION", "5"))
MAX_RETRIES = 2
# ================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SENT_FILES_LOG = os.path.join(SCRIPT_DIR, "sent_files.txt")
TOPICS_FILE = os.path.join(SCRIPT_DIR, "topics.json")

# Inisiasi Client Bot Utama
bot = Client(
    "bot_session",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Inisiasi Client User (Opsional, khusus >2GB)
user_app = None
if TG_USER_SESSION:
    user_app = Client(
        "user_session",
        api_id=API_ID,
        api_hash=API_HASH,
        session_string=TG_USER_SESSION
    )

daily_stats = {
    "date": datetime.now().date(),
    "count": 0,
    "size": 0
}

SKIP_PATTERNS = ['.trashed', '.pending', '.tmp', '.crdownload', '.part']
BULAN_INDONESIA = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}

# ================= MANAJEMEN TOPIC =================
def load_topics():
    if not os.path.exists(TOPICS_FILE):
        return {}
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return {}

def save_topics(topics_dict):
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        json.dump(topics_dict, f, indent=4)

async def get_or_create_topic(topic_name: str):
    topics = load_topics()
    if topic_name in topics:
        return topics[topic_name]
    
    try:
        topic = await bot.create_forum_topic(chat_id=CHANNEL_ID, title=topic_name)
        thread_id = topic.id
        topics[topic_name] = thread_id
        save_topics(topics)
        print(f"\n[TOPIC] Dibuat topik baru oleh bot: '{topic_name}' (ID: {thread_id})")
        return thread_id
    except Exception as e:
        error_msg = str(e).lower()
        if "not modified" in error_msg:
            pass
        else:
            print(f"\n[ERROR] Gagal membuat topik '{topic_name}': {e}")
        return None

def format_date_indo(dt: datetime) -> str:
    return f"{dt.day:02d} {BULAN_INDONESIA[dt.month]} {dt.year}"

# ================= FUNGSI UTAMA =================
def load_sent():
    if not os.path.exists(SENT_FILES_LOG):
        return set()
    with open(SENT_FILES_LOG, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f)

def mark_sent(filepath):
    with open(SENT_FILES_LOG, "a", encoding="utf-8") as f:
        f.write(filepath + "\n")

def should_skip(filepath):
    name = os.path.basename(filepath)
    for pattern in SKIP_PATTERNS:
        if pattern in name:
            return True
    return False

def get_new_files():
    sent = load_sent()
    new_files = []

    if not os.path.exists(FOLDER_TO_WATCH):
        print(f"[WARN] Folder {FOLDER_TO_WATCH} tidak ditemukan, membuat folder...")
        os.makedirs(FOLDER_TO_WATCH, exist_ok=True)

    try:
        for root, dirs, files in os.walk(FOLDER_TO_WATCH):
            for name in files:
                path = os.path.join(root, name)

                if should_skip(path):
                    if path not in sent:
                        mark_sent(path)
                    continue

                if path not in sent:
                    try:
                        mtime = os.path.getmtime(path)
                        if time.time() - mtime < 5:
                            continue
                        if os.path.getsize(path) == 0:
                            continue
                    except Exception:
                        continue
                    new_files.append(path)

    except Exception as e:
        print(f"[ERROR] Gagal scan folder: {e}")

    new_files.sort(key=lambda x: os.path.getmtime(x))
    return new_files

async def progress_callback(current, total, filename):
    percentage = current * 100 / total
    print(f"\r[UPLOADING] {filename}: {percentage:.1f}% ({current}/{total} bytes)", end="")
    if current == total:
        print()

async def upload_file(filepath):
    try:
        size = os.path.getsize(filepath)
        file_mtime = os.path.getmtime(filepath)
    except Exception:
        print(f"[SKIP] Tidak bisa baca: {os.path.basename(filepath)}")
        mark_sent(filepath)
        return False

    LIMIT_BOT = 2097152000     # 2000 MB
    LIMIT_PREMIUM = 4194304000 # 4000 MB

    if size > LIMIT_PREMIUM:
        print(f"[SKIP] Ukuran melebihi absolute limit 4GB: {os.path.basename(filepath)}")
        mark_sent(filepath)
        return False

    # Tentukan client mana yang akan dipakai
    if size > LIMIT_BOT:
        if not user_app:
            print(f"[SKIP] File > 2GB tapi TG_USER_SESSION tidak dikonfigurasi: {os.path.basename(filepath)}")
            return False
        client_to_use = user_app
        sender_label = "USER"
    else:
        client_to_use = bot
        sender_label = "BOT"

    rel_path = os.path.relpath(filepath, FOLDER_TO_WATCH)
    caption = rel_path.replace("\\", "/")
    filename = os.path.basename(filepath)
    
    file_dt = datetime.fromtimestamp(file_mtime)
    topic_name = format_date_indo(file_dt)
    
    thread_id = await get_or_create_topic(topic_name)
    
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"[START {sender_label}] Upload ke Topik '{topic_name}': {caption}")
            
            await client_to_use.send_document(
                chat_id=CHANNEL_ID,
                document=filepath,
                caption=caption,
                reply_to_message_id=thread_id,
                progress=progress_callback,
                progress_args=(filename,)
            )
            print(f"[OK] {caption}")

            today = datetime.now().date()
            if daily_stats["date"] != today:
                daily_stats["date"] = today
                daily_stats["count"] = 0
                daily_stats["size"] = 0
            daily_stats["count"] += 1
            daily_stats["size"] += size

            mark_sent(filepath)
            return True

        except Exception as e:
            error_msg = str(e).lower()
            if "chat not found" in error_msg or "chat_id_invalid" in error_msg:
                print(f"\n[FATAL] Grup/Chat tidak ditemukan oleh {sender_label}! Cek CHANNEL_ID atau pastikan {sender_label} sudah join ke grup.")
                raise e
            
            if attempt < MAX_RETRIES:
                print(f"\n[RETRY {attempt}/{MAX_RETRIES}] Gagal upload {caption}. Error: {e}")
                await asyncio.sleep(10 * attempt)
            else:
                print(f"\n[SKIP] Gagal upload: {caption} — {e}")
                mark_sent(filepath)
                return False

    return False

async def send_daily_summary(date, count, size):
    size_mb = size / (1024 * 1024)
    text = (
        f"📋 Ringkasan Backup {date.strftime('%d-%m-%Y')}\n"
        f"━━━━━━━━━━━━━━━━━\n"
        f"📁 File ter-backup: {count}\n"
        f"💾 Total ukuran: {size_mb:.2f} MB\n"
        f"━━━━━━━━━━━━━━━━━\n"
        f"✅ Tersinkronisasi otomatis (Dual-Client)"
    )
    
    topic_name = "System Logs"
    thread_id = await get_or_create_topic(topic_name)
    
    try:
        await bot.send_message(chat_id=CHANNEL_ID, text=text, reply_to_message_id=thread_id)
        print(f"[SUMMARY] Terkirim ke topik '{topic_name}' untuk {date}")
    except Exception as e:
        print(f"[ERROR] Gagal kirim ringkasan: {e}")

async def scan_and_upload():
    new_files = get_new_files()
    if not new_files:
        return 0

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Ditemukan {len(new_files)} file baru.")

    uploaded = 0
    for filepath in new_files[:UPLOAD_PER_SESSION]:
        success = await upload_file(filepath)
        if success:
            uploaded += 1
        await asyncio.sleep(2)

    sisa = len(new_files) - UPLOAD_PER_SESSION
    if sisa > 0:
        print(f"Tersisa {sisa} file, dilanjutkan sesi berikutnya.")

    return uploaded

last_summary_date = datetime.now().date()

async def check_summary():
    global last_summary_date
    now = datetime.now()
    today = now.date()

    if now.hour == 23 and now.minute >= 59 and last_summary_date != today:
        if daily_stats["count"] > 0:
            await send_daily_summary(today, daily_stats["count"], daily_stats["size"])
        
        daily_stats["date"] = today + timedelta(days=1)
        daily_stats["count"] = 0
        daily_stats["size"] = 0
        last_summary_date = today

async def main():
    if not API_ID or not API_HASH or not BOT_TOKEN:
        print("[FATAL] API_ID, API_HASH, atau BOT_TOKEN belum diisi di file .env!")
        return

    if not CHANNEL_ID:
        print("[FATAL] CHANNEL_ID belum diisi di file .env!")
        return

    print("=" * 50)
    print(" Telegram Auto Backup (Dual-Client Mode)")
    print(f" Folder: {FOLDER_TO_WATCH}")
    print(f" User Session Aktif: {'YA' if TG_USER_SESSION else 'TIDAK'}")
    print("=" * 50)

    print("Memulai proses login Bot utama...")
    await bot.start()
    
    if user_app:
        print("Memulai proses login User Premium...")
        try:
            await user_app.start()
        except Exception as e:
            print(f"[ERROR] Gagal login User Premium: {e}")
            await bot.stop()
            return
    
    try:
        test_msg = await bot.send_message(chat_id=CHANNEL_ID, text="🤖 Sistem Backup (Dual-Client) aktif. Memantau folder...")
        await test_msg.delete()
        print("[VERIFIKASI] Grup OK. Login berhasil!\n")
    except Exception as e:
        print(f"[FATAL] Gagal akses Grup: {e}")
        print("Pastikan CHANNEL_ID sudah benar dan Bot sudah dimasukkan sebagai Admin di grup tersebut.")
        await bot.stop()
        if user_app: await user_app.stop()
        return

    print("Sistem berjalan... Tekan Ctrl+C untuk berhenti.\n")

    try:
        while True:
            await scan_and_upload()
            await check_summary()
            await asyncio.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\n[INFO] Dihentikan oleh pengguna.")
    except Exception as e:
        print(f"[ERROR] Loop terhenti: {e}")
    finally:
        await bot.stop()
        if user_app: await user_app.stop()

if __name__ == "__main__":
    import logging
    # Opsional: Matikan log default Kurigram/Pyrogram agar terminal bersih
    logging.getLogger("kurigram").setLevel(logging.WARNING)
    
    # Supaya tidak ada masalah Event Loop di Windows
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(main())
