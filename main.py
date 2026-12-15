from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosedError,ConnectionClosed
from pynput import keyboard 
from webbrowser import open_new_tab
from pygetwindow import getActiveWindow,getAllWindows
from sys import argv
from random import randint
from os import _exit
from time import perf_counter
from json import loads,JSONDecodeError
from localstorage import CreateLocalstorageFile,getItem,load,setItem,LocalstorageFileExists
control=keyboard.Controller()

PINS={
    "PIN_13":None,
    "PIN_27":None,
    "PIN_4":None,
    "PIN_15":None,
    "PIN_14":None,
    "PIN_12":None,
    "PIN_32":None,
    "PIN_33":None
}
UI=True
LIVE=False
RAW=False
RAW_LAST=None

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
ContinuousFiring={}
LastValues={}
LastValuesX={}

PREFIX=None
GLOBALTHRESHHOLD=25
GLOBALUPDATETIME=50
UPDATETIMEUPDATED=False
_INITIALUPDATETIME=50
_INITIALLIVE_MSG='LIVE READINGS'
LIVE_MSG=_INITIALLIVE_MSG
GLOBALCONTINUOUSFIRING=True

ARGS=argv
if len(ARGS)>1:
  if not LocalstorageFileExists('storage.storage'):
    CreateLocalstorageFile('storage.storage','tromosm.gt.tc','tromosm7@gmail.com','tromosm.esp32touchaction.ls')
  load('storage.storage')
  if not 'oldarg' in argv:
    setItem('lastargs',ARGS)
      
  def refresharg():
    global UI,tpinx,GLOBALCONTINUOUSFIRING,GLOBALTHRESHHOLD,GLOBALUPDATETIME,ContinuousFiring,UPDATETIMEUPDATED,LIVE,RAW,ARGS
    for arg in ARGS[1:]:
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

        if arg.startswith('update=') or arg.startswith('updatedelay='):
            argg,val=arg.split('=',1)
            if val.isdigit():
                GLOBALUPDATETIME=int(val)
                UPDATETIMEUPDATED=True
            else:
                print(f'>> error in arg:"{arg}". value must be a digit')
        if arg in ('resethz','resetupdaterate'):
            UPDATETIMEUPDATED=True
            GLOBALUPDATETIME=_INITIALUPDATETIME
        if arg=='live':
            LIVE=True
        if arg in ('raw','showraw','showrawvalues'):
            RAW=True
        if arg in ('onetimefire','oneshot'):
            GLOBALCONTINUOUSFIRING=False
        elif arg.startswith('onetime=') or arg.startswith('contin'):
            _,array=arg.split('=',1)
            try:
                pinlist=[]
                if ',' in array:
                    pinlist=array.split(',')
                else:
                    pinlist.append(array)

                for pin in pinlist:
                    print(f'{pin}')
                    ContinuousFiring[pin]=False

            except Exception:
                print(f'>> error in arg:"{arg}". value must be an array of pins\nEg: onetime=PIN_4,PIN_13')
        if arg=='oldarg':
            if getItem('lastargs'):
                ARGS=getItem('lastargs')
                refresharg()
            else:
                print('>> No old arg to continue')
                raise Exception('NoOldArg')
  refresharg()
LASTACTIVEWINDOW=None

ittr=0
for pin in PINS:
    if not PIN_THRESHHOLD.get(pin,None):
        ittr+=1
        PIN_THRESHHOLD[pin]=GLOBALTHRESHHOLD
print(f'global threshhold {GLOBALTHRESHHOLD} was added to {ittr} pins (-{len(PINS)-ittr})')
ittr=0
for pin in PINS:
    if not ContinuousFiring.get(pin,None):
        ittr+=1
        ContinuousFiring[pin]=GLOBALTHRESHHOLD
print(f'Continuous firing {GLOBALCONTINUOUSFIRING} was set to {ittr} pins (-{len(PINS)-ittr})')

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
LastDataTime=perf_counter()

with connect('ws://192.168.1.67:80') as ws:
    print('websocket client is connected')
    if UPDATETIMEUPDATED:
        ws.send(f'updateRate={GLOBALUPDATETIME}')
    while True:
      try:
        CurrentTime=perf_counter()
        if LIVE and not RAW:
            print(f'{LIVE_MSG} : {" | ".join([f"{pin}:{lastval}" for pin,lastval in LastValues.items()])}'.ljust(100),sep='',end='\r')
        elif LIVE and RAW:
            if RAW_LAST:
                print(RAW_LAST)
            else:
                print('waiting for esp to respond...')

        currentreading=ws.recv()
        if currentreading:
            LastDataTime=perf_counter()
            data=None
            try:
                LIVE_MSG=_INITIALLIVE_MSG
                data=loads(currentreading)
                RAW_LAST=data
            except Exception as er:
                if str(currentreading).startswith('2*'):
                    if currentreading.startswith('2*success'):
                        _,currentval=currentreading.split('2*success|',1)
                        if int(currentval)==GLOBALUPDATETIME:
                            print(f'Update rate was set to {GLOBALUPDATETIME}'.ljust(100))
                        else:
                            print(f'Update rate was not updated (noerr) {currentval}'.ljust(100))
                    elif str(currentreading).replace('2*','').isdigit():
                        print(f'Update rate failed to be updated to {GLOBALUPDATETIME}. Update rate is currently {currentreading.replace('2*')}'.ljust(100))
                    else:
                        print(currentreading)
                    print('\n'.ljust(100))
                else:
                    print(er)
                    print(currentreading)
                    print('\n'.ljust(100))
                continue
            finally:
              for pin in PINS:
                if not data:
                    continue
                value=data.get('readings',{}).get(pin,None)
                if not value:
                    continue
                route=pin
                LastValues[pin]=value
                if not PIN_THRESHHOLD.get(route,None):
                    print(f'>> PIN "{route}" does not exist in the current PINS list. manually add "{route}" to PINS to continue. (error caught from prepinthreshhold)')
                    raise Exception('PINNotRecognizedError_prethreshhold','pin is not found in PINS and must be added to continue.')
                if value<PIN_THRESHHOLD[route]:
                    if not PINS.get(route,None):
                        print(f'>> PIN "{route}" does not exist in the current PINS list. manually add "{route}" to PINS to continue')
                        raise Exception('PINNotRecognizedError','pin is not found in PINS and must be added to continue.')
                    ACTION=PINS[route]
                    if not LIVE and not RAW:
                        print(f'route:{route} value:{value} high:{str(value<40)} action:{ACTION} threshhold:{PIN_THRESHHOLD[route]} difference:{PIN_THRESHHOLD[route]-int(value)}')
                    elif not LIVE and RAW:
                        print(data)
                    if not ContinuousFiring[route] and LastValuesX.get(route):
                        continue
                    LastValuesX[route]=True
                    # if ContinuousFiring[pin]:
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
                    elif ACTION=='':
                        pass
                elif not ContinuousFiring[route]:
                    LastValuesX[route]=False
      except (ConnectionError,TimeoutError,ConnectionClosed,ConnectionClosedError):
          LIVE_MSG='NOT CONNECTED'
