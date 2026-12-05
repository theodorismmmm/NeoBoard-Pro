#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/drivers/display.h>
#include <zephyr/display/cfb.h>
#include <zmk/event_manager.h>
#include <zmk/events/split_peripheral_status_changed.h>

static const struct device *oled = DEVICE_DT_GET(DT_NODELABEL(sidebar_oled));
static bool ready;
static bool linked;
static struct k_work redraw_work;

static void redraw(struct k_work *work) {
    if (!ready) {
        return;
    }
    cfb_framebuffer_clear(oled, false);
    cfb_print(oled, "NEOBOARD PRO", 0, 0);
    cfb_print(oled, linked ? "SIDEBAR  LINK" : "SIDEBAR  ----", 0, 16);
    cfb_framebuffer_finalize(oled);
}

static int sidebar_oled_listener(const zmk_event_t *eh) {
    const struct zmk_split_peripheral_status_changed *ev = as_zmk_split_peripheral_status_changed(eh);
    if (ev) {
        linked = ev->connected;
        k_work_submit(&redraw_work);
    }
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(sidebar_oled, sidebar_oled_listener);
ZMK_SUBSCRIPTION(sidebar_oled, zmk_split_peripheral_status_changed);

static int sidebar_oled_init(void) {
    k_work_init(&redraw_work, redraw);
    if (!device_is_ready(oled)) {
        return -ENODEV;
    }
    if (display_set_pixel_format(oled, PIXEL_FORMAT_MONO10) != 0) {
        display_set_pixel_format(oled, PIXEL_FORMAT_MONO01);
    }
    if (cfb_framebuffer_init(oled) != 0) {
        return -EIO;
    }
    cfb_framebuffer_set_font(oled, 0);
    display_blanking_off(oled);
    ready = true;
    k_work_submit(&redraw_work);
    return 0;
}

SYS_INIT(sidebar_oled_init, APPLICATION, 90);
