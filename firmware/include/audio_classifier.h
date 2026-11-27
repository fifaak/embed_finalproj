#pragma once

#include <stddef.h>
#include <stdint.h>
#include "types.h"

// After exporting Edge Impulse Arduino library into firmware/lib/, uncomment or
// add -DUSE_EDGE_IMPULSE in platformio.ini and set EI_HEADER_NAME.
// #define USE_EDGE_IMPULSE
#define EI_HEADER_NAME <sleepguardian_audio_inferencing.h>

class AudioClassifier {
public:
    bool begin();
    // Classifies 1 s @ 16 kHz mono int16_t PCM and IMMEDIATELY wipes RAM buffer (M7).
    AudioResult classifyAndWipe(int16_t* pcm, size_t nSamples);

private:
    float bandEnergy(const int16_t* samples, size_t count, float freqHz, float fsHz);
};
