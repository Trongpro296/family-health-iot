"""Fixed window protocol for new adaptive acquisitions, without changing raw.

Two adjacent overlapping 10s windows must agree; these are consistency checks,
not independent measurements or clinical validation. No thresholds are relaxed.
"""
import math
import importlib.metadata
import numpy as np
from scipy import signal
from physiology import _invalid
from ppg_reference import compare_reference, REFERENCE_VERSION

VERSION = "adaptive-window-v1"
WINDOW_SECONDS = 10
STEP_SECONDS = 1


def estimate_adaptive(samples, info):
    result = _invalid("")
    result.update(version=VERSION, method="Elgendi / two adjacent 10s windows",
                  reasons=[], reference_level=None, clinical_level=None,
                  window_checks=[], selected_window=None)
    if not info.get("complete"):
        result['reasons']=["Chờ đủ phiên liên tục trước khi chọn cửa sổ đo."]
        return result
    fs=float(info.get('rate',0))
    if not math.isfinite(fs) or not 20<=fs<=3200:
        result['reasons']=["Tần số mẫu ngoài phạm vi bộ xử lý."]
        return result
    if len(samples)<math.ceil((WINDOW_SECONDS+STEP_SECONDS)*fs):
        result['reasons']=["Cần ít nhất 11 giây để đối chiếu hai cửa sổ."]
        return result
    if samples['segment'].nunique()!=1 or not np.all(np.diff(samples['index'])==1):
        result['reasons']=["Phiên có gián đoạn; không nối hoặc nội suy mẫu."]
        return result
    try:
        if importlib.metadata.version('neurokit2')!=REFERENCE_VERSION:
            raise ImportError()
    except (ImportError,importlib.metadata.PackageNotFoundError):
        result['reasons']=["Cần cài requirements.txt với NeuroKit2 đúng phiên bản để phân tích phiên mới."]
        return result
    size=int(round(WINDOW_SECONDS*fs)); step=int(round(STEP_SECONDS*fs))
    candidates=[]
    sos=signal.butter(3,[.5,5],btype='bandpass',fs=fs,output='sos')
    for start in range(0,len(samples)-size+1,step):
        window=samples.iloc[start:start+size].copy()
        reference=compare_reference(window,{'complete':True,'rate':fs})
        check={'start_seconds':float(samples['t'].iloc[start]),
               'end_seconds':float(samples['t'].iloc[start+size-1]+1/fs),
               'bpm':reference['bpm_candidate'],'spo2':None,
               'reasons':list(reference['reasons'])}
        if reference['technical_accepted']:
            channels=reference['channels']
            if channels['red']['accepted']:
                ir=window['ir'].to_numpy(dtype=float);red=window['red'].to_numpy(dtype=float)
                trim=int(round(.75*fs))
                x=signal.sosfiltfilt(sos,signal.detrend(ir))[trim:-trim]
                y=signal.sosfiltfilt(sos,signal.detrend(red))[trim:-trim]
                ratio=(np.sqrt(np.mean(y*y))/np.mean(red))/(np.sqrt(np.mean(x*x))/np.mean(ir))
                corr=float(np.corrcoef(x,y)[0,1])
                spo2=float(-45.060*ratio*ratio+30.354*ratio+94.845)
                check.update(ratio=float(ratio),red_ir_correlation=corr)
                if corr>=.8 and .02<ratio<1.84 and 0<spo2<=100:
                    check['spo2']=spo2
                else: check['reasons'].append('oxygen_ratio_or_channel_quality_rejected')
            else: check['reasons'].append('red_not_accepted_for_oxygen')
        candidates.append(check)
    result['window_checks']=candidates
    pulse_pairs=[]; oxygen_pairs=[]
    for previous,current in zip(candidates,candidates[1:]):
        a,b=previous['bpm'],current['bpm']
        if a is None or b is None or abs(a-b)>max(5,.1*(a+b)/2):
            continue
        pulse_pairs.append((previous,current))
        x,y=previous['spo2'],current['spo2']
        if x is not None and y is not None and abs(x-y)<=2:
            oxygen_pairs.append((previous,current))
    if pulse_pairs:
        selected=(oxygen_pairs or pulse_pairs)[-1]
        result.update(bpm=float(np.mean([w['bpm'] for w in selected])),bpm_valid=True,
                      selected_window={'start_seconds':selected[0]['start_seconds'],
                                       'end_seconds':selected[1]['end_seconds']})
        result['quality']={'consistent_windows':2,'window_seconds':WINDOW_SECONDS,
                           'step_seconds':STEP_SECONDS,'reference_version':REFERENCE_VERSION}
        if oxygen_pairs:
            result.update(spo2=float(np.mean([w['spo2'] for w in selected])),spo2_valid=True)
        else:
            result['reasons'].append("Đã nhận được nhịp mạch; RED/IR chưa đạt hai cửa sổ nhất quán để báo SpO₂.")
    else:
        result['reasons'].append("Chưa có hai cửa sổ liên tiếp đạt chất lượng và thống nhất nhịp; đặt lại ngón tay để đo lại.")
    # Plot only finite, nonclipped raw. Selecting a window never edits the export.
    raw=samples[['ir','red']].to_numpy(dtype=float)
    if np.isfinite(raw).all() and (raw>0).all() and (raw<262143).all():
        ac=signal.sosfiltfilt(sos,signal.detrend(raw,axis=0),axis=0)
        result['curve']=[{'t':float(t),'ir_ac':float(x),'red_ac':float(y)}
                         for t,(x,y) in zip(samples['t'],ac)]
    return result
