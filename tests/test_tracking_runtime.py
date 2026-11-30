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

    def run_clicker(self, mutation=None, lost_validation=False, advanced=False, scan_refresh=True, motion=False, old_crop=False, absent=False, jump=False, curse_priority=False):
        clock=[1.]
        track=dict(x=100,y=100,r=60,seen=1. if scan_refresh else .88,due=1.2,clicked=False)
        cursor=[100,100];moves=[];sent=[];events=[];validation_count=[0]
        app=SimpleNamespace(lock=threading.RLock(),running=True,generation=0,tracks=[track],delay=.2,last_pointer=None)
        if curse_priority:
            track['kind']='pull'
            app.tracks.append(dict(x=150,y=100,r=60,seen=1.,due=1.3,clicked=False,kind='curse'))
        if advanced:
            app.harpoon_selection=SimpleNamespace(detector=lambda:advanced if isinstance(advanced,str) else 'dream')
        class Quit:
            def is_set(self):return clock[0]>=1.65
            def wait(self,duration):
                clock[0]+=duration
                if scan_refresh:
                    track['seen']=clock[0]  # continuing full scan, when enabled
        app.quit=Quit()
        def get_position(pointer):
            point=ctypes.cast(pointer,ctypes.POINTER(runtime.Point)).contents
            point.x,point.y=cursor
            return 1
        def move(x,y):moves.append((x,y));cursor[:]=[x,y]
        def send(flag):
            sent.append((flag,clock[0]))
            if flag==0x0002:
                app.mouse._held_target=track  # model the legacy oldest-target attribution
            if flag==0x0004:
                events.append(('released_target',getattr(app.mouse,'_held_target',{}).get('kind')))
        app.mouse=SimpleNamespace(api=SimpleNamespace(GetCursorPos=get_position),active=lambda:True,
                                  move=move,send=send)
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
            if absent:return None
            x=100+int((clock[0]-1)*100) if motion else 100+validation_count[0]%2
            if curse_priority:x=snapshot['x']
            if jump and clock[0]>=1.15:x+=35
            metadata=dict(captured_at=clock[0]-(.2 if old_crop else 0),radius=60,score=.9)
            return ((x,100),None,None,None,metadata)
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
            for advanced in (False,True):
                sent,_,_=self.run_clicker(mutation,advanced=advanced)
                self.assertEqual(sent,[])

    def test_fresh_local_check_allows_click_during_slow_full_scan(self):
        old_sent,_,_=self.run_clicker(scan_refresh=False)
        self.assertEqual(old_sent,[])  # old freshness gate reproduces track-without-click
        green_sent,_,_=self.run_clicker(advanced='green',scan_refresh=False)
        self.assertEqual(green_sent,[])  # Halibut retains its existing freshness rules
        for preset in ('dream','crystal'):
            sent,_,_=self.run_clicker(advanced=preset,scan_refresh=False)
            self.assertEqual([flag for flag,_ in sent],[0x0002,0x0004])
            self.assertGreaterEqual(sent[0][1],1.2)

    def test_smooth_motion_preserves_full_hover_without_full_scan_updates(self):
        sent,moves,_=self.run_clicker(advanced=True,scan_refresh=False,motion=True)
        self.assertEqual([flag for flag,_ in sent],[0x0002,0x0004])
        self.assertGreaterEqual(sent[0][1],1.2)
        self.assertLess(sent[0][1],1.215)
        self.assertTrue(moves)

    def test_large_local_jump_restarts_delay(self):
        sent,_,_=self.run_clicker(advanced=True,jump=True)
        self.assertEqual(len(sent),2)
        self.assertGreaterEqual(sent[0][1],1.35)

    def test_fresh_evidence_is_required_in_advanced_mode(self):
        for options in (dict(absent=True),dict(old_crop=True)):
            sent,_,_=self.run_clicker(advanced=True,**options)
            self.assertEqual(sent,[])
        sent,_,_=self.run_clicker(advanced=True,lost_validation=True)
        self.assertGreaterEqual(sent[0][1],1.35)

    def test_old_full_frame_cannot_rewind_new_local_position(self):
        track=dict(x=120,y=100,r=60,seen=1.2,due=1.3,clicked=False,_verified_at=1.2)
        tracks=[track]
        runtime.update_advanced_tracks(tracks,[(100,100,60,.9)],1.25,.2,captured_at=1.1)
        self.assertEqual(len(tracks),1)
        self.assertEqual((track['x'],track['seen']),(120,1.2))
        runtime.update_advanced_tracks(tracks,[(140,100,60,.9)],1.3,.2,captured_at=1.29)
        self.assertEqual(len(tracks),1)
        self.assertEqual(track['x'],140)

    def test_curse_is_clicked_before_older_pull_with_correct_release_target(self):
        sent,moves,events=self.run_clicker(advanced=True,curse_priority=True)
        self.assertEqual(moves[0],(150,100))
        self.assertGreaterEqual(sent[0][1],1.2)
        releases=[event[1] for event in events if event[0]=='released_target']
        self.assertEqual(releases[0],'curse')

    def test_tracking_does_not_merge_pull_and_curse(self):
        from dream_waker import DreamDetection
        tracks=[]
        runtime.update_advanced_tracks(tracks,[DreamDetection((100,100,60,.9),'pull')],1,.2)
        runtime.update_advanced_tracks(tracks,[DreamDetection((110,100,60,.9),'curse')],1.025,.2)
        self.assertEqual(len(tracks),2)
        self.assertEqual({t['kind'] for t in tracks},{'pull','curse'})
        app=SimpleNamespace(harpoon_selection=SimpleNamespace(detector=lambda:'green'))
        ordered=sorted(tracks,key=lambda t:runtime.target_priority(app,t))
        self.assertEqual(ordered[0]['kind'],'pull')  # non-Dream keeps chronological order
