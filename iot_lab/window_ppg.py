"""Web-only waveform analysis. Raw and background monitoring stay unchanged.

Fixed 10s windows at 1s steps. Elgendi peaks on a narrower pulse band are
checked against autocorrelation evidence near their measured period,
not forced to agree with an unrelated global maximum or an arbitrary harmonic.
Overlapping windows are consistency checks, not independent validation.
"""
import math
import numpy as np
from scipy import signal
from physiology import _invalid, QUALITY_PROFILES
from ppg_reference import _load_reference, _check_raw, PARAMETERS

VERSION='web-window-ppg-v2'

def plot_curve(samples,fs):
    """Same display band as the detector; never bridge ADC faults or edit raw."""
    values=samples[['ir','red']].to_numpy(dtype=float)
    if len(values)<32 or fs<=7 or not np.isfinite(values).all() or not ((values>0)&(values<262143)).all():return []
    sos=signal.butter(3,[.5,3.5],btype='bandpass',fs=fs,output='sos')
    filtered=signal.sosfiltfilt(sos,signal.detrend(values,axis=0),axis=0)
    return [{'t':float(t),'ir_ac':float(x),'red_ac':float(y)} for t,(x,y) in zip(samples['t'],filtered)]

def _period_support(interior,fs,bpm,limits):
    lags=np.arange(math.ceil(fs*60/200),min(math.floor(fs*60/30),len(interior)-1)+1)
    acf=np.array([np.dot(interior[k:],interior[:-k])/
        max(np.linalg.norm(interior[k:])*np.linalg.norm(interior[:-k]),1e-12) for k in lags])
    maxima,_=signal.find_peaks(acf)
    supported=[int(i) for i in maxima if acf[i]>=limits['min_autocorrelation'] and
        abs(60*fs/lags[i]-bpm)<=max(limits['max_difference_bpm'],limits['max_difference_fraction']*bpm)]
    measured=int(np.argmin(abs(lags-fs*60/bpm)))
    details={'autocorrelation_at_peak_period':float(acf[measured]),'period_support':None,
             'autocorrelation':None,'bpm_autocorrelation':None}
    if supported:
        chosen=min(supported,key=lambda i:abs(60*fs/lags[i]-bpm))
        details.update(autocorrelation=float(acf[chosen]),bpm_autocorrelation=float(60*fs/lags[chosen]),period_support='local_maximum')
    else:
        # A broad maximum may have no discrete extremum near the rounded peak
        # period. Accept its plateau only when all +/-5% lags meet the existing
        # threshold and the measured lag is within 5% of the neighborhood maximum.
        near=abs(lags-lags[measured])<=max(1,int(round(.05*lags[measured])))
        neighborhood=acf[near]
        if len(neighborhood)>=3 and neighborhood.min()>=limits['min_autocorrelation'] and acf[measured]>=.95*neighborhood.max():
            details.update(autocorrelation=float(acf[measured]),bpm_autocorrelation=float(60*fs/lags[measured]),period_support='measured_period_plateau')
    return details

