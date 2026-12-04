#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <Adafruit_SSD1306.h>
#include "protocol.h"
#include "display_link.h"

#if defined(ARDUINO_ARCH_RP2040)
constexpr uint8_t PIN_TFT_CS = 17;
constexpr uint8_t PIN_TFT_DC = 16;
constexpr uint8_t PIN_TFT_RST = 20;
constexpr uint8_t PIN_TFT_BL = 21;
constexpr uint8_t PIN_OLED_SDA = 4;
constexpr uint8_t PIN_OLED_SCL = 5;
constexpr uint8_t PIN_ROWS[3] = {6, 7, 8};
constexpr uint8_t PIN_COLS[2] = {9, 10};
constexpr uint8_t PIN_LINK_TX = 0;
constexpr uint8_t PIN_LINK_RX = 1;
#ifndef PIN_DETECT
#define PIN_DETECT 14
#endif
#ifndef PIN_BAT_ADC
#define PIN_BAT_ADC 26
#endif
#define LINK_SERIAL Serial1
#elif defined(ARDUINO_ARCH_NRF52)
constexpr uint8_t PIN_TFT_CS = 7;
constexpr uint8_t PIN_TFT_DC = 11;
constexpr uint8_t PIN_TFT_RST = 12;
constexpr uint8_t PIN_TFT_BL = 13;
constexpr uint8_t PIN_OLED_SDA = 24;
constexpr uint8_t PIN_OLED_SCL = 25;
constexpr uint8_t PIN_ROWS[3] = {2, 3, 4};
constexpr uint8_t PIN_COLS[2] = {5, 9};
constexpr uint8_t PIN_LINK_TX = 16;
constexpr uint8_t PIN_LINK_RX = 15;
#ifndef PIN_DETECT
#define PIN_DETECT 14
#endif
#ifndef PIN_BAT_ADC
#define PIN_BAT_ADC A0
#endif
#define LINK_SERIAL Serial1
#else
constexpr uint8_t PIN_TFT_CS = 17;
constexpr uint8_t PIN_TFT_DC = 16;
constexpr uint8_t PIN_TFT_RST = 20;
constexpr uint8_t PIN_TFT_BL = 21;
constexpr uint8_t PIN_OLED_SDA = 4;
constexpr uint8_t PIN_OLED_SCL = 5;
constexpr uint8_t PIN_ROWS[3] = {6, 7, 8};
constexpr uint8_t PIN_COLS[2] = {9, 10};
constexpr uint8_t PIN_LINK_TX = 0;
constexpr uint8_t PIN_LINK_RX = 1;
#ifndef PIN_DETECT
#define PIN_DETECT 14
#endif
#ifndef PIN_BAT_ADC
#define PIN_BAT_ADC 26
#endif
#define LINK_SERIAL Serial1
#endif

#ifndef SIDEBAR_BAUD
#define SIDEBAR_BAUD 115200
#endif

#ifndef SIDEBAR_HAS_BLE
#define SIDEBAR_HAS_BLE 0
#endif

Adafruit_ST7789 tft = Adafruit_ST7789(PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST);
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
sidebar::DisplayLink link(LINK_SERIAL);

uint8_t rx_payload[sidebar::kMaxPayload];
uint8_t image_line[sidebar::kFrameWidth * 2];
uint32_t image_bytes_received = 0;
uint16_t image_w = 0;
uint16_t image_h = 0;
uint8_t image_format = 0;

sidebar::SystemStatsPayload last_stats{};
sidebar::AiUsagePayload last_ai{};
bool have_stats = false;
bool have_ai = false;

uint8_t key_actions[sidebar::kKeyCount] = {0, 1, 2, 3, 4, 5};
uint16_t key_params[sidebar::kKeyCount] = {0};
bool key_prev[sidebar::kKeyCount] = {false};
char oled_lines[4][33] = {{0}};
sidebar::LinkMode current_mode = sidebar::LinkMode::Detached;
bool detect_attached = false;
uint8_t local_battery_percent = 100;
uint32_t last_mode_ms = 0;
uint32_t last_bat_ms = 0;

void refresh_oled();

