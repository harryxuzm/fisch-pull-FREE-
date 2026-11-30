from pathlib import Path
import sys
import unittest
import cv2
import numpy as np
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from dream_waker import detect_dream
from crystal_crasher import detect_crystal, install
from harpoon_presets import PRESETS

FIXTURES=Path(__file__).parent/'fixtures/dream'


class DreamTests(unittest.TestCase):
    def test_recorded_dream_buttons_once_at_center(self):
        paths=sorted(FIXTURES.glob('pull_*.png'))
        self.assertEqual(len(paths),9)
        for path in paths:
            frame=cv2.imread(str(path))
            for scale in (.6,1.,1.4):
                with self.subTest(path=path.name,scale=scale):
                    found=detect_dream(cv2.resize(frame,None,fx=scale,fy=scale))
                    self.assertEqual(len(found),1)
                    self.assertLessEqual(abs(found[0][0]-105*scale),3)
                    self.assertLessEqual(abs(found[0][1]-105*scale),3)

    def test_moving_buttons_from_consistency_report(self):
        paths=sorted(FIXTURES.glob('moving_*.png'))
        self.assertEqual(len(paths),5)
        for path in paths:
            with self.subTest(path=path.name):
                matches=detect_dream(cv2.imread(str(path)))
                self.assertEqual(len(matches),1)
                self.assertLessEqual(abs(matches[0][0]-105),3)
                self.assertLessEqual(abs(matches[0][1]-105),3)

    def test_hits_curse_at_center_once(self):
        frame=cv2.imread(str(FIXTURES/'curse.png'))
        for scale in (.6,1.,1.4):
            matches=detect_dream(cv2.resize(frame,None,fx=scale,fy=scale))
            self.assertEqual(len(matches),1)
            self.assertLessEqual(abs(matches[0][0]-105*scale),3)
            self.assertLessEqual(abs(matches[0][1]-105*scale),3)
        pull=cv2.imread(str(FIXTURES/'pull_0.png'))
        self.assertEqual(len(detect_dream(np.concatenate([frame,pull],axis=1))),2)

    def test_rejects_blank_rim_and_success_flash(self):
        frame=np.zeros((211,211,3),np.uint8)
        cv2.circle(frame,(105,105),74,(180,180,180),6)
        self.assertEqual(detect_dream(frame),[])
        green=np.zeros_like(frame)
        cv2.circle(green,(105,105),74,(90,240,80),6)
        self.assertEqual(detect_dream(green),[])
        self.assertEqual(detect_dream(np.full_like(frame,(60,140,60))),[])
        cv2.circle(frame,(105,105),68,(255,220,90),-1)
        self.assertEqual(detect_dream(frame),[])

    def test_preset_specific_final_validation(self):
        self.assertEqual(next(p for p in PRESETS if p.key=='great_dream_waker').detector,'dream')
        frame=cv2.imread(str(FIXTURES/'pull_0.png'))
        calls=[]
        base=SimpleNamespace(_safe_green_area=lambda *args:calls.append('green'))
        menu=SimpleNamespace(_original_detect=lambda frame:[])
        choice=['dream']
        install(base,menu,lambda:choice[0])
        self.assertEqual(len(menu._original_detect(frame)),1)
        class Capture:
            def grab(self,region):return frame
        mouse=SimpleNamespace(api=SimpleNamespace(GetSystemMetrics=lambda i:{76:0,77:0,78:211,79:211}[i]))
        self.assertIsNotNone(base._safe_green_area(Capture(),mouse,dict(x=105,y=105,r=70)))
        frame[:]=cv2.imread(str(FIXTURES/'curse.png'))
        self.assertEqual(len(menu._original_detect(frame)),1)
        self.assertIsNotNone(base._safe_green_area(Capture(),mouse,dict(x=105,y=105,r=74)))
        choice[0]='crystal'
        self.assertEqual(menu._original_detect(frame),[])
        self.assertIsNone(base._safe_green_area(Capture(),mouse,dict(x=105,y=105,r=70)))
        self.assertEqual(calls,[])
