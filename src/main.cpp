#include <Arduino.h>
#include <TFT_eSPI.h>
#include <SPI.h>

TFT_eSPI tft = TFT_eSPI();

// SETTINGAN FINAL: 120 Pixel x 2 Byte = 240 Byte
#define SMALL_ROW_BYTES 240 
#define FULL_ROW_PIXELS 240

uint8_t bufferIn[SMALL_ROW_BYTES];      
uint16_t bufferOut[FULL_ROW_PIXELS];    

void setup() {
  // GANTI 115200 ke 921600
  Serial.begin(921600); 
  Serial.setTimeout(50);
  
  tft.init();
  tft.setRotation(0);
  tft.fillScreen(TFT_BLACK);
  
  // KITA MATIKAN SWAP BYTES DI STM32
  // Biar Python yang ngurus urutan warnanya.
  tft.setSwapBytes(false); 
  
  tft.setTextColor(TFT_GREEN, TFT_BLACK);
  tft.setTextSize(2);
  tft.println("MODE: POLOS 120p");
}

void loop() {
  // Tunggu Header 'S'
  if (Serial.available()) {
    if (Serial.read() == 'S') { 
      
      tft.setAddrWindow(0, 0, 240, 240);
      
      // Loop 120 Baris
      for (int y = 0; y < 120; y++) {
        
        // BACA 240 BYTE (Block Read)
        // Tanpa kode-kodean 0xFE. Langsung baca aja.
        if (Serial.readBytes((char*)bufferIn, SMALL_ROW_BYTES) == SMALL_ROW_BYTES) {
          
          // ZOOM & FIX WARNA
          for(int i = 0; i < 120; i++) {
             // Ambil warna (Little Endian)
             // Python akan kirim Low Byte dulu, baru High Byte
             uint16_t color = (bufferIn[i*2+1] << 8) | bufferIn[i*2];
             
             // Zoom: Masukkan ke buffer besar
             bufferOut[i*2]   = color;
             bufferOut[i*2+1] = color;
          }
          
          // GAMBAR 2 KALI (Zoom Vertikal)
          tft.pushColors(bufferOut, FULL_ROW_PIXELS); 
          tft.pushColors(bufferOut, FULL_ROW_PIXELS); 
        }
      }
      // Kirim Konfirmasi Selesai Frame
      Serial.write('K'); 
    }
  }
}