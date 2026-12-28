# Fix a problem

## On the PC

**It says Cable Box is already running.**
Look for the **MDE.tv Cable Box** window in your taskbar and close it, then try again. Only one shortcut can run at a time.

**Install.bat says it can't copy the files.**
Close Cable Box and run it again.

**Install.bat says there's no runtime folder.**
It was probably run from inside the zip. Right-click the zip, choose **Extract All**, and run it from the extracted folder.

**The channel area says "Comes with every plan".**
You aren't signed in, or your account has no plan. In the TV browser version, sign in with the
**MDE Cable Box (sign in and theme)** shortcut.

## On your phone

**The remote won't open.**
1. Check that Cable Box is running on the PC.
2. Check that your phone is on the same home network, not mobile data or a guest network.
3. Check the firewall: open **Allow an app through Windows Firewall** in Windows, find **python.exe**, and tick the box for
   your network type.

**The home screen icon stopped working.**
Your PC's address has probably changed. Scan the QR code again and add the icon again. To stop it happening, reserve the
address for your PC in your router's settings.

**It says the code is out of date, or asks you to scan.**
Scan the QR code again. If you don't see one in the Cable Box window, press **F2** on the PC.

## On your TV: browser version

**Server not found, or the page won't load.**
- Use the number address, such as `http://192.168.1.50`, not `cablebox.local`. Many TVs can't look up `.local` names.
- Type `http://`, not `https://`.
- Check that the TV is on the same home network as the PC.
- Check the firewall, as described under **On your phone**.

**It keeps saying to tap Allow, but nothing shows on my phone.**
Open the remote on your phone first. If it isn't connected yet, scan the QR code in the status window on the PC.

**It says this TV's browser cannot show live video.**
The TV's browser is too old for this version. Try the [wireless display version](wireless-display.md).

**The picture is behind, or stutters.**
Give it about 30 seconds. Cable Box lowers the quality by itself if the TV can't keep up. If it still stutters, connect the
PC or the TV with a network cable.

**The picture looks soft.**
Cable Box may have lowered the quality to keep up, and it remembers that. To start again at full quality, clear the
browsing data in your TV's browser. You'll need to allow the TV again.

**I want to see how well my TV is keeping up.**
On the PC, open `tv-log.txt` in the `.mde-cablebox` folder inside your user folder.

## On your TV: wireless display version

**My TV isn't in the Windows + K list.**
- Turn on Wi-Fi on the PC.
- Open **Screen Mirroring** or **Screen Share** on the TV.
- Move the PC closer to the TV.

**It finds the TV but won't connect.**
1. Unplug the TV for 30 seconds.
2. On the PC, open **Settings > Bluetooth & devices > Devices** and remove the TV if it's listed.
3. If the PC also uses a network cable, disconnect it from your Wi-Fi network but leave Wi-Fi turned on.
4. Try again. If it keeps failing, use the [TV browser version](tv-browser.md) if your TV has a browser.

**The edges are cut off.**
Set the TV's picture size to **Fit to screen** or **Just scan**.

## Remove it

1. Close Cable Box.
2. Delete the **MDE Cable Box** folder in your user folder, and its desktop shortcuts.
3. To also remove your sign-in and connected phones, delete the `.mde-cablebox` folder in your user folder.

To disconnect every phone and TV but stay signed in, delete only `remote-key.txt` from the `.mde-cablebox` folder while
Cable Box is closed.
