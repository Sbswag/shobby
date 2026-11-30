import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '..');

function run(command, extraEnv = {}) {
  execSync(command, {
    cwd: rootDir,
    stdio: 'inherit',
    env: { ...process.env, ...extraEnv },
  });
}

function ensureInstall(appDir) {
  const nodeModules = path.join(rootDir, appDir, 'node_modules');
  if (!fs.existsSync(nodeModules)) {
    run(`npm --prefix ${appDir} ci --no-audit --no-fund`);
  }
}

ensureInstall('frontend');
ensureInstall('admin');

run('npm --prefix frontend run build');
run('npm --prefix admin run build', { VITE_BASE_PATH: '/admin/' });

const outDir = path.join(rootDir, 'dist');
fs.rmSync(outDir, { recursive: true, force: true });
fs.cpSync(path.join(rootDir, 'frontend', 'dist'), outDir, { recursive: true });
fs.cpSync(path.join(rootDir, 'admin', 'dist'), path.join(outDir, 'admin'), { recursive: true });

console.log('Combined frontend and admin production build into dist/');
