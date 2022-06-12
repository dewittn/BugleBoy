#!/bin/bash
# A Bash script to autostart BugleBoy on a raspberry pi
# Instructions about how run this script at startup can be found here: https://www.wikihow.com/Execute-a-Script-at-Startup-on-the-Raspberry-Pi

# Change this to match the path of the BugleBoy folder on your computer.
PATH="/home/pi/Desktop/BugleBoy/"

cd $PATH
#/bin/sleep 10
/usr/bin/git pull
/usr/bin/python3 $PATH/BugleBoy.py full 2022.json