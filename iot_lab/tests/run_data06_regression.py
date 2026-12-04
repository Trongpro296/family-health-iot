"""Current baseline + DATA-01..06; AppTest requires localhost sockets."""
from pathlib import Path
import runpy

if __name__=='__main__':
    runpy.run_path(str(Path(__file__).with_name('run_data05_regression.py')),run_name='__main__')
