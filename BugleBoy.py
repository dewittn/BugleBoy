from guizero import App, Window, Text, Box, PushButton, TextBox, Combo
from time import localtime, strftime
import vlc
from sys import platform

# Functions
def current_time(type = "normal"):
	return strftime(time_formats.get(type), localtime())

def do_nothing():
    return 0

def check_time():
	clock.value = "Current Time: " + current_time("full")
	if (current_time("seconds") == "00"):
		if (stop_button.enabled):
			bugle_check()
			
def bugle_check():
	last_checked.value = "Last Checked: " + current_time()
	bugle_call = bugle_calls.get(current_time(),False)
	if bugle_call:
		play_sound(bugle_call)

def play_sound(name):
	player = vlc.MediaPlayer(sounds.get(name))
	player.play()
#	app.info("Playing Sound","Playing Sound: " + name)
	
def label_text(array):
	return array[0] + array[1]

def get_time(array):
	return array[1]
	
def start():
    start_button.disable()
    stop_button.enable()
    last_checked.enable()

def stop():
    start_button.enable()
    stop_button.disable()
    last_checked.disable()
    
	
# Variables
version = "1.0"

## Timer Settings
timer_seconds = 1
timer_interval = timer_seconds * 1000

## Bugle Settings
bugle_calls = { } # Leave this blank
bugle_data = [
	("Reveille: ", "07:02 AM", "Reveille"),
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

time_formats = {
	"normal"  : "%I:%M %p",
	"full"    : "%I:%M:%S %p",
	"seconds" : "%S"
}

instructions = "There are the app instructions\n" \
			 + "that will be displayed at the\n bottom of the app,\n below the options buttons."

# App Layout
app = App(title="BugleBoy " + version, width=600, height=800)
title_box = Box(app, width="fill", align="top", border=True)
message = Text(title_box, text="Welcome to BugleBoy " + version, height=2, size=18)

time_box = Box(app, width="fill",layout="grid", border=True)
clock = Text(time_box, text="Current Time: " + current_time(),grid=[0,0], width="50", align="left")
last_checked = Text(time_box, text="Last Checked: ",grid=[1,0], width="50", align="right")

schedule = Box(app, height="fill", width="fill", align="left", border=True)
Text(schedule, text="Bugle Schedule", size=14, height=2)
i = 0
for bugle in bugle_data:
	bugle_calls.update({bugle[1] : bugle[2]})
	Text(schedule, text=label_text(bugle), grid=[0,i],color="red")
	i += 1

options_box = Box(app, height="fill" , border=True, align="right")
Text(options_box, text="Options", size=14,height=2,align="top")
buttons_box = Box(options_box, height="fill" , border=True, layout="grid")
start_button = PushButton(buttons_box, width=10, command=start, text="Bugles On", grid=[0,0], enabled=False)
stop_button = PushButton(buttons_box, width=10, command=stop, text="Bugles Off", grid=[1,0])

# Auto Generate Buttons to play individual sounds
row = 0
colum = 1
for name in sounds:
	PushButton(buttons_box, width=10, text="Play "+name, grid=[row,colum]).update_command(play_sound,[name])
	row += 1
	if row > 1:
		row = 0
		colum += 1
Text(options_box, text=instructions, size=14,height=10,width="fill")

app.repeat(timer_interval, check_time)
if (platform == "linux"):
	app.set_full_screen()
app.display()