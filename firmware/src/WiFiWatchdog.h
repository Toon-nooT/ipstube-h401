#ifndef WIFIWATCHDOG_H_
#define WIFIWATCHDOG_H_

/*
 * Reconnects Wi-Fi when it can't send. A burst of web traffic while memory is short can leave the
 * Wi-Fi driver refusing everything it's given to send, for good, though it still receives and stays
 * connected. The clock then looks frozen: no ping, web UI, weather or MQTT. Reconnecting clears it.
 *
 * Also restarts Wi-Fi when the connection was lost and can't be made again for a minute, and the clock,
 * once, after 5. A clock was seen to stay off the network for an hour, until its plug was pulled.
 */
namespace WiFiWatchdog {
	void loop();	// Every so often, from one task

	// For some seconds after beacons of the router were missed
	bool hearsLittle();
}

#endif /* WIFIWATCHDOG_H_ */
