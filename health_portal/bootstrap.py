"""Choose the isolated An Tâm profile before any shared backend import."""
import os,sys
from pathlib import Path

def select_config():
    loaded=sys.modules.get('config')
    if loaded is not None and getattr(loaded,'CONFIG_PROFILE',None)!='antam':
        raise RuntimeError('An Tâm must run in a separate process before legacy config is imported.')
    os.environ['IOT_CONFIG_PROFILE']='antam'
    shared=str(Path(__file__).resolve().parents[1]/'iot_lab')
    if shared not in sys.path:sys.path.insert(0,shared)
