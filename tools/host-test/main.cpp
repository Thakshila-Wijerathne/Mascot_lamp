#include <cstdio>
#include <vector>
#include <string>
#include <cstdint>
unsigned char FB[64][128];
extern const uint8_t u8g2_font_helvB18_tr[1]={0}; extern const uint8_t u8g2_font_helvB10_tr[1]={0};
static int nframe=0; static FILE* idx;
void delay(unsigned long ms){
  if(ms>=10000) return;              // scene gaps
  char n[64]; sprintf(n,"fr/%04d.pbm",nframe++);
  FILE*f=fopen(n,"w"); fprintf(f,"P1\n128 64\n");
  for(int y=0;y<64;y++){for(int x=0;x<128;x++) fprintf(f,"%d ",FB[y][x]); fprintf(f,"\n");} fclose(f);
  fprintf(idx,"%lu\n",ms);
}
#include "../../firmware/lamp_mascot_v2/lamp_mascot_v2.ino"
int main(){ idx=fopen("fr/durations.txt","w"); setup(); loop(); fclose(idx); printf("%d frames\n",nframe); }
