#pragma once

#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "config.h"
#include "types.h"

// ============================================================================
// E4 Reliable Delivery — 600-slot PSRAM Ring Buffer (10 min @ 1 pkt/s)
// Supports cumulative ACK up to seq N and ambient-first eviction when full.
// ============================================================================
class PsramPacketRing {
public:
    PsramPacketRing() : slots_(nullptr), capacity_(0), count_(0), dropped_(0) {}

    bool begin(NodePacket* storage, size_t capacity) {
        slots_ = storage;
        capacity_ = capacity;
        count_ = 0;
        dropped_ = 0;
        if (!slots_ || capacity_ == 0) return false;
        memset(slots_, 0, capacity_ * sizeof(NodePacket));
        return true;
    }

    bool append(const NodePacket& pkt) {
        if (!slots_) return false;
        if (count_ < capacity_) {
            slots_[count_] = pkt;
            slots_[count_].in_use = true;
            count_++;
            return true;
        }
        // Full: evict oldest ambient packet first so snore/talking_alarm survive
        size_t evict = 0;
        for (size_t i = 0; i < count_; ++i) {
            if (slots_[i].label == LABEL_AMBIENT) {
                evict = i;
                break;
            }
        }
        for (size_t i = evict + 1; i < count_; ++i) {
            slots_[i - 1] = slots_[i];
        }
        slots_[count_ - 1] = pkt;
        slots_[count_ - 1].in_use = true;
        dropped_++;
        return false;
    }

    // Free every slot with seq <= ackSeq (Step 2.3.4)
    size_t ackUpTo(uint32_t ackSeq) {
        if (!slots_ || count_ == 0) return 0;
        size_t writeIdx = 0;
        size_t freed = 0;
        for (size_t i = 0; i < count_; ++i) {
            if (slots_[i].seq <= ackSeq) {
                freed++;
            } else {
                if (writeIdx != i) slots_[writeIdx] = slots_[i];
                writeIdx++;
            }
        }
        count_ = writeIdx;
        return freed;
    }

    NodePacket* at(size_t idx) { return (idx < count_) ? &slots_[idx] : nullptr; }
    size_t size() const { return count_; }
    uint32_t dropped() const { return dropped_; }

private:
    NodePacket* slots_;
    size_t capacity_;
    size_t count_;
    uint32_t dropped_;
};
