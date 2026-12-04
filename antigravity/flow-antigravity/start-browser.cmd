@echo off
rem Double-click this ONCE (from File Explorer, not from Antigravity) before an Antigravity + Flow session.
rem It starts browser-use's background connector outside Antigravity, so Antigravity's commands reuse it
rem instead of opening a new Chrome connection (and a new "Allow remote debugging?" popup) every step.
echo Connecting browser-use to your Chrome...
echo When Chrome shows "Allow remote debugging?", click Allow once.
echo.
"%USERPROFILE%\.local\bin\browser-use.exe" < "%~dp0attach.py"
echo.
echo If it says Connected above, you are done. Minimise this window and keep it open while Antigravity works.
pause