const char *mode_label() {
  switch (current_mode) {
    case sidebar::LinkMode::AttachedPogo:
      return "attached pogo";
    case sidebar::LinkMode::StandaloneBle:
      return "standalone ble";
    default:
      return "detached";
  }
}

void draw_idle_tft() {
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextWrap(false);
  tft.setTextColor(ST77XX_WHITE);
  tft.setTextSize(2);
  tft.setCursor(16, 24);
  tft.print("the-keyboard");
  tft.setTextSize(1);
  tft.setCursor(16, 56);
  tft.print("sidebar ready");
  tft.setCursor(16, 72);
  tft.print("author theodorismmmm");
  tft.setCursor(16, 92);
  tft.print(mode_label());
  tft.setCursor(16, 108);
  tft.printf("bat %u%%", local_battery_percent);
}

bool read_detect_attached() {
  return digitalRead(PIN_DETECT) == LOW;
}

uint8_t read_battery_percent() {
  const int raw = analogRead(PIN_BAT_ADC);
  const float volts = (raw / 1023.0f) * 3.6f * 2.0f;
  if (volts <= 3.3f) {
    return 0;
  }
  if (volts >= 4.15f) {
    return 100;
  }
  return static_cast<uint8_t>((volts - 3.3f) * 100.0f / 0.85f);
}

void publish_mode() {
  sidebar::LinkModePayload payload{};
  payload.mode = static_cast<uint8_t>(current_mode);
  payload.detect_level = detect_attached ? 1 : 0;
  payload.battery_percent = local_battery_percent;
  link.send(sidebar::MsgType::LinkMode, reinterpret_cast<const uint8_t *>(&payload), sizeof(payload));
}

void update_link_mode(bool force = false) {
  const bool attached = read_detect_attached();
  sidebar::LinkMode next = sidebar::LinkMode::Detached;
  if (attached) {
    next = sidebar::LinkMode::AttachedPogo;
  } else if (SIDEBAR_HAS_BLE) {
    next = sidebar::LinkMode::StandaloneBle;
  }
  if (force || attached != detect_attached || next != current_mode) {
    detect_attached = attached;
    current_mode = next;
    strncpy(oled_lines[1], mode_label(), 32);
    oled_lines[1][32] = '\0';
    snprintf(oled_lines[2], 33, "bat %u%%", local_battery_percent);
    refresh_oled();
    draw_idle_tft();
    publish_mode();
  }
}

void refresh_oled() {
  oled.clearDisplay();
  oled.setTextSize(1);
  oled.setTextColor(SSD1306_WHITE);
  for (uint8_t i = 0; i < 4; ++i) {
    oled.setCursor(0, i * 16);
    oled.print(oled_lines[i]);
  }
  if (have_stats) {
    oled.setCursor(0, 0);
    oled.printf("CPU %u%% MEM %u%%", last_stats.cpu_percent, last_stats.mem_percent);
    oled.setCursor(0, 16);
    oled.printf("BAT %u%% DN %u", last_stats.battery_percent, last_stats.net_down_kbps);
  }
  if (have_ai) {
    oled.setCursor(0, 32);
    oled.printf("AI %lu tok", static_cast<unsigned long>(last_ai.total_tokens));
    oled.setCursor(0, 48);
    oled.print(last_ai.model);
  }
  oled.display();
}

void apply_stats(const sidebar::SystemStatsPayload &s) {
  last_stats = s;
  have_stats = true;
  tft.fillRect(0, 260, 240, 60, ST77XX_BLACK);
  tft.setTextColor(ST77XX_CYAN);
  tft.setTextSize(1);
  tft.setCursor(8, 268);
  tft.printf("CPU %u%%  MEM %u%%  DSK %u%%", s.cpu_percent, s.mem_percent, s.disk_percent);
  tft.setCursor(8, 284);
  tft.printf("BAT %u%%  %s", s.battery_percent, s.host);
  tft.setCursor(8, 300);
  tft.printf("NET %u/%u kbps  up %lus", s.net_down_kbps, s.net_up_kbps,
             static_cast<unsigned long>(s.uptime_sec));
  refresh_oled();
}

