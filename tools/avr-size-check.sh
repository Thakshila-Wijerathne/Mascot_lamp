#!/bin/bash
set -e
B=/home/claude/avrbuild; O=$B/out; rm -rf $O; mkdir -p $O
SK=$1
FL="-mmcu=atmega328p -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_NANO -DARDUINO_ARCH_AVR -Os -w -ffunction-sections -fdata-sections -flto -fno-fat-lto-objects"
INC="-I$B/core/cores/arduino -I$B/core/variants/eightanaloginputs -I$B/core/variants/standard -I$B/core/libraries/Wire/src -I$B/core/libraries/Wire/src/utility -I$B/core/libraries/SPI/src -I$B/u8g2/src -I$B/u8g2/src/clib"
n=0
for f in $B/core/cores/arduino/*.c $B/core/libraries/Wire/src/utility/*.c $B/u8g2/src/clib/*.c; do n=$((n+1)); avr-gcc -c $FL $INC -std=gnu11 $f -o $O/c$n.o; done
for f in $B/core/cores/arduino/*.cpp $B/core/libraries/Wire/src/*.cpp $B/core/libraries/SPI/src/*.cpp $B/u8g2/src/*.cpp; do n=$((n+1)); avr-g++ -c $FL $INC -std=gnu++11 -fpermissive -fno-exceptions -fno-threadsafe-statics $f -o $O/p$n.o; done
for f in $B/core/cores/arduino/*.S; do n=$((n+1)); avr-gcc -c -x assembler-with-cpp $FL $INC $f -o $O/s$n.o; done
cp $SK/*.ino $O/sketch.cpp; sed -i '1i #include <Arduino.h>' $O/sketch.cpp
avr-g++ -c $FL $INC -I$SK -std=gnu++11 -fno-exceptions -fno-threadsafe-statics $O/sketch.cpp -o $O/sketch.o
avr-gcc -mmcu=atmega328p -Os -flto -fuse-linker-plugin -Wl,--gc-sections $O/*.o -o $O/sketch.elf -lm
avr-size -C --mcu=atmega328p $O/sketch.elf
