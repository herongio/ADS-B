import argparse
import logging
import os
import threading

from flask import Flask, jsonify, send_from_directory

from .sbs_client import SBSClient
from .validator import AircraftTracker

logger = logging.getLogger(__name__)

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
DEFAULT_SAMPLE_LOG = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "sample_data", "sample_sbs.log"
)
PRUNE_AFTER_S = 300


def create_app(tracker):
    app = Flask(__name__, static_folder=None)

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/aircraft")
    def api_aircraft():
        tracker.prune(max_age_s=PRUNE_AFTER_S)
        aircraft = sorted(tracker.snapshot(), key=lambda a: a["icao"])
        return jsonify({"aircraft": aircraft, "count": len(aircraft)})

    return app


def start_background_source(tracker, args):
    client = SBSClient(tracker)
    stop_event = threading.Event()

    if args.source == "live":
        target = lambda: client.run_live(args.host, args.port, stop_event=stop_event)
        logger.info("Streaming live SBS feed from %s:%s", args.host, args.port)
    else:
        replay_path = args.replay_file or DEFAULT_SAMPLE_LOG
        target = lambda: client.replay_file(
            replay_path, delay_s=args.replay_delay, repeat=True, stop_event=stop_event
        )
        logger.info("Replaying sample SBS data from %s", replay_path)

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    return stop_event


def parse_args():
    parser = argparse.ArgumentParser(description="ADS-B decoded-value plausibility dashboard")
    parser.add_argument(
        "--source",
        choices=["live", "demo"],
        default="demo",
        help="'live' connects to a real dump1090 SBS feed; 'demo' replays sample_data/sample_sbs.log",
    )
    parser.add_argument("--host", default="127.0.0.1", help="dump1090 host (--source live)")
    parser.add_argument("--port", type=int, default=30003, help="dump1090 SBS port (--source live)")
    parser.add_argument("--replay-file", help="override the log file replayed in --source demo")
    parser.add_argument(
        "--replay-delay", type=float, default=0.3, help="seconds between replayed messages"
    )
    parser.add_argument("--web-host", default="127.0.0.1")
    parser.add_argument("--web-port", type=int, default=8000)
    return parser.parse_args()


def main():
    logging.basicConfig(level=logging.INFO)
    args = parse_args()
    tracker = AircraftTracker()
    start_background_source(tracker, args)
    app = create_app(tracker)
    app.run(host=args.web_host, port=args.web_port)


if __name__ == "__main__":
    main()
