# Wireless display setup

This one uses your TV as a wireless second screen for your PC. Depending on the TV it's called Miracast, Smart View, Screen Mirroring or Screen Share.

![The PC connects to the TV over a direct Wi-Fi link, and the phone is the remote over the home network](images/how-wireless.png)

Heads up, I haven't gotten this one working on a real TV yet. If your TV has a web browser, use the [TV browser version](tv-browser.md) instead.

Your PC needs working wifi for this, even if it's plugged in with ethernet. Your phone has to be on the same network as the PC.

Not sure if your PC can do it? Paste this into PowerShell and look for **Wireless Display Supported: Yes**

```powershell
netsh wlan show drivers
```

## Install it

1. Grab `MDE-Cable-Box-Wireless-Display.zip` from the [releases page](../../../releases/latest).
2. Right click it and hit **Extract All**. Don't run it from inside the zip.
3. Open the folder and double click **Install.bat**.

Windows might throw up a "Windows protected your PC" thing because I didn't pay for a certificate. If you're cool with that, hit **More info** then **Run anyway**.

You'll get an **MDE Cable Box** shortcut on your desktop.

## Log in and hook up your phone

You only have to do this part once.

1. Open **MDE Cable Box**. If the firewall asks about Python, hit **Allow** or your phone won't be able to connect.
2. Click **Log in** and sign in to MDE.tv like normal.
3. Scan the QR code with your phone and tap the link. That's your remote now.

![The first window, with the Log in link and the QR code marked](images/first-setup.png)

## Put it on the TV

1. Turn on the TV. Some TVs need you to open their screen mirroring app first.
2. On your PC press **Windows + K** and pick your TV. Hit **Allow** on the TV if it asks.
3. Press **Windows + P** and pick **Extend**.

![Press Windows and K to pick the TV, then Windows and P to choose Extend](images/wireless-keys.png)

Cable Box should jump over to the TV by itself after a few seconds. If it drops, just reconnect with **Windows + K** and it should go back.

If the sound is still coming out of your PC, click the speaker icon in the taskbar and pick the TV.

## Next time

Open **MDE Cable Box**, press **Windows + K**, pick the TV. Close the window when you're done.

## Got an HDMI cable?

You can use that instead. Plug it in, press **Windows + P**, pick **Extend**, then run this. If it shows up on the wrong screen, try a different number.

```powershell
& "$env:USERPROFILE\MDE Cable Box\Start Cable Box.bat" --screen 2
```

## Changing your theme

Press **F4** to get the normal site, pick a theme from your username menu, then press **F4** again to go back.

[How the remote works](remote.md) | [Something's broken](troubleshooting.md)
