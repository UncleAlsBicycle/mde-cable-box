# Set up the TV browser version

For TVs that have their own web browser. Your PC runs Cable Box, and the TV opens it like a web page.

![The PC sends the picture over the home network to the TV's browser, and the phone is the remote](images/how-tv-browser.png)

**Before you start:** connect the PC, phone and TV to the same home network. Don't use a guest network.

## Part 1: Install it on your PC

1. Download `MDE-Cable-Box-TV-Browser.zip` from the [latest release](../../../releases/latest).
2. Right-click the zip and choose **Extract All**.
3. Open the extracted folder and double-click **Install.bat**.

Windows may show **Windows protected your PC**, because this is a small fan project without a paid certificate. If you
trust where you downloaded it, click **More info**, then **Run anyway**.

You now have two shortcuts on your desktop:

| Shortcut | Use it to |
|---|---|
| **MDE Cable Box (sign in and theme)** | Sign in, or change your MDE.tv theme |
| **MDE Cable Box (TV browser)** | Watch on your TV |

Only one can run at a time.

## Part 2: Sign in and connect your phone

You only do this once.

1. Open **MDE Cable Box (sign in and theme)**. If Windows Firewall asks about Python, click **Allow**. Your phone and TV
   can't connect without it.
2. Click **Log in** and sign in to MDE.tv.
3. Scan the QR code with your phone's camera and tap the link. Your phone is now the remote.
4. Close the Cable Box window.

![The first window, with the Log in link and the QR code marked](images/first-setup.png)

## Part 3: Open it on your TV

**1. Start it on the PC.** Open **MDE Cable Box (TV browser)**. A status window shows the address for your TV. Keep it
open while you watch. You can also scan its QR code if your phone isn't connected yet.

![The status window, showing a QR code and the address for the TV](images/status-window.png)

**2. Open the address on your TV.** Go to your TV's web browser (on a Samsung it's the **Internet** app) and type the
address from **your** status window, including `http://`. Then press **OK** on the TV remote.

The address in this picture is an example. Yours will be different.

![A TV browser with an address typed in, showing Press OK to start](images/tv-1-open.png)

**3. Allow the TV.** The first time, your TV shows a number. If your phone shows the same number, tap **Allow**.

![The TV shows 4827 and the phone asks whether to allow TV 4827](images/tv-2-allow.png)

**4. Watch.** The guide fills the screen, and you can put the TV remote down.

![The guide on the TV with the phone remote beside it](images/tv-3-watch.png)

Bookmark the page in the TV's browser so you don't have to type the address again.

> [!TIP]
> Your PC's address can change over time, which breaks the bookmark and the phone icon. To stop that, reserve the
> address for your PC in your router's settings, usually under **DHCP** or **Address reservation**.

## Every time after that

1. Open **MDE Cable Box (TV browser)** on the PC.
2. Open the bookmark on the TV and press **OK**.
3. Use the remote on your phone.

To stop, close the status window on the PC.

## Good to know

- The channel starts when the TV connects and stops about a minute after it leaves.
- If your TV can't keep up, Cable Box lowers the picture quality by itself and remembers the setting.
- To change your theme, close the TV version, open **MDE Cable Box (sign in and theme)**, press **F4** for the normal
  MDE.tv site, and pick a theme from your username menu. Press **F4** again to go back.

Next: [learn the remote](remote.md) or [fix a problem](troubleshooting.md).
