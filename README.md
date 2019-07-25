# Realest Notes

BugleBoy v1.0
By Nelson de Witt

BugleBoy was designed to play bugle calls at [Camp Frank A. Day](https://www.wsymca.org/camps/frank-a-day) according to the camp's 2019 schedule. It is meant to run a raspberry pi but will work on any computer that running Python3, GUIZero, and the VLC Player. 

## Setup

1. Install Python 3

Usually comes pre installed on Raspbian OS. If it's not, or you want to install it on another Linux OS run the following command.

```
sudo apt install python 3
```

2. Install GUIZero

GUIZero is a python package that makes it easy to create a graphical user interface for your application. Install it by running: 

```
pip3 install guizero
```

3. VLC

VLC is a robust media player that is used to play the bugle sounds. Install it by running: 
```
sudo apt install vlc 
```

4. Python-VLC

This is the bridge between python and the vlc player. Install it by running: 

```
pip3 install python-vlc
```

### Usage

The schedule is created from the **bugle_data** array that contains a description, time code, and sound to play. Sound buttons are generated automatically from the **sounds** array. 

A repeating timer updates the clock and at “00” seconds, checks to see if a bugle sound should be played. Sounds can be paused using the on/off switches. 

The app is designed to accommodate any schedule or sounds you wish to setup. All you have to do is change the bugle_data and sound arrays. BE CAREFUL, the structure of these data sets are very import. Make sure your data matches the instructions in the comments. 