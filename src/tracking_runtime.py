"""Capture outside the shared lock; keep hover timing and target identity stable."""
import ctypes
import math
import time


class Point(ctypes.Structure):
    _fields_ = [('x',ctypes.c_long),('y',ctypes.c_long)]


def update_tracks(tracks, detections, now, delay, left=0, top=0):
    tracks[:] = [track for track in tracks if now-track['seen'] < .25]
    used=set()
    for x,y,radius,score in detections:
        x,y=x+left,y+top
        candidates=[]
        for index,track in enumerate(tracks):
            distance=(track['x']-x)**2+(track['y']-y)**2
            if (index not in used and .65*track['r'] <= radius <= 1.5*track['r']
                    and distance <= max(12, min(radius,track['r'])*.35)**2):
                candidates.append((distance,index))
        if candidates:
            _,index=min(candidates)
            tracks[index].update(x=x,y=y,r=radius,seen=now)
        else:
            tracks.append(dict(x=x,y=y,r=radius,seen=now,due=now+delay,clicked=False))
            index=len(tracks)-1
        used.add(index)


def advanced_mode(app):
    selection=getattr(app,'harpoon_selection',None)
    return selection is not None and selection.detector() in ('dream','crystal')


def update_advanced_tracks(tracks, detections, now, delay, left=0, top=0, captured_at=None):
    """Keep local verification authoritative over a slower, older full scan."""
    captured_at=now if captured_at is None else captured_at
    tracks[:]=[track for track in tracks if now-track['seen']<.25]
    used=set()
    for detection in detections:
        x,y,radius,score=detection
        kind=getattr(detection,'kind','pull')
        x,y=x+left,y+top
        matches=[]
        for index,track in enumerate(tracks):
            distance=(track['x']-x)**2+(track['y']-y)**2
            if (index not in used and track.get('kind',kind)==kind and .6*track['r']<=radius<=1.6*track['r']
                    and distance<=max(16,min(radius,track['r'])*.8)**2):
                matches.append((distance,index))
        if matches:
            _,index=min(matches)
            track=tracks[index]
            if track.get('_verified_at',0)<=captured_at:
                track.update(x=x,y=y,r=radius,seen=max(track['seen'],captured_at),kind=kind)
        else:
            tracks.append(dict(x=x,y=y,r=radius,seen=captured_at,due=now+delay,clicked=False,kind=kind))
            index=len(tracks)-1
        used.add(index)



def target_priority(app, target):
    selection=getattr(app,'harpoon_selection',None)
    if selection is not None and selection.detector()=='dream':
        return (0 if target.get('kind')=='curse' else 1, target['due'])
    return (0,target['due'])


def current_target(app, target, generation, now, max_age=.09):
    return (app.running and app.generation == generation and not target['clicked']
            and now-target['seen'] < max_age and any(track is target for track in app.tracks))


def scan(app, base):
    try:
        with base.CAPTURE() as capture:
            monitor=dict(capture.monitors[1])
            while not app.quit.is_set():
                began=time.perf_counter()
                with app.lock:
                    enabled=app.running
                    generation=app.generation
                    region=dict(app.region or monitor)
                if not enabled or not app.mouse.active():
                    with app.lock:
                        app.tracks.clear()
                    app.quit.wait(.025)
                    continue
                captured_at=time.perf_counter()
                frame=base.np.array(capture.grab(region))[:,:,:3]
                detections=base.detect(frame)
                now=time.perf_counter()
                with app.lock:
                    if generation != app.generation or not app.running:
                        continue
                    if advanced_mode(app):
                        update_advanced_tracks(app.tracks,detections,now,app.delay,region['left'],region['top'],captured_at)
                    else:
                        update_tracks(app.tracks,detections,now,app.delay,region['left'],region['top'])
                app.quit.wait(max(.002,.025-(time.perf_counter()-began)))
    except Exception as error:
        app.emit('error',str(error))


