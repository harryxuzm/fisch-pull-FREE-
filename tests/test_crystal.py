from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from crystal_crasher import detect_crystal, install

FIXTURES = Path(__file__).parent/'fixtures'/'crystal'


class CrystalTests(unittest.TestCase):
    def test_recorded_buttons_centered_once(self):
        for path in sorted(FIXTURES.glob('pull_*.png')):
            with self.subTest(path=path.name):
                frame = cv2.imread(str(path))
                found = detect_crystal(frame)
                self.assertEqual(len(found), 1)
                x,y,r,score = found[0]
                self.assertLessEqual(abs(x-105), 3)
                self.assertLessEqual(abs(y-105), 3)
                for scale in (.6, 1.4):
                    resized = cv2.resize(frame,None,fx=scale,fy=scale)
                    self.assertEqual(len(detect_crystal(resized)),1)

    def test_numbered_buttons_from_bug_clip(self):
        paths=sorted(FIXTURES.glob('counted_*.png'))
        self.assertEqual(len(paths),4)
        for path in paths:
            with self.subTest(path=path.name):
                frame=cv2.imread(str(path))
                for scale in (.6,1.,1.4):
                    results=detect_crystal(cv2.resize(frame,None,fx=scale,fy=scale))
                    self.assertEqual(len(results),1)
                    x,y,_,_=results[0]
                    self.assertLessEqual(abs(x-105*scale),3)
                    self.assertLessEqual(abs(y-105*scale),3)
        self.assertEqual(detect_crystal(cv2.imread(str(FIXTURES/'red_failure.png'))),[])

    def test_rejects_gray_green_and_unlabelled_gold(self):
        frame = cv2.imread(str(FIXTURES/'pull_0.png'))
        gray = cv2.cvtColor(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
        self.assertEqual(detect_crystal(gray), [])
        self.assertEqual(detect_crystal(np.full_like(frame,(76,104,40))), [])
        plain = np.zeros_like(frame)
        cv2.circle(plain,(105,105),74,(100,220,255),6)
        self.assertEqual(detect_crystal(plain), [])
        cv2.putText(plain,'MAX!',(60,115),cv2.FONT_HERSHEY_SIMPLEX,1,(100,220,255),2)
        self.assertEqual(detect_crystal(plain), [])

    def test_fresh_validation_and_green_fallback(self):
        calls=[]
        sentinel=[(10,20,15,.9)]
        base=SimpleNamespace(_safe_green_area=lambda *args:calls.append('green') or 'green')
        menu=SimpleNamespace(_original_detect=lambda frame:sentinel.copy())
        install(base,menu);install(base,menu)
        frame=cv2.imread(str(FIXTURES/'pull_0.png'))
        self.assertIn(sentinel[0],menu._original_detect(frame))
        class Capture:
            def grab(self,region):return frame
        mouse=SimpleNamespace(api=SimpleNamespace(GetSystemMetrics=lambda i:{76:0,77:0,78:211,79:211}[i]))
        target=dict(x=105,y=105,r=75)
        result=base._safe_green_area(Capture(),mouse,target)
        self.assertLessEqual(abs(result[0][0]-105),3)
        self.assertEqual(calls,[])
        frame[:]=0
        self.assertEqual(base._safe_green_area(Capture(),mouse,target),'green')
        self.assertEqual(calls,['green'])
