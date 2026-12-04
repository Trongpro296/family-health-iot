import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../../../../', import.meta.url));
const python = fileURLToPath(new URL('../../../../iot_lab/.venv-home/Scripts/python.exe', import.meta.url));
const script = fileURLToPath(new URL('./run_api.py', import.meta.url));
console.log('R16: HTTP API E2E on ephemeral loopback + RAM. Browser acceptance is separate; see tests/e2e/README.md.');
const result = spawnSync(python, ['-B', script], { cwd: root, stdio: 'inherit' });
if (result.error) console.error(result.error.message);
process.exitCode = result.status ?? 1;
