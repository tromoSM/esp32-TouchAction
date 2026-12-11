from websockets.sync.client import connect
from pynput import keyboard 
from webbrowser import open_new_tab
from pygetwindow import getActiveWindow,getAllWindows
from sys import argv
from random import randint
from os import _exit

control=keyboard.Controller()
PINS={
    "PIN_13":None,
    "PIN_27":None,
    "PIN_4":None,
    "PIN_15":None,
    "PIN_14":None,
    "PIN_12":None,
}
UI=True
LIVE=False

PLAY_actions=[
    "dino",
    "media state",
    "mute media",
    "windows",
    "window state",
    "media prev",
    "media next",
    "nothing"
]
PIN_THRESHHOLD={}
LastValues={}

PREFIX=None
GLOBALTHRESHHOLD=25

if len(argv)>1:
    for arg in argv[1:]:
        if arg.startswith('prefix='):
            argname,value=arg.split('=')
            noxval=str(value).replace('x','').replace('X','')
            if value.isdigit() or noxval=='' or noxval.isdigit():
                UI=False
                PREFIX=value
                print(f'prefix was set to "{PREFIX}"')
            else:
                print(f'prefix must only have digits the "X" character')
        elif arg in ('prefix','prefix -h','prefixhelp'):
            ittr=0
            print(f'=== PINS (total:{len(PINS)} pins) ===')
            for pin in PINS:
                print(f'    {pin}')

            print('=== PINS ===')
            for action in PLAY_actions:
                ittr+=1
                print(f'[{ittr}] {action}')
            print('\n')
            print(f'eg : {"".join([str(randint(1,len(PLAY_actions))) for _ in range(len(PINS))])}')
            print('TIP : use X to set "Do nothing" action to the pin')
            
            while True:
                value=input('Enter prefix : ')
                noxval=str(value).replace('x','').replace('X','')
                if value.isdigit() or noxval=='' or noxval.isdigit():
                    UI=False
                    PREFIX=value
                    break
                else:
                    print(f'>> prefix must only have digits the "X" character')
            
            print(f'prefix was set to "{PREFIX}"')
        if arg.startswith('tpin') and '=' in arg and arg.split('=',maxsplit=1)[1].isdigit():
            tpin,value=arg.split('=',1)
            tpinx,pin=tpin.split('tpin')
            value=int(value)
            if pin in PINS:
                if 0<=value<=100:
                    PIN_THRESHHOLD[pin]=value
                else:
                    print(f'>> TPIN ERROR : arg"{arg}" is not valid; value must be between 0-100')
                    raise Exception('TPinError_PinThreshholdNotValid')
            else:
                    print(f'>> TPIN ERROR : arg"{arg}" is not valid; pin:"{pin}" could not be found. ({PINS.get(pin,'<NoItem>')})')
                    raise Exception('TPinError_PinNotFound')

        if arg in ('pins','pinlist'):
            ittr=0
            for pin in PINS:
                ittr+=1
                print(f'[{ittr}] {pin}')    
            _exit(0)


        if arg=='live':
            LIVE=True

LASTACTIVEWINDOW=None

ittr=0
for pin in PINS:
    if not PIN_THRESHHOLD.get(pin,None):
        ittr+=1
        PIN_THRESHHOLD[pin]=GLOBALTHRESHHOLD
print(f'global threshhold {GLOBALTHRESHHOLD} was added to {ittr} pins (-{len(PINS)-ittr})')

if UI:
 for PIN in PINS.keys():
    print(f'=== PINS [4/{PIN}] ===\n')
    ittr=0
    for action in PLAY_actions:
        ittr+=1 
        print(f'[{ittr}] {action.upper()}')
    while True:
        chosen=input(f'Choose one from above (1=>{ittr}) : ')
        chosen=int(chosen)-1
        try:
            PINS[PIN]=PLAY_actions[chosen]
            print(f'>> PIN:{PIN} will trigger action:{PLAY_actions[chosen]}.')
            break
        except IndexError:
            print('>> invalid action')
            pass