def _select_tracks(windows,channel):
    """Choose one polarity for the entire session; never switch per window."""
    tracks=[]
    for polarity in (1,-1):
        entries=[(i,c) for i,w in enumerate(windows) for c in w['channels'][channel]['candidates']
                 if c['polarity']==polarity and c['accepted']]
        if not entries:continue
        rates=[c['bpm'] for _,c in entries];median=float(np.median(rates))
        run=longest=1
        for (i,a),(j,b) in zip(entries,entries[1:]):
            run=run+1 if j==i+1 and abs(a['bpm']-b['bpm'])<=max(5,.1*(a['bpm']+b['bpm'])/2) else 1
            longest=max(longest,run)
        tracks.append({'polarity':polarity,'windows':len(entries),'consecutive':longest,
            'bpm':median,'ibi_cv':float(np.median([c['ibi_cv'] for _,c in entries])),
            'autocorrelation':float(np.median([c['autocorrelation'] for _,c in entries])),
            'consistent':max(rates)-min(rates)<=max(8,.15*median)})
    # Two weak overlapping windows can share the same noise burst. Require a
    # third consecutive window unless the track already meets strict CV/AC gates.
    eligible=[t for t in tracks if t['consecutive']>=2 and t['consistent'] and
              (t['consecutive']>=3 or (t['ibi_cv']<=.25 and t['autocorrelation']>=.5))]
    selected=None;reason='no_consistent_polarity_track'
    if len(eligible)==1:
        selected=eligible[0];reason='only_consistent_track'
    elif len(eligible)==2:
        a,b=sorted(eligible,key=lambda t:(t['ibi_cv'],-t['windows']))
        if abs(a['bpm']-b['bpm'])<=max(5,.1*(a['bpm']+b['bpm'])/2):
            selected=a;reason='tracks_agree'
        elif (a['consecutive']>=3 and a['windows']>=b['windows'] and
              a['ibi_cv']<=.65*b['ibi_cv'] and b['ibi_cv']-a['ibi_cv']>=.08 and
              a['autocorrelation']>=b['autocorrelation']-.05):
            selected=a;reason='dominant_interval_consistency'
        else:reason='ambiguous_polarity_tracks'
    for w in windows:
        data=w['channels'][channel]
        data.update(accepted=False,bpm=None,peaks=[],reason=reason)
        if selected:
            c=next((c for c in data['candidates'] if c['polarity']==selected['polarity'] and c['accepted']),None)
            if c:
                data.update({k:c[k] for k in ('bpm','peaks','ibi_cv','autocorrelation','bpm_autocorrelation')})
                data.update(accepted=True,selected_polarity=selected['polarity'])
    return {'tracks':tracks,'selected_polarity':selected['polarity'] if selected else None,'reason':reason}

def _channel(values,fs,reference,limits):
    result={'accepted':False,'bpm':None,'peaks':[],'candidates':[],'reason':None}
    reason=_check_raw(values,fs)
    if reason:
        result['reason']=reason;return result
    # Check the unfiltered signal too: bandpassing broadband noise can create
    # apparently rhythmic peaks shared by overlapping windows.
    frequencies,power=signal.welch(signal.detrend(values),fs=fs,nperseg=min(len(values),int(round(4*fs))))
    # Include pulse-shape harmonics up to 8 Hz in this raw check, even though
    # timing detection uses a narrower 0.5–3.5 Hz filter.
    pulse_power=float(power[(frequencies>=.5)&(frequencies<=8)].sum())
    noise_power=float(power[frequencies>8].sum())
    result['pulse_band_fraction']=pulse_power/max(pulse_power+noise_power,1e-12)
    if result['pulse_band_fraction']<.5:
        result['reason']='broadband_noise_dominates_raw';return result
    sos=signal.butter(3,[.5,3.5],btype='bandpass',fs=fs,output='sos')
    cleaned=signal.sosfiltfilt(sos,signal.detrend(values))
    trim=int(round(.75*fs));interior=cleaned[trim:-trim]
    if np.std(interior)<1 or np.std(interior)/np.mean(values)<.0001:
        result['reason']='weak_filtered_signal';return result
    for polarity in (1,-1):
        peaks=np.asarray(reference.ppg_findpeaks(polarity*cleaned,sampling_rate=fs,
            method='elgendi',**PARAMETERS)['PPG_Peaks'],dtype=int)
        peaks=peaks[(peaks>=trim)&(peaks<len(values)-trim)]
        candidate={'polarity':polarity,'peaks':peaks.tolist(),'accepted':False,'reasons':[]}
        if len(peaks)<5:
            candidate['reasons'].append('too_few_peaks');result['candidates'].append(candidate);continue
        intervals=np.diff(peaks)/fs;bpm=float(60/np.median(intervals))
        cv=float(np.std(intervals)/np.mean(intervals))
        candidate.update(bpm=bpm,ibi_cv=cv,peak_count=len(peaks),autocorrelation=None,bpm_autocorrelation=None)
        candidate.update(_period_support(interior,fs,bpm,limits))
        if not 30<=bpm<=200:candidate['reasons'].append('outside_rate_range')
        if cv>limits['max_ibi_cv']:candidate['reasons'].append('irregular_peak_intervals')
        if candidate['period_support'] is None:candidate['reasons'].append('no_period_support_near_peaks')
        candidate['accepted']=not candidate['reasons'];result['candidates'].append(candidate)
    accepted=[c for c in result['candidates'] if c['accepted']]
    if not accepted:
        result['reason']='no_consistent_peak_candidate';return result
    rates=[c['bpm'] for c in accepted]
    if max(rates)-min(rates)>max(5,.1*np.median(rates)):
        result['reason']='polarity_ambiguity';return result
    chosen=min(accepted,key=lambda c:(c['ibi_cv'],-c['autocorrelation']))
    result.update(accepted=True,bpm=chosen['bpm'],peaks=chosen['peaks'],
                  ibi_cv=chosen['ibi_cv'],autocorrelation=chosen['autocorrelation'],
                  bpm_autocorrelation=chosen['bpm_autocorrelation'])
    return result

