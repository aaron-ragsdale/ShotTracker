#include <Arduino.h>
#include "esp_camera.h"
#include "driver/i2s_std.h"
#include "esp_timer.h"
#include <atomic>

// Rev A: OV5640 sensor D2..D9 -> driver d0..d7
constexpr int PIN_D0 = 6, PIN_D1 = 5, PIN_D2 = 15, PIN_D3 = 7;
constexpr int PIN_D4 = 17, PIN_D5 = 16, PIN_D6 = 8, PIN_D7 = 18;
constexpr int PIN_XCLK = 10, PIN_PCLK = 9, PIN_VSYNC = 11, PIN_HREF = 12;
constexpr int PIN_SDA = 14, PIN_SCL = 13, PIN_RESET = 4;
constexpr int PIN_MIC_BCLK = 1, PIN_MIC_WS = 2, PIN_MIC_SD = 42;

i2s_chan_handle_t rx = nullptr;
bool cameraOK = false;
std::atomic<uint32_t> micSamples{0}, micPeak{0}, micErrors{0};

bool startCamera() {
  if (!psramFound()) {
    Serial.println("PSRAM missing; check board and OPI PSRAM option.");
    return false;
  }
  camera_config_t c{};
  c.ledc_channel = LEDC_CHANNEL_0; c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = PIN_D0; c.pin_d1 = PIN_D1; c.pin_d2 = PIN_D2; c.pin_d3 = PIN_D3;
  c.pin_d4 = PIN_D4; c.pin_d5 = PIN_D5; c.pin_d6 = PIN_D6; c.pin_d7 = PIN_D7;
  c.pin_xclk = PIN_XCLK; c.pin_pclk = PIN_PCLK; c.pin_vsync = PIN_VSYNC; c.pin_href = PIN_HREF;
  c.pin_sccb_sda = PIN_SDA; c.pin_sccb_scl = PIN_SCL;
  c.pin_pwdn = -1; c.pin_reset = PIN_RESET;
  c.xclk_freq_hz = 24000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAMESIZE_QVGA;
  c.jpeg_quality = 12;
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  esp_err_t result = esp_camera_init(&c);
  if (result != ESP_OK) {
    Serial.printf("Camera init error: 0x%x\n", result);
    return false;
  }
  return true;
}

bool startMic() {
  i2s_chan_config_t chan = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_AUTO, I2S_ROLE_MASTER);
  if (i2s_new_channel(&chan, nullptr, &rx) != ESP_OK) return false;
  i2s_std_config_t conf{};
  conf.clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(16000);
  // INMP441 requires 64 clocks per stereo word. Capture both 32-bit slots.
  conf.slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO);
  conf.gpio_cfg.mclk = I2S_GPIO_UNUSED;
  conf.gpio_cfg.bclk = (gpio_num_t)PIN_MIC_BCLK;
  conf.gpio_cfg.ws = (gpio_num_t)PIN_MIC_WS;
  conf.gpio_cfg.dout = I2S_GPIO_UNUSED;
  conf.gpio_cfg.din = (gpio_num_t)PIN_MIC_SD;
  if (i2s_channel_init_std_mode(rx, &conf) != ESP_OK || i2s_channel_enable(rx) != ESP_OK) {
    i2s_del_channel(rx); rx = nullptr; return false;
  }
  return true;
}

void micTask(void*) {
  int32_t stereo[256];
  while (true) {
    size_t received = 0;
    if (i2s_channel_read(rx, stereo, sizeof(stereo), &received, 100) != ESP_OK) {
      micErrors.fetch_add(1); vTaskDelay(pdMS_TO_TICKS(1)); continue;
    }
    uint32_t peak = 0;
    size_t count = received / (2 * sizeof(int32_t));
    for (size_t i = 0; i < count; ++i) {
      const int32_t sample = stereo[2*i] >> 8; // signed 24-bit left slot
      const uint32_t mag = sample < 0 ? (uint32_t)(-sample) : (uint32_t)sample;
      if (mag > peak) peak = mag;
    }
    micSamples.fetch_add(count);
    uint32_t old = micPeak.load();
    while (peak > old && !micPeak.compare_exchange_weak(old, peak)) {}
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.printf("Rev A PSRAM: %u bytes\n", ESP.getPsramSize());
  cameraOK = startCamera();
  Serial.println(cameraOK ? "camera OK" : "camera failed");
  if (startMic()) {
    if (xTaskCreate(micTask, "mic", 4096, nullptr, 2, nullptr) != pdPASS)
      Serial.println("mic task failed");
    else Serial.println("mic I2S OK");
  } else Serial.println("mic I2S init failed");
}

void loop() {
  static uint32_t frames = 0, bytes = 0, errors = 0;
  static uint32_t last = millis();
  if (cameraOK) {
    camera_fb_t* f = esp_camera_fb_get();
    if (f) { ++frames; bytes += f->len; esp_camera_fb_return(f); }
    else { ++errors; delay(2); }
  } else delay(10);
  const uint32_t now = millis(), elapsed = now - last;
  if (elapsed >= 1000) {
    Serial.printf("t_us=%lld,frames=%lu,fps=%.1f,jpeg_bytes=%lu,cam_errors=%lu,mic_samples=%lu,mic_peak=%lu,mic_errors=%lu\n",
      (long long)esp_timer_get_time(), (unsigned long)frames, 1000.0f * frames / elapsed,
      (unsigned long)bytes, (unsigned long)errors, (unsigned long)micSamples.exchange(0),
      (unsigned long)micPeak.exchange(0), (unsigned long)micErrors.exchange(0));
    frames = bytes = errors = 0; last = now;
  }
}
