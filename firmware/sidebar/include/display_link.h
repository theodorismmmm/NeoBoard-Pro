#pragma once

#include <Arduino.h>
#include <string.h>
#include "protocol.h"

namespace sidebar {

class DisplayLink {
 public:
  explicit DisplayLink(Stream &stream)
      : stream_(stream), seq_(0), state_(0), idx_(0), body_len_(0), crc_idx_(0) {}

  void begin() {
    state_ = 0;
    idx_ = 0;
    body_len_ = 0;
    crc_idx_ = 0;
  }

  bool poll(Header &hdr, uint8_t *payload, uint16_t payload_cap) {
    while (stream_.available() > 0) {
      const uint8_t b = static_cast<uint8_t>(stream_.read());
      switch (state_) {
        case 0:
          if (b == kMagic0) {
            hdr_buf_[0] = b;
            idx_ = 1;
            state_ = 1;
          }
          break;
        case 1:
          if (b == kMagic1) {
            hdr_buf_[1] = b;
            idx_ = 2;
            state_ = 2;
          } else if (b == kMagic0) {
            hdr_buf_[0] = b;
            idx_ = 1;
            state_ = 1;
          } else {
            state_ = 0;
            idx_ = 0;
          }
          break;
        case 2:
          hdr_buf_[idx_++] = b;
          if (idx_ >= sizeof(Header)) {
            memcpy(&pending_, hdr_buf_, sizeof(Header));
            if (pending_.magic0 != kMagic0 || pending_.magic1 != kMagic1 ||
                pending_.length > kMaxPayload || pending_.length > payload_cap) {
              state_ = 0;
              idx_ = 0;
              break;
            }
            body_len_ = pending_.length;
            idx_ = 0;
            crc_idx_ = 0;
            state_ = (body_len_ > 0) ? 3 : 4;
          }
          break;
        case 3:
          payload[idx_++] = b;
          if (idx_ >= body_len_) {
            crc_idx_ = 0;
            state_ = 4;
          }
          break;
        case 4:
          crc_buf_[crc_idx_++] = b;
          if (crc_idx_ >= 2) {
            const uint16_t got =
                static_cast<uint16_t>(crc_buf_[0] | (static_cast<uint16_t>(crc_buf_[1]) << 8));
            const uint16_t calc = crc16(payload, body_len_);
            state_ = 0;
            idx_ = 0;
            if (got == calc) {
              hdr = pending_;
              return true;
            }
          }
          break;
        default:
          state_ = 0;
          break;
      }
    }
    return false;
  }

  bool send(MsgType type, const uint8_t *payload, uint16_t length, uint8_t flags = 0) {
    if (length > kMaxPayload) {
      return false;
    }
    Header hdr{};
    hdr.magic0 = kMagic0;
    hdr.magic1 = kMagic1;
    hdr.type = static_cast<uint8_t>(type);
    hdr.flags = flags;
    hdr.length = length;
    hdr.seq = seq_++;
    stream_.write(reinterpret_cast<const uint8_t *>(&hdr), sizeof(hdr));
    if (length > 0 && payload != nullptr) {
      stream_.write(payload, length);
    }
    const uint16_t crc = crc16(payload == nullptr ? empty_ : payload, length);
    stream_.write(static_cast<uint8_t>(crc & 0xFF));
    stream_.write(static_cast<uint8_t>((crc >> 8) & 0xFF));
    return true;
  }

 private:
  Stream &stream_;
  uint16_t seq_;
  uint8_t state_;
  uint16_t idx_;
  uint16_t body_len_;
  uint8_t crc_idx_;
  uint8_t hdr_buf_[sizeof(Header)];
  uint8_t crc_buf_[2];
  Header pending_{};
  static inline const uint8_t empty_[1] = {0};
};

}
