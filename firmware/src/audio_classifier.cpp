#include "audio_classifier.h"
#include "config.h"

#include <Arduino.h>
#include <math.h>
#include <string.h>

#ifdef USE_EDGE_IMPULSE
#include EI_HEADER_NAME
static const int16_t* s_eiPcmPtr = nullptr;
// Edge Impulse signal_t callback: copies `length` samples starting at `offset`
// from the current PCM window (s_eiPcmPtr) into `outPtr` as floats. Always returns 0.
static int eiSignalRead(size_t offset, size_t length, float* outPtr) {
    for (size_t i = 0; i < length; ++i) {
        outPtr[i] = static_cast<float>(s_eiPcmPtr[offset + i]);
    }
    return 0;
}
#elif __has_include("model_weights.h")
#define USE_TRAINED_MLP 1
#include "model_weights.h"
#endif

// Initialises the classifier. Nothing to set up for any backend yet; always returns true.
bool AudioClassifier::begin() {
    return true;
}

// Goertzel filter: returns the signal power at `freqHz`, normalised by n^2.
// Uses every 2nd sample (effective rate fsHz / 2, no anti-alias filter) to match
// the feature extraction in ml/train_and_benchmark.py. Returns 0 if there are no samples.
float AudioClassifier::bandEnergy(const int16_t* samples, size_t count, float freqHz, float fsHz) {
    const size_t step = 2;  // 8 kHz effective rate (matches ml/train_and_benchmark.py)
    const float effFs = fsHz / static_cast<float>(step);
    const size_t n = count / step;
    if (n == 0) return 0.0f;

    const float omega = 2.0f * static_cast<float>(M_PI) * freqHz / effFs;
    const float coeff = 2.0f * cosf(omega);
    float s1 = 0.0f, s2 = 0.0f;

    for (size_t i = 0; i < count; i += step) {
        const float x = static_cast<float>(samples[i]) / 32768.0f;
        const float s0 = x + coeff * s1 - s2;
        s2 = s1;
        s1 = s0;
    }
    const float pwr = s2 * s2 + s1 * s1 - coeff * s1 * s2;
    return fmaxf(pwr, 0.0f) / (static_cast<float>(n) * static_cast<float>(n));
}

