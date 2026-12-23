#!/usr/bin/env python3
"""Set a UniFi Protect camera's LCD message to an image, or list available images.

Usage:
  protect_lcd_image.py [--host HOST] [--api-key KEY] [--camera CAMERA] GUID
  protect_lcd_image.py [--host HOST] [--api-key KEY] --list

UNIFI_HOST, UNIFI_API_KEY and UNIFI_CAMERA can be set with the matching
command-line options or environment variables. Options take precedence.
UNIFI_CAMERA is not needed for --list.
"""

import argparse
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

__version__ = "1.0.0"

DEFAULT_UNIFI_HOST = "192.168.1.1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Set a UniFi Protect camera's LCD message to an image, "
        "or list the available doorbell images."
    )
    parser.add_argument(
        "--host",
        dest="unifi_host",
        default=os.environ.get("UNIFI_HOST", DEFAULT_UNIFI_HOST),
        help=f"UniFi console host (env: UNIFI_HOST, default: {DEFAULT_UNIFI_HOST})",
    )
    parser.add_argument(
        "--api-key",
        dest="unifi_api_key",
        default=os.environ.get("UNIFI_API_KEY"),
        help="UniFi Protect API key (env: UNIFI_API_KEY)",
    )
    parser.add_argument(
        "--camera",
        dest="unifi_camera",
        default=os.environ.get("UNIFI_CAMERA"),
        help="Camera ID (env: UNIFI_CAMERA); not needed for --list",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the available doorbell images instead of setting one",
    )
    parser.add_argument(
        "guid",
        metavar="GUID",
        nargs="?",
        help="GUID of the image to display (without the .png extension)",
    )
    args = parser.parse_args()

    if args.list and args.guid is not None:
        parser.error("give either --list or a GUID, not both")
    if not args.list:
        if args.guid is None:
            parser.error("a GUID is required unless --list is given")
        args.guid = args.guid.strip()
        if not args.guid:
            parser.error("GUID must not be empty")

    required = [
        ("--host", "UNIFI_HOST", args.unifi_host),
        ("--api-key", "UNIFI_API_KEY", args.unifi_api_key),
    ]
    if not args.list:
        required.append(("--camera", "UNIFI_CAMERA", args.unifi_camera))
    missing = [f"{opt} / {env}" for opt, env, value in required if not value]
    if missing:
        parser.error("missing required setting(s): " + ", ".join(missing))
    return args


def api_request(url: str, api_key: str, method: str = "GET", payload=None) -> str:
    """Send a request to the Protect API and return the response body.

    Raises urllib.error.HTTPError / URLError on failure.
    """
    headers = {"X-API-KEY": api_key, "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, method=method, headers=headers)

    # Equivalent of curl -k: skip TLS certificate verification (self-signed console cert)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    with urllib.request.urlopen(req, context=ctx) as resp:
        return resp.read().decode("utf-8", errors="replace")


def list_images(unifi_url: str, api_key: str) -> None:
    """Print the doorbell images uploaded to the console (GET /v1/files/animations)."""
    body = api_request(f"{unifi_url}/files/animations", api_key)
    files = json.loads(body)
    if not files:
        print("No doorbell images found.")
        return

    width = max([len("NAME")] + [len(f.get("name", "")) for f in files])
    print(f"{'NAME':<{width}}  ORIGINAL NAME")
    for f in files:
        print(f"{f.get('name', ''):<{width}}  {f.get('originalName', '')}")


def set_image(unifi_url: str, api_key: str, camera: str, guid: str) -> None:
    payload = {
        "lcdMessage": {
            "type": "IMAGE",
            "resetAt": None,
            "text": f"{guid}.png",
        }
    }
    print(api_request(f"{unifi_url}/cameras/{camera}", api_key, "PATCH", payload))


def main() -> int:
    args = parse_args()

    UNIFI_HOST = args.unifi_host
    UNIFI_API_KEY = args.unifi_api_key
    UNIFI_CAMERA = args.unifi_camera
    UNIFI_URL = f"https://{UNIFI_HOST}/proxy/protect/integration/v1"

    try:
        if args.list:
            list_images(UNIFI_URL, UNIFI_API_KEY)
        else:
            set_image(UNIFI_URL, UNIFI_API_KEY, UNIFI_CAMERA, args.guid)
    except urllib.error.HTTPError as e:
        print(
            f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')}",
            file=sys.stderr,
        )
        return 1
    except urllib.error.URLError as e:
        print(f"Request failed: {e.reason}", file=sys.stderr)
        return 1
    except json.JSONDecodeError:
        print("Unexpected (non-JSON) response from the console", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
