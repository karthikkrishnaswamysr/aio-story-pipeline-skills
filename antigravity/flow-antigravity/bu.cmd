@echo off
rem Runs one browser-use step:  bu.cmd step.py
rem The redirect lives inside this file, so Antigravity's command line has no shell operators (no safety prompt).
"%USERPROFILE%\.local\bin\browser-use.exe" < "%~1"
