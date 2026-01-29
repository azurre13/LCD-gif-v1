import serial
import time
from PIL import Image, ImageSequence, ImageOps
import os

# ==========================================
#     🚀 8 FPS TARGET - BARIS PER BARIS
# ==========================================

SERIAL_PORT = 'COM3'   
BAUD_RATE   = 115200 
NAMA_FILE   = r"C:\Users\daffa\OneDrive\Documents\PlatformIO\Projects\gif gpu\src\zhao.gif"

# --- SETTINGAN WARNA ---
INVERT_WARNA     = False
TUKAR_MERAH_BIRU = False
FIX_BYTE_HIJAU   = True   

# --- STRATEGI: 1 BARIS FULL ---
# STM32 Mas sudah dicoding nunggu 480 byte (readBytes).
# Jadi kita WAJIB kirim 480 byte pas. Jangan kurang, jangan lebih.
BYTES_PER_ROW = 480 

# --- DELAY ANTAR BARIS ---
# Kita main di 0.0005 detik per baris.
# 0.0005 x 240 baris = 0.12 detik total frame (Ngebut).
# Kalau masih semut, naikkan jadi 0.001
ROW_DELAY = 0.0005

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    ser.setDTR(False); time.sleep(1) 
    ser.reset_input_buffer()
    print(f"✅ TERHUBUNG: {SERIAL_PORT}")
    print("🚀 MODE: PER-ROW SYNC (Target 8 FPS)")
except Exception as e:
    print(f"❌ ERROR: {e}"); exit()

# Fungsi Rem Presisi (Wajib pakai ini di Windows)
def rem_presisi(detik):
    target = time.perf_counter() + detik
    while time.perf_counter() < target:
        pass 

def send_image(img):
    img = img.resize((240, 240)).convert("RGB")
    if INVERT_WARNA: img = ImageOps.invert(img)
    
    # Ambil data mentah sekaligus
    pixels = list(img.getdata())
    data = bytearray()
    
    for r, g, b in pixels:
        if TUKAR_MERAH_BIRU: temp = r; r = b; b = temp
        rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        
        if FIX_BYTE_HIJAU:
            data.append(rgb & 0xFF); data.append((rgb >> 8) & 0xFF)
        else:
            data.append((rgb >> 8) & 0xFF); data.append(rgb & 0xFF)

    # Kirim Header Gambar
    ser.write(b'S')
    
    # --- LOOP PER BARIS (240 KALI) ---
    # Ini kuncinya. Kita kirim pas 480 byte, lalu diam sebentar.
    # Total Data = 115200 byte.
    # Total Baris = 240.
    
    offset = 0
    for i in range(240): # Loop 240 baris
        # Ambil potongan 480 byte (1 baris)
        chunk = data[offset : offset + BYTES_PER_ROW]
        
        # Kirim Hajar!
        ser.write(chunk)
        
        # Geser offset
        offset += BYTES_PER_ROW
        
        # Rem SEDIKIT saja biar STM32 sempat gambar baris tsb
        rem_presisi(ROW_DELAY)
        
    # Tunggu Konfirmasi Akhir Frame (Biar sinkron)
    # Timeout kita set cepat biar gak bengong
    start_wait = time.time()
    while True:
        if ser.in_waiting > 0:
            if ser.read() == b'K': break
        if time.time() - start_wait > 1.0: break

def play_gif(gif_path):
    if not os.path.exists(gif_path): print("❌ File tidak ditemukan!"); return
    img = Image.open(gif_path)
    print(f"▶️  Memutar: {os.path.basename(gif_path)}")
    
    while True:
        try:
            for frame in ImageSequence.Iterator(img):
                send_image(frame)
        except Exception as e:
            print(f"❌ Error: {e}")
            break

if __name__ == "__main__":
    play_gif(NAMA_FILE)