void apply_ai(const sidebar::AiUsagePayload &a) {
  last_ai = a;
  have_ai = true;
  tft.fillRect(0, 200, 240, 56, ST77XX_BLACK);
  tft.setTextColor(ST77XX_YELLOW);
  tft.setTextSize(1);
  tft.setCursor(8, 208);
  tft.printf("model %s", a.model);
  tft.setCursor(8, 224);
  tft.printf("prompt %lu  completion %lu", static_cast<unsigned long>(a.prompt_tokens),
             static_cast<unsigned long>(a.completion_tokens));
  tft.setCursor(8, 240);
  tft.printf("total %lu  req %u  err %u", static_cast<unsigned long>(a.total_tokens), a.requests,
             a.errors);
  refresh_oled();
}

void handle_image_meta(const sidebar::ImageMetaPayload &meta) {
  image_w = meta.width;
  image_h = meta.height;
  image_format = meta.format;
  image_bytes_received = 0;
  if (image_w > sidebar::kFrameWidth) {
    image_w = sidebar::kFrameWidth;
  }
  if (image_h > sidebar::kFrameHeight) {
    image_h = sidebar::kFrameHeight;
  }
  tft.fillScreen(ST77XX_BLACK);
}

void handle_image_chunk(const uint8_t *payload, uint16_t length) {
  if (length < sizeof(sidebar::ImageChunkPayload)) {
    return;
  }
  sidebar::ImageChunkPayload chunk{};
  memcpy(&chunk, payload, sizeof(chunk));
  const uint8_t *pixels = payload + sizeof(chunk);
  const uint16_t data_len = length - sizeof(chunk);
  if (chunk.size > data_len) {
    return;
  }
  if (image_format == 1) {
    const uint16_t row = static_cast<uint16_t>(chunk.offset / (image_w * 2));
    if (row < image_h && chunk.size <= sizeof(image_line)) {
      memcpy(image_line, pixels, chunk.size);
      tft.startWrite();
      tft.setAddrWindow(0, row, image_w, 1);
      tft.writePixels(reinterpret_cast<uint16_t *>(image_line), image_w, true, false);
      tft.endWrite();
    }
  }
  image_bytes_received += chunk.size;
}

void handle_oled_text(const sidebar::OledTextPayload &t) {
  if (t.line > 3) {
    return;
  }
  strncpy(oled_lines[t.line], t.text, 32);
  oled_lines[t.line][32] = '\0';
  refresh_oled();
}

void handle_key_bind(const sidebar::KeyBindPayload &b) {
  if (b.key_index >= sidebar::kKeyCount) {
    return;
  }
  key_actions[b.key_index] = b.action;
  key_params[b.key_index] = b.param;
}

void scan_keys() {
  for (uint8_t col = 0; col < 2; ++col) {
    for (uint8_t c = 0; c < 2; ++c) {
      pinMode(PIN_COLS[c], INPUT);
    }
    pinMode(PIN_COLS[col], OUTPUT);
    digitalWrite(PIN_COLS[col], LOW);
    delayMicroseconds(30);
    for (uint8_t row = 0; row < 3; ++row) {
      const uint8_t i = static_cast<uint8_t>(row * 2 + col);
      const bool pressed = digitalRead(PIN_ROWS[row]) == LOW;
      if (pressed != key_prev[i]) {
        key_prev[i] = pressed;
        sidebar::KeyEventPayload ev{};
        ev.key_index = i;
        ev.pressed = pressed ? 1 : 0;
        link.send(sidebar::MsgType::KeyEvent, reinterpret_cast<const uint8_t *>(&ev), sizeof(ev));
        if (pressed) {
          oled.fillRect(110, i * 10, 18, 8, SSD1306_WHITE);
        } else {
          oled.fillRect(110, i * 10, 18, 8, SSD1306_BLACK);
        }
        oled.display();
      }
    }
    pinMode(PIN_COLS[col], INPUT);
  }
}

