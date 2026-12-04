"""Compile the actual sketch FIFO functions against a timed MAX30102 fake.

Unlike Controller parity tests, these tests execute beginCapture/acceptPair/
drainFifo from the sketch, including slow flash-transition and stuck FIFO paths.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class HomeAcquisitionRuntimeTests(unittest.TestCase):
    def test_actual_sketch_sampling_and_recovery(self):
        source = (ROOT / 'firmware/HealthRawDirect/HealthRawDirect.ino').read_text(encoding='utf-8')
        functions = source[source.index('bool readRegister('):source.index('bool acquireSession()')]
        fixture = (Path(__file__).parent / 'cpp/home_acquisition_runtime.cpp').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as directory:
            cpp = Path(directory) / 'runtime.cpp'
            exe = Path(directory) / 'runtime.exe'
            cpp.write_text(fixture.replace('// INSERT_ACTUAL_SKETCH_FUNCTIONS', functions), encoding='utf-8')
            build = subprocess.run(['c++', '-std=c++17', '-Wall', '-Wextra', '-Werror',
                                    '-I', str(ROOT / 'firmware/HealthRawDirect'), str(cpp), '-o', str(exe)],
                                   capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
            run = subprocess.run([str(exe)], capture_output=True, text=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn('PASS: 1500 contiguous pairs, slow transition, bounded recovery, commit failure', run.stdout)
