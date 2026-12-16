# Razer BlackShark V2 Pro 2023 volume wheel fix for Linux

Use this when the headset wheel changes the headset's internal volume but
leaves the Linux system volume unchanged. The helper sends a single **PC mode**
message to the 2.4 GHz USB receiver. Leave the dongle plugged in and the wheel
alone while it runs. Playback and microphone capture can stay active.

Tested on **Bazzite KDE** with the **Razer BlackShark V2 Pro 2023** receiver
(`1532:0555`). The receiver acknowledged the message and the wheel controlled
KDE volume again. Other models and HID layouts are unsupported.

## Quick start

Connect the receiver, turn on the headset in 2.4 GHz mode and run these
commands from the repository directory. The first command only checks the
USB profile. The second applies the fix once.

```bash
./razer-blackshark-fix --check
sudo ./razer-blackshark-fix
```

On a graphical desktop with a polkit agent, you can run
`./razer-blackshark-fix` as your regular user and approve the password prompt.
Desktop notifications are optional. The terminal prints the result either way.

When the receiver replies, the helper prints
`BlackShark receiver acknowledged the PC mode request.` This confirms receipt.
During normal use, the wheel should now move the system volume slider.
Run the helper again if the symptom returns after reconnecting or waking up.

## Install or upgrade

The helper uses Python 3 at `/usr/bin/python3` and the standard library.
The graphical path uses `pkexec` and optionally `notify-send`. The installer
and uninstaller use Bash.

```bash
sudo ./install.sh
sudo /usr/local/sbin/razer-blackshark-fix
```

To upgrade an existing installation, update your checkout and rerun
`sudo ./install.sh`. This replaces the earlier interactive helper at the
same path. Existing shortcuts that point to that path will use the new fix.
For a KDE shortcut with graphical authorization, use
`/usr/local/sbin/razer-blackshark-fix` as the command.

Installation adds no autostart entry, background service or udev rule.
To remove the installed executable, run `sudo ./uninstall.sh`.

## What changed

The earlier workaround paused the audio services, unloaded the USB audio
driver and required unplugging the receiver and turning the wheel. The new
helper leaves PipeWire, WirePlumber, drivers and mixer levels alone. It does
not reset USB, inject key events, flash firmware or issue pairing commands.

Analysis of the 2.4.1 firmware images identified a PC/non-PC platform
message. The helper checks the USB product, HID interface and report descriptor
before sending the PC variant through `hidraw` (report 2, group `0x11`,
function `0x19`, value `0`). It waits up to two seconds for the matching
reply and never retries automatically. This is an unofficial workaround.
For background and reports, see
[Bazzite issue #5297](https://github.com/ublue-os/bazzite/issues/5297).

## Troubleshooting

- **No matching receiver or multiple receivers** — Check `lsusb -d 1532:0555`
  and make sure exactly one supported receiver is present. The helper
  discovers the device path each time.
- **Unsupported USB product or HID descriptor** — The connected interface
  differs from the tested profile. The helper stops before sending anything.
- **Authorization failed** — Use the terminal command with `sudo` if
  `pkexec` or a graphical authentication agent is unavailable.
- **No matching acknowledgement** — Check the connection and run
  `./razer-blackshark-fix --check`. The report may already have reached the
  receiver. Check the system volume before trying again.
- **Acknowledged but the wheel still only changes internal volume** — Check
  the receiver's Consumer Control input with `sudo evtest` if available.
  A working wheel produces `KEY_VOLUMEUP` and `KEY_VOLUMEDOWN`. If these
  arrive, check the desktop's media-key bindings. Missing audio devices
  or a disconnected headset require separate troubleshooting.

## Offline tests

Run `python3 -B -m unittest discover -s tests` from the repository directory.
The tests use simulated devices and require neither root nor a headset.
