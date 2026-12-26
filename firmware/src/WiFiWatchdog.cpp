#include "WiFiWatchdog.h"

#include <WiFi.h>
#include <esp_event.h>
#include <esp_netif.h>
#include <esp_netif_net_stack.h>
#include <esp_wifi.h>
#include <lwip/netif.h>
#include <lwip/tcpip.h>

#include "Diagnostics.h"

namespace {
	// Under load a few sends fail now and then, and the next ones go
	const unsigned long stuckMs = 15000;
	const uint32_t stuckFailures = 10;

	// The Wi-Fi manager tries to connect every 10 seconds. A router that restarts is back in 2 to 5 minutes.
	const unsigned long restartWiFiMs = 60000;
	const unsigned long restartClockMs = 300000;

	// The live faces keep quiet for this long when beacons were missed, see findingWiFi()
	const unsigned long listenMs = 5000;
	const uint16_t patience = 15;		// Seconds without a beacon until the driver gives up. It's 6 otherwise.
	volatile unsigned long missedAt = 0;
	volatile uint32_t missed = 0;

	void beaconsMissed(void *, esp_event_base_t, int32_t, void *) {
		missedAt = millis() | 1;
		missed++;
	}

	netif_linkoutput_fn send = NULL;	// The station interface's own
	bool hooked = false;

	// Since the last frame that went. Written on lwIP's thread.
	volatile unsigned long failingSince = 0;
	volatile uint32_t failures = 0;

	err_t sendCounted(struct netif *netif, struct pbuf *p) {
		err_t err = send(netif, p);

		if (err == ERR_OK) {
			failures = 0;
		} else if (failures++ == 0) {
			failingSince = millis();
		}

		return err;
	}

	// On lwIP's thread, which is the only one that sends
	void hook(void *arg) {
		struct netif *netif = (struct netif *)arg;

		if (netif->linkoutput != sendCounted) {	// Starting Wi-Fi again can set it back
			send = netif->linkoutput;
			netif->linkoutput = sendCounted;
		}
	}

	// When it was connected and can't get back
	void recover() {
		static bool wasConnected = false;
		static unsigned long lostSince = 0, restartedAt = 0;
		unsigned long now = millis();

		if (WiFi.status() == WL_CONNECTED) {
			if (lostSince != 0) {
				hooked = false;
			}
			wasConnected = true;
			lostSince = 0;
			return;
		}

		// Not while someone is on the access point, perhaps to choose another network
		if (!wasConnected || WiFi.softAPgetStationNum() > 0) {
			return;
		}

		if (lostSince == 0) {
			lostSince = restartedAt = now | 1;
		} else if (now - lostSince > restartClockMs) {
			// Once, as it only comes here after it has been connected
			Serial.println("No Wi-Fi for 5 minutes, restarting");
			DIAG_EVENT("no Wi-Fi for 5 minutes, restarting the clock");
			ESP.restart();
		} else if (now - restartedAt > restartWiFiMs) {
			restartedAt = now;
			Serial.println("No Wi-Fi for a minute, restarting it");
			DIAG_EVENT("no Wi-Fi for %lu s, starting it again", (now - lostSince) / 1000);
			esp_wifi_stop();
			esp_wifi_start();
			esp_wifi_set_max_tx_power(WIFI_POWER_19_5dBm);		// It may send too weakly after a start, see setup()
		}
	}
}

bool WiFiWatchdog::hearsLittle() {
	return missedAt != 0 && millis() - missedAt < listenMs;
}

void WiFiWatchdog::loop() {
	recover();

	static uint32_t told = 0;
	static unsigned long toldAt = 0;
	if (missed != told && (toldAt == 0 || millis() - toldAt > 60000)) {
		DIAG_EVENT("beacons missed %u times", missed - told);
		told = missed;
		toldAt = millis() | 1;
	}

	if (!hooked) {
		esp_netif_t *station = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");	// Once Wi-Fi has started
		if (station != NULL) {
			hooked = tcpip_callback(hook, esp_netif_get_netif_impl(station)) == ERR_OK;
			static bool listens = false;
			listens = listens || esp_event_handler_register(WIFI_EVENT, WIFI_EVENT_STA_BEACON_TIMEOUT, beaconsMissed, NULL) == ESP_OK;
			esp_wifi_set_inactive_time(WIFI_IF_STA, patience);		// Again after Wi-Fi was restarted
		}
		return;
	}

	if (failures >= stuckFailures && millis() - failingSince > stuckMs) {
		failures = 0;
		Serial.println("Wi-Fi couldn't send for 15 seconds, reconnecting");
		WiFi.reconnect();
	}
}
