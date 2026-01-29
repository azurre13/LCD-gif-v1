import serial
import time
from PIL import Image, ImageSequence

# --- KONFIGURASI ---
SERIAL_PORT = 'COM3' 
BAUD_RATE = 921600  
GIF_PATH = r"C:\Users\daffa\OneDrive\Documents\PlatformIO\Projects\gif gpu\src\ever.gif"
W, H = 120, 120 

try:
    # Naikkan inter_byte_timeout untuk kestabilan
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"Tersambung ke {SERIAL_PORT}")
    time.sleep(2) 
except Exception as e:
    print(f"GAGAL KONEK SERIAL: {e}")
    exit()

def process_frame(frame):
    # Gunakan NEAREST agar Python tidak membebani CPU
    frame = frame.convert("RGB").resize((W, H), Image.Resampling.NEAREST)
    pixels = list(frame.getdata())
    frame_buffer = bytearray()
    for r, g, b in pixels:
        # Format RGB565 Little Endian sesuai kode C kamu
        rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        frame_buffer.append(rgb & 0xFF)        # Low Byte
        frame_buffer.append((rgb >> 8) & 0xFF) # High Byte
    return frame_buffer

print("Mengirim GIF... (Optimasi Jeda Baris)")

try:
    with Image.open(GIF_PATH) as img:
        while True:
            for frame in ImageSequence.Iterator(img):
                start_time = time.time()
                
                raw_data = process_frame(frame)
                
                # Bersihkan buffer sebelum kirim header
                ser.reset_input_buffer()
                ser.write(b'S')
                
                # KIRIM PER BARIS DENGAN JEDA YANG LEBIH PASTI
                for i in range(120):
                    start_idx = i * 240
                    end_idx = start_idx + 240
                    line_data = raw_data[start_idx:end_idx]
                    
                    ser.write(line_data)
                    
                    # JEDA KRUSIAL: 
                    # Jika 0.001 masih semut, naikkan ke 0.002
                    # Ini memberi waktu STM32 menjalankan tft.pushColors 2x
                    time.sleep(0.0015) 

                # Tunggu konfirmasi 'K' dari STM32
                # Kode C kamu kirim 'K' SETELAH 120 baris selesai
                timeout = time.time() + 1.0
                while time.time() < timeout:
                    if ser.read() == b'K':
                        break
                
                # Sesuaikan dengan durasi asli GIF
                duration = img.info.get('duration', 50) / 1000.0
                elapsed = time.time() - start_time
                if elapsed < duration:
                    time.sleep(duration - elapsed)
                
                print(f"Frame Berhasil! Waktu: {elapsed:.3f}s", end='\r')

except KeyboardInterrupt:
    print("\nBerhenti.")
    ser.close()
except Exception as e:
    print(f"\nError: {e}")
    ser.close()