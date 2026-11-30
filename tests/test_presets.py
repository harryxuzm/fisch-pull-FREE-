from pathlib import Path
import json
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from harpoon_presets import PRESETS, PresetSelection, change_preset, add_preset_menu, PresetStatus, format_status, PresetPreview
from crystal_crasher import install


class PresetTests(unittest.TestCase):
    def test_status_changes_with_live_preset(self):
        with tempfile.TemporaryDirectory() as folder:
            selection=PresetSelection(Path(folder)/'preset.json')
            variable=SimpleNamespace(set=Mock())
            status=PresetStatus(variable,selection)
            status.set('Scanning for green PULL.')
            self.assertIn('Halibut Harpoon Gun',variable.set.call_args.args[0])
            selection.select('crystal_crasher')
            status.set('Scanning for green PULL.')
            text=variable.set.call_args.args[0]
            self.assertIn('Crystal Crasher',text)
            self.assertIn('gold/orange PULL!',text)
            self.assertNotIn('green',text)
            status.set('Paused: return to Roblox.')
            variable.set.assert_called_with('Paused: return to Roblox.')
            selection.select('halibut')
            status.set('Tracking green PULL.')
            self.assertIn('Halibut Harpoon Gun',variable.set.call_args.args[0])

    def test_preview_follows_preset(self):
        with tempfile.TemporaryDirectory() as folder:
            selection=PresetSelection(Path(folder)/'preset.json')
            canvas=SimpleNamespace(create_oval=Mock(),create_text=Mock())
            preview=PresetPreview(canvas,selection)
            preview.create_oval(0,0,20,20,fill='#37b982')
            self.assertEqual(canvas.create_oval.call_args.kwargs['fill'],'#37b982')
            selection.select('crystal_crasher')
            preview.create_oval(0,0,20,20,fill='#37b982')
            self.assertEqual(canvas.create_oval.call_args.kwargs['fill'],'#ffbc63')
            preview.create_text(10,10,text='PULL')
            self.assertEqual(canvas.create_text.call_args.kwargs['text'],'PULL!')
            preview.create_text(10,10,text='Waiting for PULL')
            self.assertIn('gold/orange',canvas.create_text.call_args.kwargs['text'])

    def test_saved_choice_and_invalid_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'preset.json'
            selection = PresetSelection(path)
            self.assertEqual(selection.current().key, 'halibut')
            selection.select('crystal_crasher')
            self.assertEqual(PresetSelection(path).detector(), 'crystal')
            for invalid in ('broken', '[]', '{"harpoon": "unknown"}'):
                path.write_text(invalid, encoding='utf-8')
                self.assertEqual(PresetSelection(path).detector(), 'green')
            with self.assertRaises(ValueError):
                selection.select('unknown')
            self.assertEqual(selection.detector(), 'crystal')

    def test_switch_stops_before_changing_and_save_failure_keeps_choice(self):
        with tempfile.TemporaryDirectory() as folder:
            selection = PresetSelection(Path(folder)/'preset.json')
            events=[]
            app=SimpleNamespace(stop=lambda:events.append(selection.detector()),status=SimpleNamespace(set=Mock()))
            change_preset(app,selection,'crystal_crasher')
            self.assertEqual(events,['green'])
            self.assertEqual(selection.detector(),'crystal')
            # A failed write must not silently change the active detector.
            selection.path = Path(folder)  # directory cannot be replaced with JSON
            with self.assertRaises(OSError):
                change_preset(app,selection,'halibut')
            self.assertEqual(selection.detector(),'crystal')

    def test_detector_and_final_click_validation_follow_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            selection=PresetSelection(Path(folder)/'preset.json')
            calls=[]
            green=[(10,20,15,.9)]
            base=SimpleNamespace(_safe_green_area=lambda *args:calls.append('green') or 'green')
            menu=SimpleNamespace(_original_detect=lambda frame:green.copy())
            install(base,menu,selection.detector)
            frame=cv2.imread(str(Path(__file__).parent/'fixtures/crystal/pull_0.png'))
            self.assertEqual(menu._original_detect(frame),green)
            class Capture:
                def grab(self,region):return frame
            mouse=SimpleNamespace(api=SimpleNamespace(GetSystemMetrics=lambda i:{76:0,77:0,78:211,79:211}[i]))
            target=dict(x=105,y=105,r=75)
            self.assertEqual(base._safe_green_area(Capture(),mouse,target),'green')
            selection.select('crystal_crasher')
            self.assertNotIn(green[0],menu._original_detect(frame))
            self.assertEqual(len(menu._original_detect(frame)),1)
            self.assertIsNotNone(base._safe_green_area(Capture(),mouse,target))
            frame[:]=0
            self.assertEqual(menu._original_detect(frame),[])
            self.assertIsNone(base._safe_green_area(Capture(),mouse,target))
            self.assertEqual(calls,['green'])

    def test_local_validation_stays_on_nearest_button(self):
        base=SimpleNamespace(_safe_green_area=lambda *args:None)
        menu=SimpleNamespace(_original_detect=lambda frame:[])
        install(base,menu,lambda:'crystal')
        frame=np.zeros((211,211,3),np.uint8)
        class Capture:
            def grab(self,region):return frame
        mouse=SimpleNamespace(api=SimpleNamespace(GetSystemMetrics=lambda i:{76:0,77:0,78:211,79:211}[i]))
        with patch('crystal_crasher.detect_crystal',return_value=[(125,105,60,.99),(105,105,60,.8)]):
            result=base._safe_green_area(Capture(),mouse,dict(x=105,y=105,r=60))
        self.assertEqual(result[0],(105,105))

    @unittest.skipUnless(sys.platform == 'win32', 'Native Windows menu check')
    def test_native_menu_saves_selection_and_stops(self):
        import tkinter as tk
        from tkinter import ttk
        with tempfile.TemporaryDirectory() as folder:
            root=tk.Tk();root.withdraw()
            try:
                box=ttk.Frame(root);box.pack()
                actions=ttk.Frame(box);actions.pack()
                app=SimpleNamespace(root=root,start=ttk.Button(actions),stop=Mock(),status=tk.StringVar(root))
                selection=PresetSelection(Path(folder)/'preset.json')
                add_preset_menu(app,selection)
                self.assertEqual(tuple(app.harpoon_menu['values']),tuple(p.label for p in PRESETS))
                app.harpoon_menu.set('Crystal Crasher')
                app.harpoon_menu.event_generate('<<ComboboxSelected>>')
                root.update()
                app.stop.assert_called_once()
                self.assertEqual(PresetSelection(selection.path).current().key,'crystal_crasher')
                self.assertIn('PULL! (2)', app.harpoon_description.get())
                app.status.set('Scanning for green PULL.')
                self.assertIn('Crystal Crasher', app.status.get())
                self.assertNotIn('green', app.status.get())
            finally:
                root.destroy()