def click(app, base):
    held=False
    try:
        api=app.mouse.api
        api.GetCursorPos.argtypes=[ctypes.POINTER(Point)]
        api.GetCursorPos.restype=ctypes.c_int
        def position():
            point=Point()
            if not api.GetCursorPos(ctypes.byref(point)):
                raise RuntimeError('Windows could not read the cursor position.')
            return point.x,point.y
        with base.CAPTURE() as capture:
            while not app.quit.is_set():
                now=time.perf_counter()
                active=app.mouse.active()
                with app.lock:
                    generation=app.generation
                    advanced=advanced_mode(app)
                    max_age=.25 if advanced else .09
                    pending=[t for t in app.tracks if not t['clicked'] and now-t['seen']<max_age]
                    target=min(pending,key=lambda t:target_priority(app,t),default=None) if app.running and active else None
                    for other in app.tracks:
                        if not other['clicked'] and other is not target:
                            base._hover_update(other,False,now,app.delay)
                    snapshot=dict(target) if target is not None else None
                # Screen capture and recognition can block. Never hold app.lock here.
                area=base._safe_green_area(capture,app.mouse,snapshot) if snapshot is not None else None
                pressed=False
                with app.lock:
                    now=time.perf_counter()
                    if target is not None and current_target(app,target,generation,now,max_age):
                        aim=area[0] if area is not None else None
                        metadata=area[4] if area is not None and len(area)>4 else {}
                        verified_at=metadata.get('captured_at',now)
                        if advanced and aim is not None and now-verified_at>.15:
                            aim=None
                        if (aim is None or math.hypot(aim[0]-target['x'],aim[1]-target['y'])>max(6,target['r']*(.8 if advanced else .25))
                                or not app.mouse.active()):
                            base._hover_update(target,False,now,app.delay)
                        else:
                            if advanced:
                                target.update(x=aim[0],y=aim[1],r=metadata.get('radius',target['r']),seen=verified_at,_verified_at=verified_at,kind=metadata.get('kind',target.get('kind','pull')))
                            before=position()
                            distance=math.hypot(before[0]-aim[0],before[1]-aim[1])
                            previous=target.get('_last_aim')
                            following=(advanced and previous is not None
                                       and math.hypot(before[0]-previous[0],before[1]-previous[1])<=max(3,target['r']*.10)
                                       and math.hypot(aim[0]-previous[0],aim[1]-previous[1])<=max(8,target['r']*.25))
                            if distance>max(6,target['r']*.20) and not following:
                                base._hover_update(target,False,now,app.delay)
                            # Ignore <=2px recognition jitter while staying in the verified center.
                            if distance>2:
                                app.mouse.move(*aim)
                            app.last_pointer=aim
                            if advanced:
                                target['_last_aim']=aim
                            after=position()
                            centered=math.hypot(after[0]-aim[0],after[1]-aim[1])<=3
                            now=time.perf_counter()
                            ready=base._hover_update(target,centered,now,app.delay)
                            if (ready and current_target(app,target,generation,now,.15 if advanced else .09)
                                    and app.mouse.active() and not app.quit.is_set()):
                                target['_last_hover_ms']=(now-target['_hover_since'])*1000
                                app.mouse.send(0x0002)
                                if advanced:
                                    # The legacy send hook chooses the oldest due target.
                                    # CURSE priority may choose a different target, so
                                    # attribute its release/retry to the actual click.
                                    app.mouse._held_target=target
                                    target['_auto_retry_queued']=False
                                held=True
                                target['clicked']=True
                                target['_hover_since']=None
                                pressed=True
                if pressed:
                    try:
                        app.quit.wait(.050)
                    finally:
                        app.mouse.send(0x0004)
                        held=False
                    app.emit('click',f"hover_ms={target.get('_last_hover_ms',0):.1f}; resets={target.get('_hover_resets',0)}")
                app.quit.wait(.005)
    except Exception as error:
        app.emit('error',str(error))
    finally:
        if held:
            try:
                app.mouse.send(0x0004)
            except Exception as error:
                app.emit('error',str(error))


def install(base):
    base.App.scan=lambda app:scan(app,base)
    base.App.click=lambda app:click(app,base)
