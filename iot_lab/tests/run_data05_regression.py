"""Current baseline + DATA-01..05 + window-v2; no real DB/broker/device.

The old adaptive-firmware integration tests target the workflow explicitly
restored to baseline by the user. They are kept on disk, not claimed as passing.
Streamlit AppTest needs localhost sockets (run outside a network-blocked sandbox).
"""
from pathlib import Path
import sys,unittest

if __name__=='__main__':
    directory=Path(__file__).resolve().parent
    sys.path.insert(0,str(directory.parent))
    modules=sorted(p.name for p in directory.glob('test_*.py') if p.name!='test_adaptive_ppg.py')
    suite=unittest.TestSuite(unittest.defaultTestLoader.discover(str(directory),pattern=name) for name in modules)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
