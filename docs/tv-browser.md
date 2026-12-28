# TV browser setup

This is the one to use if your TV has a web browser. Your PC does all the work and the TV just opens it like a website.

![The PC sends the picture over the home network to the TV's browser, and the phone is the remote](images/how-tv-browser.png)

Your PC, phone and TV all need to be on the same network. Guest wifi probably won't work.

## Install it

1. Grab `MDE-Cable-Box-TV-Browser.zip` from the [releases page](../../../releases/latest).
2. Right click it and hit **Extract All**. Don't run it from inside the zip.
3. Open the folder and double click **Install.bat**.

Windows might throw up a "Windows protected your PC" thing because I didn't pay for a certificate. If you're cool with that, hit **More info** then **Run anyway**.

You'll get two shortcuts on your desktop:

- **MDE Cable Box (sign in and theme)** is for logging in and changing your theme
- **MDE Cable Box (TV browser)** is the one you use to watch

You can only have one open at a time.

## Log in and hook up your phone

You only have to do this part once.

1. Open **MDE Cable Box (sign in and theme)**. If the firewall asks about Python, hit **Allow** or your phone and TV won't be able to connect.
2. Click **Log in** and sign in to MDE.tv like normal.
3. Scan the QR code with your phone and tap the link. That's your remote now.
4. Close the window.

![The first window, with the Log in link and the QR code marked](images/first-setup.png)

## Put it on the TV

**1.** Open **MDE Cable Box (TV browser)** on your PC. A little window pops up with the address for your TV. Leave it open while you're watching.

![The status window, showing a QR code and the address for the TV](images/status-window.png)

**2.** Open the web browser on your TV (on Samsung it's called **Internet**) and type in the address from your window, with the `http://` part. Yours won't be the same as the one in the picture. Then hit **OK** on the TV remote.

![A TV browser with an address typed in, showing Press OK to start](images/tv-1-open.png)

**3.** The first time, a number shows up on the TV. If your phone shows the same number, tap **Allow**.

![The TV shows 4827 and the phone asks whether to allow TV 4827](images/tv-2-allow.png)

**4.** That's it, you've got a cable box. Use your phone for everything from here.

![The guide on the TV with the phone remote beside it](images/tv-3-watch.png)

Bookmark the page on your TV so you never have to type that address again.

## Next time

Open **MDE Cable Box (TV browser)** on the PC, open the bookmark on the TV, hit **OK**. Close the window on the PC when you're done.

## Other stuff

- If the bookmark stops working, your PC's address probably changed. Check the window for the new one. You can stop that from happening by reserving your PC's address in your router settings.
- If your TV can't keep up, the picture quality drops by itself.
- To change your theme, close the TV version and open **MDE Cable Box (sign in and theme)**. Press **F4** to get the normal site, pick a theme from your username menu, then press **F4** again to go back.

[How the remote works](remote.md) | [Something's broken](troubleshooting.md)
