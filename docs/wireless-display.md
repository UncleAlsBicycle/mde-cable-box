# Set up the wireless display version

For TVs that can act as a wireless screen for your PC. TV makers call this Miracast, Smart View, Screen Mirroring or
Screen Share.

![The PC connects to the TV over a direct Wi-Fi link, and the phone is the remote over the home network](images/how-wireless.png)

> [!IMPORTANT]
> This version hasn't been confirmed on a real TV yet. If your TV has a web browser, the
> [TV browser version](tv-browser.md) is the safer choice.

**Before you start:**

- Your PC needs working Wi-Fi, even if it uses a network cable for the internet.
- To check that your PC supports wireless display, run this in PowerShell and look for **Wireless Display Supported: Yes**:

  ```powershell
  netsh wlan show drivers
  ```

- Your phone and PC need to be on the same home network.

## Part 1: Install it on your PC

1. Download `MDE-Cable-Box-Wireless-Display.zip` from the [latest release](../../../releases/latest).
2. Right-click the zip and choose **Extract All**.
3. Open the extracted folder and double-click **Install.bat**.

Windows may show **Windows protected your PC**, because this is a small fan project without a paid certificate. If you
trust where you downloaded it, click **More info**, then **Run anyway**.

You now have an **MDE Cable Box** shortcut on your desktop.

## Part 2: Sign in and connect your phone

You only do this once.

1. Open **MDE Cable Box**. If Windows Firewall asks about Python, click **Allow**. Your phone can't connect without it.
2. Click **Log in** and sign in to MDE.tv.
3. Scan the QR code with your phone's camera and tap the link. Your phone is now the remote.

![The first window, with the Log in link and the QR code marked](images/first-setup.png)

## Part 3: Send it to your TV

1. Turn on the TV. Some TVs need their **Screen Mirroring** or **Screen Share** screen open first.
2. On the PC, press **Windows + K** and pick your TV. If the TV asks, choose **Allow**.
3. Press **Windows + P** and choose **Extend**.

![Press Windows and K to pick the TV, then Windows and P to choose Extend](images/wireless-keys.png)

Cable Box should move to the TV and fill the screen within a few seconds. If the connection drops, reconnect with
**Windows + K** and it moves back.

If the sound stays on the PC, click the speaker icon in the taskbar and choose the TV.

## Every time after that

1. Open **MDE Cable Box** on the PC.
2. Press **Windows + K** and pick the TV.
3. Use the remote on your phone.

To stop, close the Cable Box window.

## Using an HDMI cable instead

Plug in the TV, press **Windows + P** and choose **Extend**. Then run this, changing `2` if the TV is a different screen
number:

```powershell
& "$env:USERPROFILE\MDE Cable Box\Start Cable Box.bat" --screen 2
```

## Good to know

To change your theme, press **F4** for the normal MDE.tv site and pick a theme from your username menu. Press **F4** again
to go back.

Next: [learn the remote](remote.md) or [fix a problem](troubleshooting.md).
