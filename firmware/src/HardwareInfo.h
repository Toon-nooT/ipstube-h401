#ifndef _HARDWARE_INFO_H
#define _HARDWARE_INFO_H

class AsyncWebServer;

/*
 * What the clock is made of, for the Info page: GET /hardware, as JSON. The chip, the kind of clock this firmware is
 * for, and the partitions of the flash with how much of each is in use.
 */
namespace HardwareInfo {
	void addRoutes(AsyncWebServer *server);
}

#endif
