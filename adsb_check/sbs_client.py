"""Feeds decoded SBS messages into an AircraftTracker.

Two sources are supported: a live TCP connection to dump1090's SBS port
(normally 30003), and a replay of a saved log file — useful for demos and
tests when no receiver is attached.
"""

import logging
import socket
import time

from .sbs_parser import parse_sbs_line

logger = logging.getLogger(__name__)

RECONNECT_DELAY_S = 3


class SBSClient:
    def __init__(self, tracker, on_update=None):
        self.tracker = tracker
        self.on_update = on_update

    def _dispatch(self, fields, received_at):
        aircraft, anomalies = self.tracker.update(fields, received_at=received_at)
        if self.on_update:
            self.on_update(aircraft, anomalies)

    def _handle_live_line(self, line):
        fields = parse_sbs_line(line)
        if fields is None:
            return
        # The message's own logged timestamp is close enough to wall-clock
        # arrival time on a live feed to use directly.
        received_at = fields.pop("logged_at", None)
        self._dispatch(fields, received_at)

    def run_live(self, host, port, stop_event=None):
        """Connect to a live SBS feed and process lines forever.

        Reconnects automatically on any socket error. Runs until
        `stop_event` is set (or forever, if none is given).
        """
        while stop_event is None or not stop_event.is_set():
            try:
                with socket.create_connection((host, port), timeout=10) as sock:
                    logger.info("Connected to SBS feed at %s:%s", host, port)
                    sock.settimeout(30)
                    buffer = ""
                    while stop_event is None or not stop_event.is_set():
                        chunk = sock.recv(4096)
                        if not chunk:
                            raise ConnectionError("SBS feed closed the connection")
                        buffer += chunk.decode("ascii", errors="replace")
                        while "\n" in buffer:
                            line, buffer = buffer.split("\n", 1)
                            self._handle_live_line(line)
            except OSError as exc:
                logger.warning("SBS connection error: %s — retrying in %ss", exc, RECONNECT_DELAY_S)
                if stop_event is not None and stop_event.wait(RECONNECT_DELAY_S):
                    return
                elif stop_event is None:
                    time.sleep(RECONNECT_DELAY_S)

    def replay_file(self, path, delay_s=0.3, repeat=True, stop_event=None):
        """Replay a saved SBS log file, for demos/tests.

        `delay_s` only paces *how fast* lines are read — it has no bearing
        on the timestamps used for rate-of-change checks. Those are instead
        derived from the log's own recorded times, shifted by a constant
        offset so the first message lands at "now": this keeps an
        aircraft's plausibility math anchored to its *relative* timing in
        the log (so anomalies planted in a sample file are still detected
        however fast it's replayed) while keeping "last seen" anchored to
        real time (so aircraft don't get instantly pruned as stale).
        """
        while stop_event is None or not stop_event.is_set():
            offset = None
            with open(path, "r", encoding="ascii", errors="replace") as f:
                for line in f:
                    if stop_event is not None and stop_event.is_set():
                        return
                    fields = parse_sbs_line(line)
                    if fields is not None:
                        logged_at = fields.pop("logged_at", None)
                        if logged_at is None:
                            received_at = time.time()
                        else:
                            if offset is None:
                                offset = time.time() - logged_at
                            received_at = logged_at + offset
                        self._dispatch(fields, received_at)
                    if delay_s:
                        if stop_event is not None:
                            if stop_event.wait(delay_s):
                                return
                        else:
                            time.sleep(delay_s)
            if not repeat:
                return