// Classifies one PCM window into {ambient, snore, talking_alarm}, then zeroes `pcm`.
// Always computes rms_dbfs, then uses the backend selected at compile time:
//   USE_EDGE_IMPULSE : Edge Impulse run_classifier()
//   USE_TRAINED_MLP  : 20 hand-crafted features (RMS, ZCR, 20-frame stats, 14 Goertzel
//                      bands) -> StandardScaler -> 1 ReLU hidden layer -> softmax
//   otherwise        : fallback that always reports ambient (p_ambient = 1)
// The label is the class with the highest probability. Also fills model_version
// and inference_ms. The raw PCM is always wiped before returning (privacy M7).
AudioResult AudioClassifier::classifyAndWipe(int16_t* pcm, size_t nSamples) {
    const uint32_t t0 = millis();
    AudioResult out{};
    out.label = LABEL_AMBIENT;

    // 1. RMS dBFS proxy
    double sumSq = 0.0;
    for (size_t i = 0; i < nSamples; ++i) {
        const double x = static_cast<double>(pcm[i]) / 32768.0;
        sumSq += x * x;
    }
    const double rms = sqrt(sumSq / static_cast<double>(nSamples ? nSamples : 1));
    out.rms_dbfs = static_cast<float>(20.0 * log10(rms + 1e-6));

#ifdef USE_EDGE_IMPULSE
    strncpy(out.model_version, "ei-1dcnn-v1", sizeof(out.model_version) - 1);
    s_eiPcmPtr = pcm;
    signal_t signal;
    signal.total_length = nSamples;
    signal.get_data = &eiSignalRead;

    ei_impulse_result_t eiRes = {0};
    if (run_classifier(&signal, &eiRes, false) == EI_IMPULSE_OK) {
        for (size_t i = 0; i < EI_CLASSIFIER_LABEL_COUNT; ++i) {
            const char* name = eiRes.classification[i].label;
            const float val = eiRes.classification[i].value;
            if (strcmp(name, "snore") == 0) out.p_snore = val;
            else if (strcmp(name, "talking_alarm") == 0) out.p_talking_alarm = val;
            else if (strcmp(name, "ambient") == 0) out.p_ambient = val;
        }
    }
#elif defined(USE_TRAINED_MLP)
    // --- Trained 2-Layer On-MCU Neural Network (50% Real ESC-50 + 50% Synthetic) ---
    strncpy(out.model_version, SG_MODEL_VERSION, sizeof(out.model_version) - 1);

    float feat[SG_FEAT_DIM];
    feat[0] = out.rms_dbfs;

    // Overall ZCR
    size_t zc = 0;
    for (size_t i = 1; i < nSamples; ++i) {
        if ((pcm[i] >= 0) != (pcm[i - 1] >= 0)) zc++;
    }
    feat[1] = static_cast<float>(zc) / static_cast<float>(nSamples > 1 ? nSamples - 1 : 1);

    // 20 frames x 50 ms temporal statistics
    constexpr size_t kFrames = 20;
    const size_t fLen = nSamples / kFrames;
    float fRms[kFrames];
    float fZcr[kFrames];
    float fMean = 0.0f, fMax = 0.0f, fZcrMean = 0.0f;

    for (size_t f = 0; f < kFrames; ++f) {
        const size_t base = f * fLen;
        double acc = 0.0;
        size_t fz = 0;
        for (size_t j = 0; j < fLen; ++j) {
            const float v = static_cast<float>(pcm[base + j]) / 32768.0f;
            acc += static_cast<double>(v * v);
            if (j > 0 && ((pcm[base + j] >= 0) != (pcm[base + j - 1] >= 0))) fz++;
        }
        fRms[f] = sqrtf(static_cast<float>(acc / static_cast<double>(fLen ? fLen : 1)) + 1e-12f);
        fZcr[f] = static_cast<float>(fz) / static_cast<float>(fLen > 1 ? fLen - 1 : 1);
        fMean += fRms[f];
        if (fRms[f] > fMax) fMax = fRms[f];
        fZcrMean += fZcr[f];
    }
    fMean /= static_cast<float>(kFrames);
    fZcrMean /= static_cast<float>(kFrames);

    float fVar = 0.0f, fZcrVar = 0.0f;
    for (size_t f = 0; f < kFrames; ++f) {
        const float dr = fRms[f] - fMean;
        const float dz = fZcr[f] - fZcrMean;
        fVar += dr * dr;
        fZcrVar += dz * dz;
    }
    feat[2] = fMean;
    feat[3] = sqrtf(fVar / static_cast<float>(kFrames)) / (fMean + 1e-4f);
    feat[4] = fMax / (fMean + 1e-4f);
    feat[5] = sqrtf(fZcrVar / static_cast<float>(kFrames));

    // 14 log10 Goertzel frequency band energies
    for (size_t b = 0; b < 14; ++b) {
        const float pwr = bandEnergy(pcm, nSamples, SG_GOERTZEL_FREQS[b], AUDIO_SAMPLE_RATE_HZ);
        feat[6 + b] = log10f(pwr + 1e-9f);
    }

    // StandardScaler normalization
    float z[SG_FEAT_DIM];
    for (size_t i = 0; i < SG_FEAT_DIM; ++i) {
        z[i] = (feat[i] - SG_FEAT_MEAN[i]) / SG_FEAT_SCALE[i];
    }

    // Hidden layer (ReLU)
    float hid[SG_HIDDEN_DIM];
    for (size_t j = 0; j < SG_HIDDEN_DIM; ++j) {
        float acc = SG_B1[j];
        for (size_t i = 0; i < SG_FEAT_DIM; ++i) {
            acc += z[i] * SG_W1[i * SG_HIDDEN_DIM + j];
        }
        hid[j] = (acc > 0.0f) ? acc : 0.0f;
    }

    // Output layer (Softmax over {ambient, snore, talking_alarm})
    float logits[SG_NUM_CLASSES];
    float mx = -1e9f;
    for (size_t k = 0; k < SG_NUM_CLASSES; ++k) {
        float acc = SG_B2[k];
        for (size_t j = 0; j < SG_HIDDEN_DIM; ++j) {
            acc += hid[j] * SG_W2[j * SG_NUM_CLASSES + k];
        }
        logits[k] = acc;
        if (acc > mx) mx = acc;
    }
    const float e0 = expf(logits[0] - mx);
    const float e1 = expf(logits[1] - mx);
    const float e2 = expf(logits[2] - mx);
    const float denom = e0 + e1 + e2;

    out.p_ambient       = e0 / denom;
    out.p_snore         = e1 / denom;
    out.p_talking_alarm = e2 / denom;
#else
    strncpy(out.model_version, "sg-dsp-fallback", sizeof(out.model_version) - 1);
    out.p_ambient = 1.0f;
#endif

    out.label = LABEL_AMBIENT;
    float best = out.p_ambient;
    if (out.p_snore > best) {
        best = out.p_snore;
        out.label = LABEL_SNORE;
    }
    if (out.p_talking_alarm > best) {
        out.label = LABEL_TALKING_ALARM;
    }

    // M7 Privacy guarantee: immediately wipe raw PCM waveform in RAM
    memset(pcm, 0, nSamples * sizeof(int16_t));
    out.inference_ms = millis() - t0;
    return out;
}
