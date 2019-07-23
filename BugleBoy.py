from guizero import App, Window, Text, Box, PushButton, TextBox, Combo
from time import localtime, strftime

def current_time():
	return strftime("%I:%M %p", localtime())

def do_nothing():
	app.info("Nothing","Times do not match")
#    return 0

def check():
	check_time = current_time()
	time.value = "Current Time: " + check_time
	bugle_times.get(current_time(),do_nothing)()

def update():
	bugle_times.get("04:40 PM",do_nothing)()
	
def play_reveille():
	app.info("Playing Sound","Reveille!")
def play_FirstCall():
	app.info("Playing Sound","First Call!")

version = "0.1"
app = App(title="BugleBoy " + version, width=800, height=400)
message = Text(app, text="Welcome to BugleBoy " + version, height=2, size=18)
time = Text(app, text="Current Time: " + current_time())

box = Box(app, layout="grid", grid=[1,0])
button1 = PushButton(box, width=10, command=update, text="1", grid=[0,0])
button2 = PushButton(box, width=10, command=do_nothing, text="2", grid=[1,0])
button3 = PushButton(box, width=10, command=do_nothing, text="3", grid=[2,0])
button4 = PushButton(box, width=10, command=do_nothing, text="4", grid=[0,1])
button5 = PushButton(box, width=10, command=do_nothing, text="5", grid=[1,1])
button6 = PushButton(box, width=10, command=do_nothing, text="6", grid=[2,1])

schedule = Box(app, layout="grid", grid=[1,0])
reveille_label = Text(schedule, text="Reveille: ", grid=[0,0])
reveille_time = Text(schedule, text='11:43 AM', width=8, grid=[1,0])
call_to_flag_label = Text(schedule, text="Call to Flag: ", grid=[0,1])
call_to_flag_time = Text(schedule, text='04:35 PM', width=8, grid=[1,1])

bugle_times = {
	reveille_time.value : play_reveille,
	call_to_flag_time.value : play_FirstCall,
}

time.repeat(5000, check)
#app.set_full_screen()
app.display()