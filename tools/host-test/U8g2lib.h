#pragma once
#include <cstdint>
#include <cstring>
#define U8G2_R0 0
#define U8X8_PIN_NONE 255
extern const uint8_t u8g2_font_helvB18_tr[], u8g2_font_helvB10_tr[];
extern unsigned char FB[64][128];
struct U8G2_SH1106_128X64_NONAME_1_HW_I2C {
  int pg=0, col=1; const uint8_t* font=0;
  U8G2_SH1106_128X64_NONAME_1_HW_I2C(int,int){}
  void begin(){} void setBusClock(long){}
  void firstPage(){ memset(FB,0,64*128); pg=0; }
  int nextPage(){ return ++pg<8; }
  int getBufferCurrTileRow(){ return pg; }
  void setDrawColor(int c){ col=c; }
  void drawPixel(int x,int y){ if(x>=0&&x<128&&y>=pg*8&&y<pg*8+8) FB[y][x]=col; }   // real page clipping
  void setFont(const uint8_t*f){ font=f; }
  void drawStr(int x,int y,const char*s){ int h = font==u8g2_font_helvB18_tr?18:10, w=h*6/10;
    for(int i=0;s[i];i++) for(int yy=y-h*7/10;yy<=y;yy++) for(int xx=0;xx<w-2;xx++) if((xx+yy)%3==0) drawPixel(x+i*w+xx,yy); }
};