void dispatch(const sidebar::Header &hdr, const uint8_t *payload) {
  using sidebar::MsgType;
  const auto type = static_cast<MsgType>(hdr.type);
  switch (type) {
    case MsgType::Ping: {
      link.send(MsgType::Pong, payload, hdr.length);
      break;
    }
    case MsgType::SystemStats: {
      if (hdr.length >= sizeof(sidebar::SystemStatsPayload)) {
        sidebar::SystemStatsPayload s{};
        memcpy(&s, payload, sizeof(s));
        apply_stats(s);
        link.send(MsgType::Ack, nullptr, 0);
      }
      break;
    }
    case MsgType::AiUsage: {
      if (hdr.length >= sizeof(sidebar::AiUsagePayload)) {
        sidebar::AiUsagePayload a{};
        memcpy(&a, payload, sizeof(a));
        apply_ai(a);
        link.send(MsgType::Ack, nullptr, 0);
      }
      break;
    }
    case MsgType::ImageMeta: {
      if (hdr.length >= sizeof(sidebar::ImageMetaPayload)) {
        sidebar::ImageMetaPayload meta{};
        memcpy(&meta, payload, sizeof(meta));
        handle_image_meta(meta);
        link.send(MsgType::Ack, nullptr, 0);
      }
      break;
    }
    case MsgType::ImageChunk: {
      handle_image_chunk(payload, hdr.length);
      break;
    }
    case MsgType::ImageEnd: {
      link.send(MsgType::Ack, nullptr, 0);
      break;
    }
    case MsgType::OledText: {
      if (hdr.length >= sizeof(sidebar::OledTextPayload)) {
        sidebar::OledTextPayload t{};
        memcpy(&t, payload, sizeof(t));
        handle_oled_text(t);
        link.send(MsgType::Ack, nullptr, 0);
      }
      break;
    }
    case MsgType::KeyBind: {
      if (hdr.length >= sizeof(sidebar::KeyBindPayload)) {
        sidebar::KeyBindPayload b{};
        memcpy(&b, payload, sizeof(b));
        handle_key_bind(b);
        link.send(MsgType::Ack, nullptr, 0);
      }
      break;
    }
    default:
      link.send(MsgType::Nack, nullptr, 0);
      break;
  }
}

void setup() {
  pinMode(PIN_TFT_BL, OUTPUT);
  digitalWrite(PIN_TFT_BL, HIGH);
  pinMode(PIN_DETECT, INPUT_PULLUP);

  for (uint8_t r = 0; r < 3; ++r) {
    pinMode(PIN_ROWS[r], INPUT_PULLUP);
  }
  for (uint8_t c = 0; c < 2; ++c) {
    pinMode(PIN_COLS[c], INPUT);
  }

  SPI.begin();
  tft.init(240, 320);
  tft.setRotation(0);
  tft.fillScreen(ST77XX_BLACK);

#if defined(ARDUINO_ARCH_RP2040)
  Wire.setSDA(PIN_OLED_SDA);
  Wire.setSCL(PIN_OLED_SCL);
  Wire.begin();
  LINK_SERIAL.setTX(PIN_LINK_TX);
  LINK_SERIAL.setRX(PIN_LINK_RX);
#else
  Wire.begin();
#endif
  if (oled.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    strncpy(oled_lines[0], "the-keyboard", 32);
    strncpy(oled_lines[1], "sidebar online", 32);
    strncpy(oled_lines[2], "detect wait", 32);
    strncpy(oled_lines[3], "theodorismmmm", 32);
    refresh_oled();
  }

  LINK_SERIAL.begin(SIDEBAR_BAUD);
  link.begin();
  local_battery_percent = read_battery_percent();
  update_link_mode(true);
  last_mode_ms = millis();
  last_bat_ms = millis();
}

void loop() {
  const uint32_t now = millis();
  if (now - last_bat_ms > 2000) {
    local_battery_percent = read_battery_percent();
    last_bat_ms = now;
  }
  if (now - last_mode_ms > 100) {
    update_link_mode(false);
    last_mode_ms = now;
  }

  sidebar::Header hdr{};
  if (current_mode == sidebar::LinkMode::AttachedPogo || current_mode == sidebar::LinkMode::StandaloneBle) {
    if (link.poll(hdr, rx_payload, sizeof(rx_payload))) {
      dispatch(hdr, rx_payload);
    }
  }
  scan_keys();
  delay(1);
}