elif PREFIX:
    PIN=0
    if len(list(PREFIX))!=len(PINS.keys()):
        print(f'invalid prefix : PREFIX length and Total pin length must be equal ({len(list(PREFIX))}≠{len(PINS.keys())})')
        raise Exception('>> invalid prefix')
    ittr=0
    for PIN in PINS.keys():
        # print(f'{PIN} stringlen({len(PREFIX)} ittr({ittr}))')
        # print(f'1-{PREFIX[ittr]}')
        # print(f'2-{int(PREFIX[ittr])}')
        # print(f'3-{int(PREFIX[ittr])-1}')
        # print(f'4-{(int(PREFIX[ittr]))-1} len({len(PREFIX)})')
        if PREFIX[ittr]=='x':
            PINS[PIN]='nothing'
            print(f'PREFIX/ PIN:{PIN} was set to Nothing')
        else:
            PINS[PIN]=PLAY_actions[(int(PREFIX[ittr]))-1]
            print(f'PREFIX/ PIN:{PIN} was set to {PLAY_actions[int(PREFIX[ittr])-1]}')
        ittr+=1

PLAY_actionDinoOpened=False
PLAY_actionMuteMuted=False

with connect('ws://192.168.1.67:80') as ws:
    print('websocket client is connected')
    if LIVE:
        print(f'{[f"{pin}:{lastval}" for pin,lastval in LastValues.keys()]} '.ljust(100),sep='',end='\r')
    while True:
      try:
        currentreading=ws.recv()
        if currentreading:
            route,value=currentreading.split('|')
            LastValues[route]=value
            if int(value)<PIN_THRESHHOLD[route]:
                if not PINS.get(route,None):
                    print(f'PIN "{route}" does not exist in the current PINS list. manually add "{route}" to PINS to continue')
                    raise Exception('PINNotRecognizedError','pin is not found in PINS and must be added to continue.')
                ACTION=PINS[route]
                print(f'route:{route} value:{value} high:{str(int(value)<40)} action:{ACTION} threshhold:{PIN_THRESHHOLD[route]} difference:{PIN_THRESHHOLD[route]-int(value)}')
                if ACTION=='dino':
                    if not PLAY_actionDinoOpened:
                        open_new_tab('https://chromedino.com/?utm_source=tromosm_proj_esptouch')
                        PLAY_actionDinoOpened=True
                    control.press(keyboard.Key.space)
                    control.release(keyboard.Key.space)
                elif ACTION=='media state':
                    control.press(keyboard.Key.media_play_pause)
                    control.release(keyboard.Key.media_play_pause)
                elif ACTION=='mute media':
                    if not PLAY_actionMuteMuted:
                        control.press(keyboard.Key.media_volume_mute)
                        control.release(keyboard.Key.media_volume_mute)
                        PLAY_actionMuteMuted=True
                    else:
                        control.press(keyboard.Key.media_volume_up)
                        control.release(keyboard.Key.media_volume_up)
                        control.press(keyboard.Key.media_volume_down)
                        control.release(keyboard.Key.media_volume_down)
                        PLAY_actionMuteMuted=False
                elif ACTION=='windows':
                    control.press(keyboard.Key.cmd)
                    control.release(keyboard.Key.cmd)
                elif ACTION=='window state':
                    currentWindow=getActiveWindow()
                    if not LASTACTIVEWINDOW:
                        LASTACTIVEWINDOW=currentWindow
                        currentWindow.minimize()
                    else:
                        LASTACTIVEWINDOW.restore()
                        LASTACTIVEWINDOW=None
                elif ACTION=='media prev':
                    control.press(keyboard.Key.media_previous)
                    control.release(keyboard.Key.media_previous)
                elif ACTION=='media next':
                    control.press(keyboard.Key.media_next)
                    control.release(keyboard.Key.media_next)
                elif ACTION=='nothing':
                    pass
      except (ConnectionError,TimeoutError):
          pass
