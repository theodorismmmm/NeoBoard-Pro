#pragma once

#include <stdint.h>

namespace sidebar {

constexpr uint8_t kMagic0 = 0x54;
constexpr uint8_t kMagic1 = 0x4B;
constexpr uint16_t kMaxPayload = 1024;
constexpr uint16_t kFrameWidth = 240;
constexpr uint16_t kFrameHeight = 320;
constexpr uint8_t kKeyCount = 6;

enum class MsgType : uint8_t {
  Ping = 0x01,
  Pong = 0x02,
  SystemStats = 0x10,
  AiUsage = 0x11,
  ImageMeta = 0x20,
  ImageChunk = 0x21,
  ImageEnd = 0x22,
  OledText = 0x30,
  KeyBind = 0x40,
  KeyEvent = 0x41,
  LinkMode = 0x50,
  BatteryStatus = 0x51,
  Ack = 0x7F,
  Nack = 0x7E,
};

enum class LinkMode : uint8_t {
  Detached = 0,
  AttachedPogo = 1,
  StandaloneBle = 2,
};

struct __attribute__((packed)) LinkModePayload {
  uint8_t mode;
  uint8_t detect_level;
  uint8_t battery_percent;
  uint8_t reserved;
};

struct __attribute__((packed)) BatteryStatusPayload {
  uint8_t percent;
  uint8_t charging;
  uint16_t millivolts;
};

struct __attribute__((packed)) Header {
  uint8_t magic0;
  uint8_t magic1;
  uint8_t type;
  uint8_t flags;
  uint16_t length;
  uint16_t seq;
};

struct __attribute__((packed)) SystemStatsPayload {
  uint8_t cpu_percent;
  uint8_t mem_percent;
  uint8_t disk_percent;
  uint8_t battery_percent;
  uint32_t uptime_sec;
  uint16_t net_down_kbps;
  uint16_t net_up_kbps;
  char host[24];
};

struct __attribute__((packed)) AiUsagePayload {
  uint32_t prompt_tokens;
  uint32_t completion_tokens;
  uint32_t total_tokens;
  uint16_t requests;
  uint16_t errors;
  char model[32];
};

struct __attribute__((packed)) ImageMetaPayload {
  uint16_t width;
  uint16_t height;
  uint8_t format;
  uint8_t reserved;
  uint32_t byte_count;
};

struct __attribute__((packed)) ImageChunkPayload {
  uint32_t offset;
  uint16_t size;
};

struct __attribute__((packed)) OledTextPayload {
  uint8_t line;
  uint8_t align;
  char text[32];
};

struct __attribute__((packed)) KeyBindPayload {
  uint8_t key_index;
  uint8_t action;
  uint16_t param;
};

struct __attribute__((packed)) KeyEventPayload {
  uint8_t key_index;
  uint8_t pressed;
};

inline uint16_t crc16(const uint8_t *data, uint16_t len) {
  uint16_t crc = 0xFFFF;
  for (uint16_t i = 0; i < len; ++i) {
    crc ^= data[i];
    for (uint8_t b = 0; b < 8; ++b) {
      if (crc & 1) {
        crc = (crc >> 1) ^ 0xA001;
      } else {
        crc >>= 1;
      }
    }
  }
  return crc;
}

}
