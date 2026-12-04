"""Known-rate signals and failure cases for the web-only window detector."""
import sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from window_ppg import estimate_windows,analyze_windows,_select_tracks,_period_support
from physiology import QUALITY_PROFILES
from test_ppg_reference import pulses

class WindowTests(unittest.TestCase):
    def tracks(self,positive,negative,cv_positive=.1,cv_negative=.3):
        windows=[]
        for a,b in zip(positive,negative):
            candidates=[]
            for polarity,bpm,cv in ((1,a,cv_positive),(-1,b,cv_negative)):
                if bpm is not None:candidates.append({'polarity':polarity,'bpm':bpm,'ibi_cv':cv,
                    'autocorrelation':.6,'bpm_autocorrelation':bpm,'accepted':True,'peaks':[]})
            windows.append({'channels':{'ir':{'candidates':candidates}}})
        return windows

    def test_session_polarity_prefers_clearly_more_regular_track(self):
        windows=self.tracks([82,80,79,78],[89,90,89,90],.09,.31)
        selection=_select_tracks(windows,'ir')
        self.assertEqual(selection['selected_polarity'],1)
        self.assertEqual(selection['reason'],'dominant_interval_consistency')
        self.assertTrue(all(w['channels']['ir']['selected_polarity']==1 for w in windows))

    def test_equal_evidence_different_rates_stays_ambiguous(self):
        windows=self.tracks([80]*4,[110]*4,.1,.11)
        selection=_select_tracks(windows,'ir')
        self.assertIsNone(selection['selected_polarity'])
        self.assertTrue(all(not w['channels']['ir']['accepted'] for w in windows))

    def test_polarity_does_not_switch_to_follow_local_best(self):
        windows=self.tracks([80,80,None,None],[None,None,110,110],.1,.1)
        self.assertIsNone(_select_tracks(windows,'ir')['selected_polarity'])

    def test_two_weak_overlapping_windows_are_not_enough(self):
        windows=self.tracks([80,80],[None,None],.34,.1)
        self.assertIsNone(_select_tracks(windows,'ir')['selected_polarity'])

    def test_measured_period_plateau_keeps_existing_threshold(self):
        fs=100;t=np.arange(850)/fs;wave=np.sin(2*np.pi*80/60*t)
        with patch('window_ppg.signal.find_peaks',return_value=(np.array([],dtype=int),{})):
            support=_period_support(wave,fs,80,QUALITY_PROFILES['experimental'])
            self.assertEqual(support['period_support'],'measured_period_plateau')
            self.assertGreaterEqual(support['autocorrelation'],.25)
            noise=np.random.default_rng(100).normal(0,1,len(wave))
            self.assertIsNone(_period_support(noise,fs,80,QUALITY_PROFILES['experimental'])['period_support'])

    def waveform(self,bpm=80,fs=100):
        raw,info=pulses(bpm,fs);raw['t']=raw['index']/fs;return raw,info

    def test_known_rate_polarity_and_raw_preserved(self):
        for bpm,fs in ((40,50),(80,100),(120,200),(150,100)):
            for inverted in (False,True):
                raw,info=self.waveform(bpm,fs)
                if inverted:
                    raw['ir']=160000-raw['ir'];raw['red']=140000-raw['red']
                before=raw.copy(deep=True);r=estimate_windows(raw,info,'experimental')
                self.assertTrue(r['bpm_valid'],r['reasons'])
                self.assertAlmostEqual(r['bpm'],bpm,delta=3)
                self.assertTrue(r['spo2_valid'])
                self.assertTrue(raw.equals(before));self.assertIsNone(r['reference_level'])
                self.assertTrue(r['peaks'])

    def test_red_fault_does_not_hide_ir_pulse(self):
        for fault in (70000,262143,float('nan')):
            raw,info=self.waveform();raw['red']=fault
            r=estimate_windows(raw,info,'experimental')
            self.assertTrue(r['bpm_valid'],r['reasons']);self.assertFalse(r['spo2_valid'])
            self.assertIsNone(r['spo2'])

    def test_missing_flat_clipping_noise_rejected(self):
        raw,info=self.waveform();cases=[(raw,{**info,'complete':False}),(raw.drop(index=500),info),(raw.iloc[:1000],info)]
        for value in (80000,0,262143,np.nan,np.inf):
            bad=raw.copy();bad['ir']=value;cases.append((bad,info))
        for seed in (*range(20),100,2026):
            bad=raw.copy();rng=np.random.default_rng(seed)
            bad['ir']=80000+rng.normal(0,1000,len(bad));bad['red']=70000+rng.normal(0,1000,len(bad));cases.append((bad,info))
        for bad,meta in cases:
            r=estimate_windows(bad,meta,'experimental')
            self.assertFalse(r['bpm_valid'],(meta,r['bpm'],r['window_checks']))
            self.assertIsNone(r['spo2'])

    def test_different_accepted_red_rate_rejects(self):
        raw,info=self.waveform(80);other,_=self.waveform(120);raw['red']=other['red']
        self.assertFalse(estimate_windows(raw,info,'experimental')['bpm_valid'])

    def test_short_artifact_excluded_without_editing(self):
        raw,info=self.waveform();raw.loc[:99,'ir']=262143;before=raw.copy(deep=True)
        r=estimate_windows(raw,info,'experimental')
        self.assertTrue(r['bpm_valid']);self.assertGreaterEqual(r['selected_window']['start_seconds'],1)
        self.assertTrue(raw.equals(before))

    def test_temperature_retained_without_body_correction(self):
        raw,info=self.waveform()
        r=analyze_windows(raw,pd.DataFrame({'object_temp':[34.2]*15,'ambient_temp':[28]*15}),info)
        self.assertEqual(r['temperature']['object']['value'],34.2)
        self.assertFalse(r['temperature']['body_temperature']);self.assertIsNone(r['clinical_level'])

    def test_conflicting_valid_window_clusters_are_not_cherry_picked(self):
        raw,info=self.waveform();outputs=[]
        for bpm in (80,80,80,120,120,120):
            candidate={'polarity':1,'accepted':True,'bpm':bpm,'ibi_cv':.1,'autocorrelation':.8,
                       'bpm_autocorrelation':bpm,'peaks':[],'reasons':[]}
            outputs.extend([{'accepted':True,'bpm':bpm,'ibi_cv':.1,'autocorrelation':.8,
                'bpm_autocorrelation':bpm,'peaks':[],'candidates':[candidate]},
                {'accepted':False,'bpm':None,'peaks':[],'candidates':[]}])
        with patch('window_ppg._channel',side_effect=outputs):r=estimate_windows(raw,info,'experimental')
        self.assertFalse(r['bpm_valid']);self.assertIsNone(r['selected_window'])

    def test_web_shows_pulse_only_and_candidate_diagnostics(self):
        import json,mongomock,streamlit as st,storage
        from streamlit.testing.v1 import AppTest
        from model import validate
        from test_firmware_contract import packet
        raw,info=self.waveform();store=storage.MongoStore.__new__(storage.MongoStore)
        store.client=mongomock.MongoClient(tz_aware=True);store.db=store.client.window_test
        for batch in range(1,31):
            p=packet(batch);start=(batch-1)*50
            p.update(ir=raw['ir'].iloc[start:start+50].astype(int).tolist(),red=[70000]*50)
            r=validate(json.dumps(p),'iot/esp32-01/raw')
            store.db.raw_timeseries.insert_one({**r,'batch_id':r['_id']})
        st.cache_resource.clear()
        try:
            with patch('storage.MongoStore',return_value=store):
                app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'web.py'),default_timeout=30).run()
                app.radio[0].set_value('MongoDB').run()
                self.assertFalse(app.exception,[e.message for e in app.exception])
                self.assertNotEqual(app.metric[0].value,'—');self.assertEqual(app.metric[1].value,'—')
                self.assertTrue(any('Đoạn được chọn' in e.value for e in app.caption))
                self.assertTrue(any('Kiểm tra đỉnh ứng viên' in e.label for e in app.selectbox))
                # The legacy view is available for an explicit comparison.
                next(c for c in app.checkbox if c.label=='Dò đỉnh và đối chiếu cửa sổ').uncheck().run()
                self.assertFalse(app.exception,[e.message for e in app.exception])
                self.assertEqual(app.metric[0].value,'—')
        finally:st.cache_resource.clear()

if __name__=='__main__':unittest.main()
