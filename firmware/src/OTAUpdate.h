#ifndef _OTA_UPDATE_H
#define _OTA_UPDATE_H

#ifdef OTA_UPDATE

class AsyncWebServer;

/*
 * Installs new firmware over Wi-Fi. Needs a partition table with two app partitions, see
 * partitions_8M_ota.csv, and OTA_UPDATE defined as the name of the build, such as "ipstube_dim".
 *
 *   GET /update                        what's running, as JSON
 *   POST /update, a file firmware.bin  goes into the partition that isn't in use, and the clock restarts with it
 *   POST /update, a file app.html.gz   replaces the web UI's main page, which isn't in the firmware
 *
 * A POST needs the header X-Update, with any value. A page of another site can't send that, so it can't
 * install anything through the browser of someone on the same network.
 *
 * Firmware is only taken if it's for this kind of clock, and whole. It then has to prove itself: until it has
 * been on Wi-Fi for a while, any restart goes back to the firmware before it, and so does no Wi-Fi at all.
 */
namespace OTAUpdate {
	void addRoutes(AsyncWebServer *server);

	// To be called often, by the task that draws: if that hangs, new firmware isn't kept
	void loop();
}

#endif

#endif
