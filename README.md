# MDE.tv Cable Box for your TV

Watch the MDE.tv [Cable Box](https://www.mde.tv/cable-box) on your TV like a real cable box: just the guide and the
channels, with your phone as the remote.

![The Cable Box guide on a TV, next to the phone remote](docs/images/hero.png)

> [!NOTE]
> This is an unofficial fan project.. It is not made or endorsed by MDE.tv. You need your own paid MDE.tv plan for this to work,
> and it only shows what your account can already watch.

## Pick your version

| | TV browser version | Wireless display version |
|---|---|---|
| **Choose it if** | Your TV has its own web browser | Your TV can be a wireless screen for your PC |
| **How it connects** | Over your home network | Directly from your PC's Wi-Fi to the TV |
| **PC needs Wi-Fi** | Wifi/Ethernet | Yes |
| **On your PC** | A small status window | Cable Box moves to the TV as a second screen |
| **Download** | [`MDE-Cable-Box-TV-Browser.zip`](../../releases/latest) | [`MDE-Cable-Box-Wireless-Display.zip`](../../releases/latest) |
| **Setup guide** | [TV browser setup](docs/tv-browser.md) | [Wireless display setup](docs/wireless-display.md) |

Not sure? Try the TV browser version first.

## What you need

- A PC with Windows 10 or 11 (64-bit)
- A paid MDE.tv plan.
- A phone on the same home network as the PC to act as remote.
- A TV that has screen mirroring and/or a full functioning browser.
## Guides

1. Set up your TV: [TV browser](docs/tv-browser.md) or [wireless display](docs/wireless-display.md)
2. [Get the remote on your phone, and what each button does](docs/remote.md)
3. [Fix a problem](docs/troubleshooting.md)

## Privacy and safety

- You sign in on MDE.tv's own page, inside a separate Microsoft Edge profile on your PC. This app never asks for your
  password, and nothing is sent to the makers of this project.
- The remote and TV page use plain HTTP which is fine on a local network.

## Build it yourself

You need 64-bit Python 3.14 on Windows. There are no other packages to install.

```powershell
py build.py
```

This makes both zips in `dist`. To run straight from the source instead:

```powershell
py src\cablebox.py --hidden
```

| Option | What it does |
|---|---|
| `--hidden` | No window on the PC, for the TV's browser |
| `--windowed` | A normal window that never moves to a TV |
| `--screen 2` | Use screen number 2, such as a TV on an HDMI cable |

The bundled copy of Python comes with its own license, in `runtime\LICENSE.txt` inside each zip.
