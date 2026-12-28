# Something's broken

## On the PC

**It says it's already running**

It probably is. Look for the **MDE.tv Cable Box** window in your taskbar and close it, then try again.

**Install.bat can't copy the files**

Close Cable Box and run it again.

**Install.bat says there's no runtime folder**

You're probably running it from inside the zip. Right click the zip, hit **Extract All**, and run it from there.

**It says "Comes with every plan" where the channel should be**

You're not logged in, or your account doesn't have a plan. On the TV browser version, log in with the **MDE Cable Box (sign in and theme)** shortcut.

## On your phone

**The remote won't load**

- Make sure Cable Box is actually running on your PC.
- Make sure your phone is on your wifi and not on data or guest wifi.
- Could be the firewall. Search **Allow an app through Windows Firewall** on your PC, find **python.exe** and check the box for your network.

**The icon on my home screen stopped working**

Your PC's address probably changed. Scan the QR code again and re-add the icon. If it keeps happening, reserve your PC's address in your router settings.

**It says the code is out of date**

Scan it again. If you don't see a QR code in the Cable Box window, press **F2** on your PC.

## On the TV (browser version)

**Server not found, or the page won't load**

- Use the address with the numbers, like `http://192.168.1.50`. The `cablebox.local` one won't work on some TVs.
- Make sure it's `http://` and not `https://`.
- Make sure the TV is on the same network as your PC.
- Check the firewall thing from the phone section.

**It says to tap Allow but there's nothing on my phone**

Open the remote on your phone first. If you haven't set it up yet, scan the QR code in the window on your PC.

**It says my TV's browser can't show live video**

Your TV's browser is too old, sorry. Try the [wireless display version](wireless-display.md).

**It's laggy or choppy**

Give it 30 seconds, it lowers the quality by itself if your TV can't keep up. If it's still bad, try plugging the PC or the TV in with ethernet.

**It looks blurry**

It probably lowered the quality and remembered it. Clear the browsing data on your TV's browser to start fresh. You'll have to allow the TV again after.

**I want to see the nerd stats**

Open `tv-log.txt` in the `.mde-cablebox` folder, inside your user folder on your PC.

## On the TV (wireless version)

**My TV isn't in the Windows + K list**

- Turn on wifi on your PC.
- Open screen mirroring on the TV.
- Move the PC closer.

**It finds the TV but won't connect**

I ran into this one with my own TV. Stuff to try:

1. Unplug the TV for 30 seconds.
2. On your PC go to **Settings > Bluetooth & devices > Devices** and remove the TV if it's there.
3. If your PC is on ethernet, disconnect from your wifi network but leave wifi turned on.
4. Try again. If it still won't go and your TV has a browser, use the [TV browser version](tv-browser.md).

**The edges are cut off**

Change your TV's picture size to **Fit to screen** or **Just scan**.

## Getting rid of it

Close Cable Box, then delete the **MDE Cable Box** folder in your user folder and the desktop shortcuts. Delete the `.mde-cablebox` folder too if you want your login and phones gone.

If you just want to kick every phone and TV off but stay logged in, close Cable Box and delete `remote-key.txt` from the `.mde-cablebox` folder.
