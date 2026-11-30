"""Crystal Crasher gold PULL! recognition, sampled from the supplied clip."""
import base64
import time
import cv2
import numpy as np
from dream_waker import detect_dream

TEXT_BITS = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP+Hg4cA8AcA/8eDhwDwBwD/x4OHAPAHAOHng4cA8AcA4eeDhwDwBwDh54OHAPAHAOHHg4cA8AcA/8eDhwDwBwD/h4OHAPAHAP8Hg4cA8AcA4AeDhwDwAADgB4eHAPAAAOADxwcA8AcA4AP/B/z/zwDgAf4H/P/HAOAAfAf8/8cAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
TEXT = np.unpackbits(np.frombuffer(base64.b64decode(TEXT_BITS), np.uint8)).reshape(28, 64)

COUNTED_TEXT_BITS = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB/A4GDADADAH/DgYMAMAMAf8OBgwAwAwBx44GDADADAGDjgYMAMAMAYOOBhwAwAwBg44OHADADAGDjg4MAMAMAccODhwAwAwB/g4OHADADAH8Dg4cAMAAAYAODhwAwAABgA8OHADAAAGAB/wP8P8MAYAH/A/x/w4BgAH4D/D/DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
COUNTED_TEXT = np.unpackbits(np.frombuffer(base64.b64decode(COUNTED_TEXT_BITS), np.uint8)).reshape(28, 64)


def gold_mask(frame):
    return cv2.inRange(cv2.cvtColor(frame, cv2.COLOR_BGR2HSV),
                       np.array([10, 55, 200], np.uint8),
                       np.array([40, 255, 255], np.uint8))


def detect_crystal(frame):
    mask = gold_mask(frame)
    contours = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]
    results = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if min(w, h) < 26 or max(w, h) > 400 or not .85 < w / h < 1.18:
            continue
        (cx, cy), radius = cv2.minEnclosingCircle(contour)
        if cv2.contourArea(contour) / max(1, np.pi * radius**2) < .84:
            continue
        # A nearly complete bright gold rim is required, not an arbitrary blob.
        angles = np.linspace(0, 2*np.pi, 96, endpoint=False)
        rim = []
        for fraction in (.90, .94, .98, 1.04, 1.08):
            xx = np.clip(np.rint(cx+radius*fraction*np.cos(angles)).astype(int), 0, frame.shape[1]-1)
            yy = np.clip(np.rint(cy+radius*fraction*np.sin(angles)).astype(int), 0, frame.shape[0]-1)
            rim.append(mask[yy, xx] > 0)
        if np.mean(np.any(rim, axis=0)) < .85:
            continue
        best = 0.
        # Counter buttons place a smaller PULL! line above the circular center.
        for reference, width, height, offset in ((TEXT,.73,.30,0), (COUNTED_TEXT,.65,.24,-.20)):
            for scale in (.90, .95, 1., 1.05):
                rr = radius * scale
                tx, ty = cx, cy + rr*offset
                left, right = round(tx-rr*width), round(tx+rr*width)
                top, bottom = round(ty-rr*height), round(ty+rr*height)
                if left < 0 or top < 0 or right > frame.shape[1] or bottom > frame.shape[0]:
                    continue
                sample = gold_mask(cv2.resize(frame[top:bottom, left:right], (64,28))) > 0
                padded = np.pad(sample, 1)
                for dy in range(3):
                    for dx in range(3):
                        ink = padded[dy:dy+28, dx:dx+64]
                        score = 2*np.count_nonzero(ink & (reference > 0))/max(1,np.count_nonzero(ink)+np.count_nonzero(reference))
                        best = max(best, float(score))
        if best >= .72:
            results.append((round(cx), round(cy), radius, best))
    unique = []
    for item in sorted(results, key=lambda item:item[3], reverse=True):
        if not any((item[0]-old[0])**2+(item[1]-old[1])**2 < (.5*min(item[2],old[2]))**2 for old in unique):
            unique.append(item)
    return unique


def install(base, menu, selected_detector=None):
    """Extend both tracking and final pre-click validation; preserve green detection."""
    if getattr(base, '_crystal_installed', False):
        return
    base._crystal_installed = True
    original_detect = menu._original_detect
    original_safe = base._safe_green_area

    def detect_all(frame):
        choice = selected_detector() if selected_detector else 'all'
        if choice == 'green':
            return original_detect(frame)
        if choice == 'crystal':
            return detect_crystal(frame)
        if choice == 'dream':
            return detect_dream(frame)
        return sorted(original_detect(frame) + detect_crystal(frame),
                      key=lambda item:item[3], reverse=True)

    def safe_area(capture, mouse, target):
        choice = selected_detector() if selected_detector else 'all'
        if choice == 'green':
            return original_safe(capture, mouse, target)
        # Validate only a small fresh crop around the tracked button before clicking.
        vx, vy, vw, vh = [mouse.api.GetSystemMetrics(i) for i in (76,77,78,79)]
        half = max(20, round(target['r']*2.0))
        left, top = max(vx,target['x']-half), max(vy,target['y']-half)
        right, bottom = min(vx+vw,target['x']+half+1), min(vy+vh,target['y']+half+1)
        if right <= left or bottom <= top:
            return None
        captured_at=time.perf_counter()
        frame = np.array(capture.grab(dict(left=left,top=top,width=right-left,height=bottom-top)))[:,:,:3]
        detector=detect_dream if choice == 'dream' else detect_crystal
        matches=[]
        for detection in detector(frame):
            x,y,radius,score=detection
            kind=getattr(detection,'kind','pull')
            if choice=='dream' and target.get('kind',kind)!=kind:
                continue
            distance=(left+x-target['x'])**2+(top+y-target['y'])**2
            if (distance <= max(15,target['r']*.85)**2
                    and target['r']*.65 <= radius <= target['r']*1.5):
                matches.append((distance,x,y,radius,score,kind))
        if matches:
            # Stay on the closest verified button rather than jumping to a
            # nearby brighter/high-scoring PULL or CURSE.
            _,x,y,radius,score,kind=min(matches,key=lambda item:item[0])
            allowed = np.zeros(frame.shape[:2], np.float32)
            cv2.circle(allowed, (x,y), 3, 5, -1)
            return (left+x,top+y), allowed, left, top, dict(radius=radius,score=score,captured_at=captured_at,kind=kind)
        return None if choice in ('crystal','dream') else original_safe(capture, mouse, target)

    menu._original_detect = detect_all
    base._safe_green_area = safe_area
