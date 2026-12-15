# Description

<p align="center">
<img src="docs/screenshots/home.png" width="32%" alt="Home tab">
<img src="docs/screenshots/adhan.png" width="32%" alt="Adhan calling overlay">
<img src="docs/screenshots/settings.png" width="32%" alt="Settings tab">
</p>

A desktop app for prayer calling, fully written in Python, featuring a modern interface and accurate prayer time measurments using IP geolocation and Prayer Times API.

If you love the project, any support from you will help to keep the project alive, you can support me on Paypal from here: https://paypal.me/AhmedAhmedEG?country.x=EG&locale.x=en_US

# Features
- Supports automatic detection for the correct prayer timings based on user location.
- Shows a live countdown to the next prayer, with passed prayers grayed out and the next one highlighted.
- Shows a circular overlay while adhan is calling, with the prayer name, the adhan caller and a stop button.
- Updates itself automatically from GitHub releases while keeping your settings.
- Has a tray icon to handle showing, hiding and closing of the app.
- Caches the day's prayer times locally to work offline.
- Has a collection of famous adhan callers pre-included.
- Can remind you a set number of minutes before adhan.
- Can be added to the startup with a single click.
- Supports adding extra adhan callers.
- Provides toast notifications.


# How To Add Adhan Sounds
Just place the .mp3 file of the adhan in the "Resources/Adhan Callers" folder.

# How To Build From Code
1- Install [uv](https://docs.astral.sh/uv/), it handles the Python version and all the dependencies from "pyproject.toml" and "uv.lock".

2- Open the cmd and set the project's folder as your current working directory, then run Build.bat and it will handle the building and the size optimizing processes automatically, the output app folder and its zip file will be in the "build" folder.

> **_NOTE:_** The "Build.bat" file runs "Builder.py" through uv, "Builder.py" uses cx_Freeze package to build the application, it also exceludes unused base python libraries, and it also includes custom code that removes unused parts of pyside6 library that takes alot of extra space.

> **_NOTE:_** The auto updater downloads the first .zip file attached to the latest GitHub release, so each release should include the zip file made by the build.