def estimate_windows(samples,info,quality_profile='strict'):
    limits=QUALITY_PROFILES[quality_profile]
    result=_invalid('')
    result.update(version=VERSION,method='Elgendi / bandpass 0.5–3.5 Hz / session polarity tracks / measured period support / 10s windows',
        reasons=[],quality_profile=quality_profile,used_relaxed_quality=False,
        window_checks=[],selected_window=None,peak_details=[],reference_level=None)
    fs=float(info.get('rate',0))
    if (not info.get('complete') or not math.isfinite(fs) or not 20<=fs<=3200 or
        len(samples)<math.ceil(11*fs) or samples['segment'].nunique()!=1 or
        not np.all(np.diff(samples['index'])==1)):
        result['reasons']=['Cần ít nhất 11 giây từ một phiên đầy đủ, liên tục; không nối mẫu thiếu.'];return result
    try:reference=_load_reference()
    except (ImportError,RuntimeError):
        result['reasons']=['Chưa có NeuroKit2 đúng phiên bản để dò đỉnh theo cửa sổ.'];return result
    size=int(round(10*fs));step=max(1,int(round(fs)))
    windows=[]
    for start in range(0,len(samples)-size+1,step):
        frame=samples.iloc[start:start+size]
        ir=frame['ir'].to_numpy(dtype=float,copy=True);red=frame['red'].to_numpy(dtype=float,copy=True)
        channels={key:_channel(values,fs,reference,limits) for key,values in [('ir',ir),('red',red)]}
        w={'start_seconds':float(frame['t'].iloc[0]),'end_seconds':float(frame['t'].iloc[-1]+1/fs),
            'bpm':None,'spo2':None,'reasons':[],'channels':channels,'offset':start}
        windows.append(w)
    result['polarity_selection']={key:_select_tracks(windows,key) for key in ('ir','red')}
    for w in windows:
        frame=samples.iloc[w['offset']:w['offset']+size]
        ir=frame['ir'].to_numpy(dtype=float,copy=True);red=frame['red'].to_numpy(dtype=float,copy=True)
        a,b=w['channels']['ir'],w['channels']['red']
        if a['accepted']:
            if b['accepted'] and abs(a['bpm']-b['bpm'])>max(5,.1*a['bpm']):
                w['reasons'].append('red_ir_rate_disagreement')
            else:w['bpm']=a['bpm']
        else:w['reasons'].append('ir_peaks_rejected')
        if w['bpm'] is not None and b['accepted']:
            sos=signal.butter(3,[.5,3.5],btype='bandpass',fs=fs,output='sos');trim=int(round(.75*fs))
            x=signal.sosfiltfilt(sos,signal.detrend(ir))[trim:-trim]
            y=signal.sosfiltfilt(sos,signal.detrend(red))[trim:-trim]
            ratio=float((np.sqrt(np.mean(y*y))/np.mean(red))/(np.sqrt(np.mean(x*x))/np.mean(ir)))
            corr=float(np.corrcoef(x,y)[0,1]);spo2=float(-45.060*ratio*ratio+30.354*ratio+94.845)
            w.update(ratio=ratio,red_ir_correlation=corr)
            if corr>=limits['min_red_ir_correlation'] and .02<ratio<1.84 and 0<spo2<=100:w['spo2']=spo2
            else:w['reasons'].append('oxygen_channel_quality_rejected')
        elif w['bpm'] is not None:w['reasons'].append('red_not_accepted_for_oxygen')
    result['window_checks']=windows
    pairs=[]
    for a,b in zip(windows,windows[1:]):
        if a['bpm'] is not None and b['bpm'] is not None and abs(a['bpm']-b['bpm'])<=max(5,.1*(a['bpm']+b['bpm'])/2):
            pairs.append((a,b))
    if not pairs:
        result['reasons']=['Chưa có hai cửa sổ liên tiếp thống nhất nhịp; xem các đỉnh và lý do loại bên dưới.']
    else:
        # Conflicting locally valid rates across a session are not cherry-picked.
        rates=[(a['bpm']+b['bpm'])/2 for a,b in pairs]
        if max(rates)-min(rates)>max(8,.15*np.median(rates)):
            result['reasons']=['Các đoạn tín hiệu cho nhịp khác nhau; chưa chọn một số đại diện cho phiên.']
        else:
            pair=min(pairs,key=lambda p:sum(w['channels']['ir']['ibi_cv'] for w in p))
            result.update(bpm=float(np.mean([w['bpm'] for w in pair])),bpm_valid=True,
                selected_window={'start_seconds':pair[0]['start_seconds'],'end_seconds':pair[1]['end_seconds']},
                quality={'consistent_windows':2,'window_seconds':10,'step_seconds':1,'limits':dict(limits)})
            a,b=pair
            if a['spo2'] is not None and b['spo2'] is not None and abs(a['spo2']-b['spo2'])<=2:
                result.update(spo2=float((a['spo2']+b['spo2'])/2),spo2_valid=True)
            else:result['reasons'].append('Đã nhận được nhịp mạch; RED/IR chưa đủ nhất quán để báo SpO₂.')
            result['used_relaxed_quality']=any(w['channels']['ir']['ibi_cv']>.25 or
                w['channels']['ir']['autocorrelation']<.5 or
                abs(w['channels']['ir']['bpm_autocorrelation']-w['bpm'])>max(5,.1*w['bpm']) or
                (result['spo2_valid'] and (w['red_ir_correlation']<.8 or
                 w['channels']['red']['ibi_cv']>.25 or w['channels']['red']['autocorrelation']<.5)) for w in pair)
            result['peaks']=sorted(set(float(samples['t'].iloc[w['offset']+i]) for w in pair for i in w['channels']['ir']['peaks']))
    # Plot the same filter used for peak detection. Never filter across ADC faults.
    result['curve']=plot_curve(samples,fs)
    for w in windows:
        for channel in ('ir','red'):
            for c in w['channels'][channel]['candidates']:
                result['peak_details'].append({'start_seconds':w['start_seconds'],'channel':channel,
                    'polarity':c['polarity'],'bpm':c.get('bpm'),'ibi_cv':c.get('ibi_cv'),
                    'autocorrelation':c.get('autocorrelation'),
                    'autocorrelation_at_peak_period':c.get('autocorrelation_at_peak_period'),
                    'period_support':c.get('period_support'),'accepted':c['accepted'],
                    'reason':', '.join(c['reasons'])})
    return result

def analyze_windows(samples,temps,info,quality_profile='strict'):
    from physiology import temperature_summary
    result=estimate_windows(samples,info,quality_profile)
    result['temperature']=temperature_summary(temps)
    result['summary']=[f'Nhịp mạch ước tính {result["bpm"]:.1f} bpm.' if result['bpm_valid'] else 'Chưa xác định được nhịp mạch nhất quán.',
        f'SpO₂ ước tính {result["spo2"]:.1f}% chưa hiệu chuẩn.' if result['spo2_valid'] else 'SpO₂ chưa đủ điều kiện báo số.']
    temp=result['temperature']['object']
    if temp['value'] is not None:result['summary'].append(f'Nhiệt độ bề mặt trung vị {temp["value"]:.2f} °C; không phải thân nhiệt.')
    return result
