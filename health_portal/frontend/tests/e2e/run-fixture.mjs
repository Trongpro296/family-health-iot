import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const python = fileURLToPath(new URL('../../../../iot_lab/.venv-home/Scripts/python.exe', import.meta.url));
const fixture = fileURLToPath(new URL('./fixture_r16.py', import.meta.url));
const result = spawnSync(python, ['-B', fixture], { stdio: 'inherit' });
if (result.error) console.error(result.error.message);
process.exitCode = result.status ?? 1;
