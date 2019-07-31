from guizero import App, Window, Text, Box, PushButton, TextBox, Combo
from time import localtime, strftime
from vlc import MediaPlayer
from sys import argv
from os import system
#from git import cmd
import urllib.request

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
	player = MediaPlayer(sounds.get(name))
	player.play()
	#app.info("Playing Sound","Playing Sound: " + name)

## Returns the Description and Time for the schedule
def label_text(array):
	return array[0] + array[1]

## Returns just the bugle will be played
def get_time(array):
	return array[1]

## Disables the last_checked Texbox which turns off the bugle calls.
def stop():
    start_button.enable()
    stop_button.disable()
    last_checked.disable()

## Enables the last_checked Texbox which turns on the bugle calls.
def start():
    start_button.disable()
    stop_button.enable()
    last_checked.enable()

# Test comment
#def git_update():
#	if internet_on():
#		g = cmd.Git(script_path)
#		msg = g.pull()
#		if msg != "Already up to date.":
#			system("/sbin/shutdown -r now")
#		chcek_for_update = False
	
#def internet_on():
#	req = urllib.request.Request('http://www.google.com/')
#	try:
#		urllib.request.urlopen(req)
#		return True
#	except urllib.error.URLError as e:
#		return False

def shutdown():
	if app.yesno("Shutdown?", "Do you want to power off Bugle Boy?"):
		system("/sbin/shutdown -h now")

# This does nothing
def do_nothing():
    return 0

# Variables
version = "1.0"
chcek_for_update = False
script_path = "/home/pi/Desktop/BugleBoy/"

## Timer Settings
timer_seconds = 1
timer_interval = timer_seconds * 1000

## Bugle Settings
bugle_calls = { } # Leave this blank
## This is an array[] of "Tuples()." 
## A Tuple is a collection which is ordered and unchangeable. Allows duplicate members.
## Each Tuple represents a timed bugle call
## Format for each Tuple is: ( Description, Time, Sound )
## This order is very important and changing it will break the progam.
## Tuples can be added or removed
bugle_data = [
	("Reveille: ", "07:00 AM", "Reveille"),
	("Call to Flag: ", "07:40 AM", "FirstCall"),
	("Start First Period: ", "09:00 AM", "Assembly"),
	("End First Period: ", "09:50 AM", "Recall"),
	("Start Second Period: ", "10:00 AM", "Assembly"),
	("End Second Period: ", "10:50 AM", "Recall"),
	("Start Third Period: ", "11:00 AM", "Assembly"),
	("End Third Period: ", "11:50 AM", "Recall"),
	("Call To Lunch: ", "12:15 PM", "MessCall"),
	("Rest Hour: ", "01:15 PM", "Quarters"),
	("Start Fourth Period: ","02:30 PM", "Assembly"),
	("End Fourth Period: ", "03:20 PM", "Recall"),
	("Start Fifth Period: ", "03:30 PM", "Assembly"),
	("End Fifth Period: ", "04:20 PM", "Recall"),
	("Start Sixth Period: ", "04:30 PM", "Assembly"),
	("End Sixth Period: ", "05:30 PM", "Recall"),
	("Call to Flag: ", "05:50 PM", "FirstCall"),
	("Evening Activity: ", "07:15 PM", "Assembly"),
	("Call to Quarters: ", "08:30 PM", "Quarters"),
	("Taps Freshmen: ", "09:00 PM", "Taps"),
	("Taps Juniors: ", "09:30 PM", "Taps"),
	("Taps Seniors: ", "10:00 PM", "Taps"),
]

path_prefix = "./"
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

## This checks for any command line arguments
## TO run the app in full screen pass "full" as an argument to the script
## Like this: python3 ./BugleBoy.py full
if len(argv) > 1:
	full_screen = argv[1]
else:
	full_screen = ""

# App Layout
## Tittle and welcome boxes
app = App(title="BugleBoy " + version, width=800, height=480)
title_box = Box(app, width="fill", align="top", border=True)


## Time boxes
time_box = Box(app, width="fill",layout="grid", border=True)
message = Text(time_box, text="Welcome to BugleBoy " + version, width="30" ,grid=[1,0])
clock = Text(time_box, text="Current Time: " + current_time(),grid=[2,0], width="30", align="left")
last_checked = Text(time_box, text="Last Checked: ",grid=[3,0], width="20", align="right")

## Schedule Box on the left side of the app
schedule = Box(app, height="fill", width="fill", align="left", border=True)
Text(schedule, text="Bugle Schedule", size=12, height=2)
i = 0
## Loops through each Tuple in the bugle_data array 
## It creates a Dictionray of bugle times and sounds to play which is used by the bugle_check() function
## Also creates text boxes that display the Description and Time of each call on screen
for bugle in bugle_data:
	bugle_calls.update({bugle[1] : bugle[2]})
	Text(schedule, text=label_text(bugle), grid=[0,i],color="red",size=9)
	i += 1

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
	PushButton(buttons_box, width=10, text="Play "+name, grid=[row,colum]).update_command(play_sound,[name])
	row += 1
	if row > 1:
		row = 0
		colum += 1

## Adds extra spacer button if there is an odd number of buttons in the grid
if row == 1:
	spacer_3 = PushButton(buttons_box, width=10, command=do_nothing, text="", grid=[row,colum], enabled=False)
	
## Instructins Box, Uncomment to display.
#Text(options_box, text=instructions, size=14,height=10,width="fill")
power_off = PushButton(options_box, width=10, command=shutdown, text="Power off")

# App settings
## Sets a 1 second timer to update the clock and check for bugle calls
app.repeat(timer_interval, check_time)
## Run app in full screen if it's running on a raspberry pi
if ( full_screen == "full"):
	app.set_full_screen()
## Start app!
app.display()