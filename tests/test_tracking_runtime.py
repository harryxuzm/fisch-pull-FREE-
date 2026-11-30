import ast
import ctypes
from pathlib import Path
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import tracking_runtime as runtime

# Execute the original pure hover function without initializing Windows input.
source=ast.parse((Path(__file__).resolve().parents[1]/'src/fisch_tracking.py').read_text(encoding='utf-8'))
hover=next(node for node in source.body if isinstance(node,ast.FunctionDef) and node.name=='_hover_update')
namespace={}
exec(compile(ast.Module(body=[hover],type_ignores=[]),'<hover>','exec'),namespace)


class TrackingTests(unittest.TestCase):
    def test_small_motion_keeps_identity_large_jump_creates_new_target(self):
        tracks=[]
        runtime.update_tracks(tracks,[(100,100,60,.9)],1,.2)
        first=tracks[0];first['_hover_since']=1
        runtime.update_tracks(tracks,[(103,99,61,.9)],1.025,.2)
        self.assertIs(tracks[0],first)
        self.assertEqual(first['_hover_since'],1)
        runtime.update_tracks(tracks,[(150,100,60,.9)],1.05,.2)
        self.assertEqual(len(tracks),2)
        self.assertNotIn('_hover_since',tracks[1])
        self.assertFalse(tracks[1]['clicked'])
        runtime.update_tracks(tracks,[],1.4,.2)
        self.assertEqual(tracks,[])

    def run_clicker(self, mutation=None, lost_validation=False):
        clock=[1.]
        track=dict(x=100,y=100,r=60,seen=1.,due=1.2,clicked=False)
        cursor=[100,100];moves=[];sent=[];events=[];validation_count=[0]
        app=SimpleNamespace(lock=threading.RLock(),running=True,generation=0,tracks=[track],delay=.2,last_pointer=None)
        class Quit:
            def is_set(self):return clock[0]>=1.65
            def wait(self,duration):
                clock[0]+=duration
                track['seen']=clock[0]  # a continuing scan sees this stationary button
        app.quit=Quit()
        def get_position(pointer):
            point=ctypes.cast(pointer,ctypes.POINTER(runtime.Point)).contents
            point.x,point.y=cursor
            return 1
        def move(x,y):moves.append((x,y));cursor[:]=[x,y]
        app.mouse=SimpleNamespace(api=SimpleNamespace(GetCursorPos=get_position),active=lambda:True,
                                  move=move,send=lambda flag:sent.append((flag,clock[0])))
        app.emit=lambda *args:events.append(args)
        class Capture:
            def __enter__(self):return self
            def __exit__(self,*args):pass
        def validate(capture,mouse,snapshot):
            validation_count[0]+=1
            # A separate scanner thread must acquire the shared lock during capture.
            available=[]
            def try_lock():
                got=app.lock.acquire(timeout=.02);available.append(got)
                if got:app.lock.release()
            thread=threading.Thread(target=try_lock);thread.start();thread.join()
            self.assertEqual(available,[True])
            if mutation:mutation(app)
            if lost_validation and 1.1<clock[0]<1.15:return None
            return ((100+validation_count[0]%2,100),None,None,None)
        base=SimpleNamespace(CAPTURE=Capture,_safe_green_area=validate,_hover_update=namespace['_hover_update'])
        with patch.object(runtime.time,'perf_counter',side_effect=lambda:clock[0]):
            runtime.click(app,base)
        self.assertFalse([event for event in events if event[0]=='error'],events)
        return sent,moves,events

    def test_hover_delay_once_and_jitter_without_cursor_chatter(self):
        sent,moves,events=self.run_clicker()
        self.assertEqual([flag for flag,_ in sent],[0x0002,0x0004])
        self.assertGreaterEqual(sent[0][1],1.2)
        self.assertLess(sent[0][1],1.215)
        self.assertEqual(moves,[])

    def test_lost_fresh_validation_restarts_hover(self):
        sent,_,_=self.run_clicker(lost_validation=True)
        self.assertGreaterEqual(sent[0][1],1.35)

    def test_stop_or_preset_change_during_capture_cannot_click(self):
        for mutation in (lambda app:setattr(app,'running',False),
                         lambda app:setattr(app,'generation',app.generation+1),
                         lambda app:app.tracks.clear()):
            sent,_,_=self.run_clicker(mutation)
            self.assertEqual(sent,[])
