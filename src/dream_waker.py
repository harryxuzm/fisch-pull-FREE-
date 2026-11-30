"""Great Dream Waker: click verified PULL! and green CURSE! buttons."""
import base64
import cv2
import numpy as np

TEXT_BITS = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOAAAAAAAAAB4H+BweHAHAHgf+HB4cAcAOB/4cHhwBwA4HHxweHAHADgcPHB4cAcAOBw8cHhwBwAwHDxweHAHADAcOHB4cAcAMB/4cHhwBwAwH/BweHAHADAf4HB4cAcAABwAcHhwBwAAHAB4cHAHADAcAH3wcAcAeBwAP/B/x/x4HAA/4H/H/HgcAA/Af8f8MAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
TEXT = np.unpackbits(np.frombuffer(base64.b64decode(TEXT_BITS), np.uint8)).reshape(28,64) > 0


CURSE_BITS = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAYIYAAAQwAHxhz+D4fjAA/mHP8fz+MADkYc45iOAwAcBhzjuA4DABgGHOO4DgMAGAYc5x4P4wAYBhz/D4/jABgGHP4Hx8MAGAYc7gHOAAAcBhzmAM4AABwHGOcQxgMAD+P44z/P44AH4/Djn4/zgAPA4OOPB+MAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
CURSE_TEXT = np.unpackbits(np.frombuffer(base64.b64decode(CURSE_BITS), np.uint8)).reshape(28,64) > 0

class DreamDetection(tuple):
    """Keep the existing four-value detector interface, with target-kind metadata."""
    def __new__(cls, match, kind):
        result=super().__new__(cls,match)
        result.kind=kind
        return result


def curse_text(frame):
    hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv,(45,0,171),(95,154,255))>0


def white_text(frame):
    hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv,(0,0,141),(179,64,255))>0


def _detect_style(frame, curse=False, hsv=None):
    if hsv is None:
        hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    if curse:
        rim=cv2.inRange(hsv,(45,70,50),(85,255,255))
        words_mask=cv2.inRange(hsv,(45,0,171),(95,154,255))
    else:
        rim=cv2.bitwise_or(cv2.inRange(hsv,(0,0,55),(179,64,255)),
                           cv2.inRange(hsv,(85,65,130),(115,255,255)))
        words_mask=cv2.inRange(hsv,(0,0,141),(179,64,255))
    text_mask=curse_text if curse else white_text
    reference=CURSE_TEXT if curse else TEXT
    text_width=.80 if curse else .72
    contours=cv2.findContours(rim,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]
    candidates=[]
    for contour in contours:
        x,y,w,h=cv2.boundingRect(contour)
        if min(w,h)<26 or max(w,h)>400 or not .85 < w/h < 1.18:
            continue
        (cx,cy),radius=cv2.minEnclosingCircle(contour)
        if cv2.contourArea(contour)/max(1,np.pi*radius**2)>=.84:
            candidates.append((cx,cy,radius))
    # Text-seeded candidates survive a glow ring crossing the button outline.
    words=cv2.morphologyEx(words_mask,
                           cv2.MORPH_CLOSE,np.ones((3,13),np.uint8))
    for contour in cv2.findContours(words,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
        x,y,w,h=cv2.boundingRect(contour)
        if 18<=w<=280 and 6<=h<=70 and 2.2<w/h<5.5:
            for scale in (.95,1.,1.05,1.10):
                candidates.append((x+(w-1)/2,y+(h-1)/2,w/(1.6 if curse else 1.4)*scale))
    matches=[]
    for cx,cy,radius in candidates:
        angles=np.linspace(0,2*np.pi,96,endpoint=False)
        samples=[]
        for fraction in (.90,.95,1.,1.05,1.10):
            xx=np.clip(np.rint(cx+radius*fraction*np.cos(angles)).astype(int),0,frame.shape[1]-1)
            yy=np.clip(np.rint(cy+radius*fraction*np.sin(angles)).astype(int),0,frame.shape[0]-1)
            samples.append(rim[yy,xx]>0)
        if np.mean(np.any(samples,axis=0))<.85:
            continue
        # A filled blue success flash or a plain glow is not a live button.
        x0,x1=max(0,int(cx-radius)),min(frame.shape[1],int(cx+radius)+1)
        y0,y1=max(0,int(cy-radius)),min(frame.shape[0],int(cy+radius)+1)
        yy,xx=np.ogrid[y0:y1,x0:x1]
        inner=(xx-cx)**2+(yy-cy)**2<(radius*.70)**2
        if np.count_nonzero((hsv[y0:y1,x0:x1,2]<150)&inner)/max(1,np.count_nonzero(inner))<.65:
            continue
        best=0.
        for scale in (.90,.95,1.,1.05,1.10):
            rr=radius*scale
            left,right=round(cx-rr*text_width),round(cx+rr*text_width)
            top,bottom=round(cy-rr*.27),round(cy+rr*.27)
            if left<0 or top<0 or right>frame.shape[1] or bottom>frame.shape[0]:
                continue
            sample=text_mask(cv2.resize(frame[top:bottom,left:right],(64,28)))
            padded=np.pad(sample,1)
            for dy in range(3):
                for dx in range(3):
                    ink=padded[dy:dy+28,dx:dx+64]
                    score=2*np.count_nonzero(ink&reference)/max(1,np.count_nonzero(ink)+np.count_nonzero(reference))
                    best=max(best,float(score))
        if best>=.76:
            matches.append((round(cx),round(cy),radius,best))
    unique=[]
    for item in sorted(matches,key=lambda item:item[3],reverse=True):
        if not any((item[0]-old[0])**2+(item[1]-old[1])**2<(.5*min(item[2],old[2]))**2 for old in unique):
            unique.append(item)
    return unique


def detect_dream(frame):
    # Only Dream Waker enables CURSE recognition. Both paths require a matching
    # circular rim, dark fill, and lettering, and share final click validation.
    hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    pulls=[DreamDetection(match,'pull') for match in _detect_style(frame,hsv=hsv)]
    curses=[DreamDetection(match,'curse') for match in _detect_style(frame,curse=True,hsv=hsv)]
    return sorted(pulls+curses,key=lambda item:item[3],reverse=True)
