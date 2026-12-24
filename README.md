# protect-lcd-image

A small command-line tool that sets the LCD screen of a UniFi Protect doorbell to one
of your uploaded images, or lists the images available on your console.

It uses Ubiquiti's official
[UniFi Protect Integration API](https://developer.ui.com/) with an API key, and
needs nothing beyond Python's standard library.

## Requirements

- Python 3.10 or newer
- A UniFi console running UniFi Protect, reachable from the machine running the tool
- A UniFi Protect API key
- A doorbell with an LCD screen that supports custom images, for example the
  G4 Doorbell Pro

## Installation

Download the script and make it executable:

```sh
curl -O https://raw.githubusercontent.com/csilv/protect-lcd-image/main/protect_lcd_image.py
chmod +x protect_lcd_image.py
```

Or clone the repository:

```sh
git clone https://github.com/csilv/protect-lcd-image.git
cd protect-lcd-image
```

## Configuration

The tool needs three settings. Each one can come from a command-line option or from an
environment variable with the same name. If both are given, the option wins.

| Setting | Option | Environment variable | Default |
|---|---|---|---|
| Console host or IP | `--host` | `UNIFI_HOST` | `192.168.1.1` |
| API key | `--api-key` | `UNIFI_API_KEY` | none, required |
| Camera ID | `--camera` | `UNIFI_CAMERA` | none, required to set an image |

Use the environment variable for the API key if you can. A key typed on the
command line stays in your shell history, and other users on the machine can see
it in the process list.

[`.env.example`](.env.example) shows the variables. Copy it to `.env`, fill it in,
and load it into your shell before running the tool:

```sh
cp .env.example .env
# edit .env, then:
set -a; . ./.env; set +a
```

`.env` is listed in `.gitignore`, so it won't be committed by accident.

### Creating an API key

In UniFi Protect, open **Settings → Control Plane → Integrations** and create an
API key. The exact menu names can vary between Protect versions.

### Finding your camera ID

List your cameras with the API. The `id` field is the value for
`UNIFI_CAMERA`:

```sh
curl -sk -H "X-API-KEY: $UNIFI_API_KEY" \
  "https://$UNIFI_HOST/proxy/protect/integration/v1/cameras"
```

## Usage

List the images uploaded to your console:

```sh
./protect_lcd_image.py --list
```

```
NAME                                  ORIGINAL NAME
7e68c6b0-680f-11b1-0cb9-8c3066f4849c  wreath.png
```

Show one of them on the doorbell. Pass the GUID without the `.png` extension,
because the tool adds it:

```sh
./protect_lcd_image.py 7e68c6b0-680f-11b1-0cb9-8c3066f4849c
```

Pass the settings as options instead of environment variables:

```sh
./protect_lcd_image.py --host 192.168.1.1 --camera 65a1b2c3d4e5f6 \
  7e68c6b0-680f-11b1-0cb9-8c3066f4849c
```

Other options:

```sh
./protect_lcd_image.py --help      # show all options
./protect_lcd_image.py --version   # show the version
```

The tool exits with status `0` on success, `1` if the console returns an error or
can't be reached, and `2` for incorrect usage.

## Security note

UniFi consoles usually serve HTTPS with a self-signed certificate, so the tool
does not verify the console's certificate. This matches `curl -k`. Use it only on
a network you trust.

## License

[MIT](LICENSE)

This project is not affiliated with or endorsed by Ubiquiti Inc. UniFi and UniFi
Protect are trademarks of Ubiquiti Inc.
