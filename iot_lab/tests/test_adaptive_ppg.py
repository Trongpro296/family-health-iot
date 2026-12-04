import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'iot_lab'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_ppg_reference import pulses
from test_firmware_contract import packet
from adaptive_ppg import estimate_adaptive
from model import validate
from frames import frames
from physiology import analyze


class AdaptiveTests(unittest.TestCase):
    def test_known_rates_and_raw_preserved(self):
        for fs,bpm in ((50,40),(100,80),(200,120),(100,150)):
            with self.subTest(fs=fs,bpm=bpm):
                raw,info=pulses(bpm,fs)
                raw['t']=raw['index']/fs
                before=raw.copy(deep=True)
                result=estimate_adaptive(raw,info)
                self.assertTrue(result['bpm_valid'],result)
                self.assertTrue(result['spo2_valid'],result)
                self.assertAlmostEqual(result['bpm'],bpm,delta=3)
                self.assertEqual(result['quality']['consistent_windows'],2)
                self.assertIsNone(result['clinical_level'])
                self.assertEqual(result['calibration_status'],'unvalidated')
                self.assertTrue(raw.equals(before))

    def test_pulse_independent_of_bad_red(self):
        raw,info=pulses();raw['t']=raw['index']/100;raw['red']=70000
        result=estimate_adaptive(raw,info)
        self.assertTrue(result['bpm_valid'])
        self.assertFalse(result['spo2_valid'])
        self.assertIsNone(result['spo2'])

    def test_short_bad_section_can_be_excluded_without_editing_raw(self):
        raw,info=pulses();raw['t']=raw['index']/100
        raw.loc[:99,'ir']=262143
        before=raw.copy(deep=True)
        result=estimate_adaptive(raw,info)
        self.assertTrue(result['bpm_valid'],result)
        self.assertGreaterEqual(result['selected_window']['start_seconds'],1)
        self.assertTrue(raw.equals(before))

    def test_clipped_noise_gaps_incomplete_and_one_window_rejected(self):
        raw,info=pulses();raw['t']=raw['index']/100
        cases=[(raw,{**info,'complete':False}),(raw.drop(index=500),info),(raw.iloc[:1000],info)]
        for value in (262143,0,np.nan,np.inf,80000):
            bad=raw.copy();bad['ir']=value;cases.append((bad,info))
        bad=raw.copy();bad['ir']=80000+np.random.default_rng(100).normal(0,1000,len(bad));cases.append((bad,info))
        for bad,meta in cases:
            result=estimate_adaptive(bad,meta)
            self.assertFalse(result['bpm_valid'],result)
            self.assertIsNone(result['spo2'])

    def test_two_channels_disagree_rejected(self):
        raw,info=pulses(80);other,_=pulses(120)
        raw['red']=other['red'];raw['t']=raw['index']/100
        self.assertFalse(estimate_adaptive(raw,info)['bpm_valid'])

    def test_new_protocol_survives_validator_frames_and_analyzer(self):
        raw,_=pulses();records=[]
        for batch in range(1,31):
            p=packet(batch);start=(batch-1)*50
            p.update(analysis_mode='adaptive-window-v1',led_red=60,led_ir=52,
                     ir=raw['ir'].iloc[start:start+50].astype(int).tolist(),
                     red=raw['red'].iloc[start:start+50].astype(int).tolist())
            record=validate(json.dumps(p),'iot/esp32-01/raw')
            replay=validate(json.dumps(p),'iot/esp32-01/raw')
            self.assertEqual(record['digest'],replay['digest'])
            records.append(record)
        samples,temps,info=frames(records)
        self.assertEqual(info['analysis_mode'],'adaptive-window-v1')
        result=analyze(samples,temps,info)
        self.assertEqual(result['version'],'adaptive-window-v1')
        self.assertTrue(result['bpm_valid'])
        changed=copy.deepcopy(records);changed[2]['data']['led_ir']=48
        self.assertFalse(frames(changed)[2]['complete'])
        changed=copy.deepcopy(records);del changed[2]['data']['analysis_mode']
        self.assertFalse(frames(changed)[2]['complete'])

    def test_invalid_mode_and_drive_rejected(self):
        for key,value in (('analysis_mode','unknown'),('led_ir',0),('led_red',101)):
            p=packet(1);p.update(analysis_mode='adaptive-window-v1',led_ir=60,led_red=60)
            p[key]=value
            with self.assertRaises(ValueError): validate(json.dumps(p),'iot/esp32-01/raw')

    def test_disagreeing_adjacent_windows_do_not_produce_pulse(self):
        raw,info=pulses();raw['t']=raw['index']/100
        outputs=[]
        for bpm in (80,120,80,120,80,120):
            outputs.append({'technical_accepted':True,'bpm_candidate':bpm,'reasons':[],
                            'channels':{'ir':{'accepted':True},'red':{'accepted':False}}})
        with patch('adaptive_ppg.compare_reference',side_effect=outputs):
            result=estimate_adaptive(raw,info)
        self.assertFalse(result['bpm_valid'])
        self.assertIsNone(result['spo2'])

    def test_adaptive_ui_with_only_pulse_keeps_result_visible(self):
        import mongomock
        import streamlit as st
        from streamlit.testing.v1 import AppTest
        import storage
        raw,_=pulses();store=storage.MongoStore.__new__(storage.MongoStore)
        store.client=mongomock.MongoClient(tz_aware=True);store.db=store.client.adaptive_test
        for batch in range(1,31):
            p=packet(batch);start=(batch-1)*50
            p.update(analysis_mode='adaptive-window-v1',led_red=60,led_ir=60,
                     ir=raw['ir'].iloc[start:start+50].astype(int).tolist(),red=[70000]*50)
            r=validate(json.dumps(p),'iot/esp32-01/raw')
            store.db.raw_timeseries.insert_one({**r,'batch_id':r['_id']})
        st.cache_resource.clear()
        with patch('storage.MongoStore',return_value=store):
            app=AppTest.from_file(str(ROOT/'iot_lab/web.py'),default_timeout=25).run()
            app.radio[0].set_value('MongoDB').run()
            self.assertFalse(app.exception,[e.message for e in app.exception])
            self.assertNotEqual(app.metric[0].value,'—')
            self.assertEqual(app.metric[1].value,'—')
            self.assertTrue(any('Đã có nhịp mạch' in e.value for e in app.markdown))
            self.assertTrue(any('Chế độ đo thích nghi' in e.value for e in app.caption))
        st.cache_resource.clear()

    @unittest.skipUnless(shutil.which('g++'),'native compiler required')
    def test_actual_firmware_screen_and_sliding_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary=str(Path(tmp)/'ppg_test.exe')
            subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-I',
                            str(ROOT/'firmware/HealthRawDirect'),
                            str(ROOT/'iot_lab/tests/cpp/ppg_acquisition_test.cpp'),'-o',binary],
                           check=True,capture_output=True)
            subprocess.run([binary],check=True,capture_output=True)


if __name__=='__main__': unittest.main()
