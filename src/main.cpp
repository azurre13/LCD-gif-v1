#include <Arduino.h>
#include <TFT_eSPI.h>
#include <SPI.h>

TFT_eSPI tft = TFT_eSPI();

// Kita siapkan buffer untuk 1 BARIS FULL (240 pixel x 2 byte = 480 byte)
// Ditambah dikit biar aman.
#define ROW_SIZE 480 
uint8_t buffer[ROW_SIZE]; 

void setup() {
  // Speed Serial USB CDC itu kencang (abaikan angka 115200)
  Serial.begin(115200);
  Serial.setTimeout(500); // Timeout biar gak hang selamanya
  
  tft.init();
  tft.setRotation(0);
  tft.fillScreen(TFT_BLACK);
  tft.setSwapBytes(false); // Sesuai settingan final Mas
  
  tft.setTextColor(TFT_GREEN, TFT_BLACK);
  tft.println("MODE: KONTAINER");
}

void loop() {
  // Cek Header 'S'
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    
    if (cmd == 'S') {
      tft.setAddrWindow(0, 0, 240, 240);
      
      // Loop untuk 240 Baris (1 Gambar)
      for (int i = 0; i < 240; i++) {
        
        // 1. TERIMA DATA (Block Read)
        // Kita paksa STM32 nunggu sampai 480 byte terkumpul.
        // Ini kuncinya biar gak semut.
        int count = Serial.readBytes((char*)buffer, ROW_SIZE);
        
        // 2. GAMBAR
        if (count == ROW_SIZE) {
            tft.pushColors((uint16_t*)buffer, 240);
        }
        
        // 3. KIRIM SINYAL (ACK) PER BARIS
        // Kita kirim 1 byte konfirmasi biar PC kirim baris berikutnya.
        // Serial.write('K'); <--- INI KITA HAPUS BIAR NGEBUT (Blind Fire per Row)
      }
      
      // Kita cuma kirim konfirmasi 'K' SETELAH 1 GAMBAR SELESAI
      // Biar PC tau kapan kirim frame selanjutnya.
      Serial.write('K'); 
    }
  }
}