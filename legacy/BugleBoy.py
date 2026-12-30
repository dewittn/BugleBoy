from guizero import App, Window, Text, Box, PushButton, TextBox, Combo
from time import localtime, strftime
from tendo import singleton
from sys import argv
from os import system
import logging
import json
import vlc

# Setup
## Make sure only one instance is running
me = singleton.SingleInstance()

## Create a logger
logger = logging.getLogger('bugleboy')
logger.setLevel(logging.INFO)
handler = logging.FileHandler('bugleboy.log')

### create a logging format
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# Functions
## Converts localtime() to a readable string based on which time format is selected
def current_time(type = "normal"):
	return strftime(time_formats.get(type), localtime())

## Updates the clock and runs a bugle check at the start of each minute
def check_time():
	clock.value = "Current Time: " + current_time("full")
	if (current_time("seconds") == "00"):
		if chcek_for_update:
			git_update()
		if (stop_button.enabled):
			bugle_check()

## Checks to see if the current time matches one of the times listed in bugle calls
def bugle_check():
	last_checked.value = "Last Checked: " + current_time()
	bugle_call = bugle_calls.get(current_time(),False)
	if bugle_call:
		play_sound(bugle_call)

## Play sounds using VLC player
def play_sound(name):
	logger.info('Playing sound: ' + name)
	sound = instance.media_new(sounds.get(name))
	player.set_media(sound)
	try:
		player.play()
	except:
		logger.error('Something went wrong playing sound: ' + name)
	#app.info("Playing Sound","Playing Sound: " + name)

## Returns the Description and Time for the schedule
def label_text(obj):
	return  obj['time'] + " - " + obj['name'] + " (" + obj['file'] + ")"

## Returns just the bugle will be played
def get_time(obj):
	return obj['time']

## Disables the last_checked Textbox which turns off the bugle calls.
def stop():
  logger.info('Bugle calls have been set to: OFF')
  start_button.enable()
  stop_button.disable()
  last_checked.disable()

## Enables the last_checked Textbox which turns on the bugle calls.
def start():
  start_button.disable()
  stop_button.enable()
  last_checked.enable()
  logger.info('Bugle calls have been set to: ON')

def shutdown():
	if app.yesno("Shutdown?", "Do you want to power off Bugle Boy?"):
		system("/sbin/shutdown -h now")

def restart():
	if app.yesno("Restart?", "Do you want to restart Bugle Boy?"):
		system("/sbin/reboot")

# This does nothing
def do_nothing():
    return 0

## This checks for any command line arguments
## TO run the app in full screen pass "full" as an argument to the script
## Like this: python3 ./BugleBoy.py full
full_screen = argv[1] if len(argv) > 1 else ""
schedule_file = argv[2] if len(argv) > 2 else 'Default.json'

## Variables
version = "1.2"
chcek_for_update = False
path_prefix = "./"
script_path = "/home/pi/Desktop/BugleBoy/"
data_dir = "schedules/"

## Timer Settings
timer_seconds = 1
timer_interval = timer_seconds * 1000

## Bugle Settings
bugle_calls = { } # Leave this blank
instance = vlc.Instance()
player = instance.media_player_new()


# Load settings from data file
data_file = open(path_prefix + data_dir + schedule_file,'r')
bugle_data = json.load(data_file)

## Dictionary listing all available sounds
## Format is: { name : file_location }
sounds = {
	"Reveille" : path_prefix + "Reveille.mp3",
	"FirstCall": path_prefix + "FirstCall.mp3",
	"Assembly" : path_prefix + "Assembly.mp3",
	"Recall"   : path_prefix + "Recall.mp3",
	"MessCall" : path_prefix + "MessCall.mp3",
	"Quarters" : path_prefix + "CallToQuarters.mp3",
	"Taps"     : path_prefix + "Taps.mp3"
}

## Time formats to be used with strftime()
## More information about how this works at http://strftime.org
time_formats = {
	"normal"  : "%I:%M %p",
	"full"    : "%I:%M:%S %p",
	"seconds" : "%S"
}

## Intructions to be displayed at the bottom of the app
## Currently not in use
instructions = "These are the app instructions\n" \
			 + "that will be displayed at the\n bottom of the app,\n below the options buttons."

# App Layout
## Tittle and welcome boxes
app = App(title="BugleBoy " + version, width=800, height=480)
title_box = Box(app, width="fill", align="top", border=True)

## Time boxes
time_box = Box(app, width="fill",layout="grid", border=True)
message = Text(time_box, text="Welcome to BugleBoy " + version, width="30" ,grid=[1,0])
clock = Text(time_box, text="Current Time: " + current_time(), grid=[2,0], width="30", align="left")
last_checked = Text(time_box, text="Last Checked: ", grid=[3,0], width="20", align="right")

## Schedule Box on the left side of the app
schedule = Box(app, height="fill", width="fill", align="left", border=True, layout="grid")
Text(schedule, text="Current Schedule:", size=14, height=2, grid=[0,0,2,1], align="top")
col = 0
row = 1
## Loops through each Tuple in the bugle_data array 
## It creates a Dictionary of bugle times and sounds to play which is used by the bugle_check() function
## Also creates text boxes that display the Description and Time of each call on screen
for bugle in bugle_data:
	bugle_calls.update({bugle['time'] : bugle['file']})
	Text(schedule, text=label_text(bugle), grid=[col,row], color="red", size=12, align="top")
	row += 1
	if row >= 14:
		row = 1
		col += 1

## Options Box on right ride of the app
options_box = Box(app, height="fill" , border=True, align="right")
Text(options_box, text="Options", size=12,height=2,align="top")
buttons_box = Box(options_box, height="fill" , border=True, layout="grid")
start_button = PushButton(buttons_box, width=10, command=start, text="Bugles On", grid=[0,0], enabled=False)
stop_button = PushButton(buttons_box, width=10, command=stop, text="Bugles Off", grid=[1,0])
spacer_1 = PushButton(buttons_box, width=10, command=do_nothing, text="", grid=[0,1], enabled=False)
spacer_2 = PushButton(buttons_box, width=10, command=do_nothing, text="", grid=[1,1], enabled=False)

## Auto Generate Buttons to play individual sounds
row = 0
colum = 2
for name in sounds:
	PushButton(buttons_box, width=10, text="Play " + name, grid=[row,colum]).update_command(play_sound,[name])
	# player[name] = MediaPlayer(sounds.get(name))
	row += 1
	if row > 1:
		row = 0
		colum += 1

## Adds extra spacer button if there is an odd number of buttons in the grid
if row == 1:
	spacer_3 = PushButton(buttons_box, width=10, command=do_nothing, text="", grid=[row,colum], enabled=False)
	
## Instructins Box, Uncomment to display.
#Text(options_box, text=instructions, size=14,height=10,width="fill")
systems_buttons = Box(options_box, height="fill" , border=True, layout="grid", align="left")
restart = PushButton(systems_buttons, width=10, command=restart, text="Restart", grid=[0,0])
power_off = PushButton(systems_buttons, width=10, command=shutdown, text="Power off", grid=[1,0])

# App settings
## Sets a 1 second timer to update the clock and check for bugle calls
app.repeat(timer_interval, check_time)
## Run app in full screen if it's running on a raspberry pi
if ( full_screen == "full"):
	app.set_full_screen()
## Start app!
app.display()