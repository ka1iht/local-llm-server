#!/usr/bin/env python
"""Expose a local llama.cpp server via ngrok."""

import argparse
import logging
import signal
import sys

import ngrok

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Tunnel llama.cpp server via ngrok")
    parser.add_argument(
        "--port", type=int, default=8080, help="Local llama.cpp server port (default: 8080)"
    )
    parser.add_argument(
        "--domain", type=str, default=None, help="Reserved ngrok domain (optional)"
    )
    parser.add_argument(
        "--region", type=str, default="us", help="ngrok region (us, eu, ap, au, sa, jp, au)"
    )
    args = parser.parse_args()

    try:
        tunnel = ngrok.connect(
            args.port,
            proto="http",
            domain=args.domain,
            region=args.region,
        )
    except Exception as e:
        logger.error(f"Failed to start ngrok tunnel: {e}")
        logger.error("Make sure you've run: ngrok config add-authtoken <YOUR_TOKEN>")
        sys.exit(1)

    public_url = tunnel.public_url
    logger.info("========================================")
    logger.info("  llama.cpp server exposed via ngrok")
    logger.info("========================================")
    logger.info(f"  Local:    http://localhost:{args.port}")
    logger.info(f"  Public:   {public_url}")
    logger.info(f"  API docs: {public_url}/docs")
    logger.info("========================================")
    logger.info("  Press Ctrl+C to stop.")
    logger.info("========================================")

    try:
        # Block until Ctrl+C — ngrok tunnel stays alive while this process runs
        signal.pause()
    except KeyboardInterrupt:
        logger.info("\nShutting down ngrok tunnel...")
        ngrok.kill()
        logger.info("Done.")


if __name__ == "__main__":
    main()
