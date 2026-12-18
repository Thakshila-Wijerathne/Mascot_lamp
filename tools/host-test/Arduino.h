#pragma once
#include <cstdint>
#include <cstdlib>
#include <algorithm>
#include "avr/pgmspace.h"
#define A0 0
using std::min;
inline long random(long n){ return rand()%n; }
inline void randomSeed(long){}
inline int analogRead(int){ return 0; }
void delay(unsigned long ms);
