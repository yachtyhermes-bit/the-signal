#!/usr/bin/env node
// robots.txt + favicon.txt ship guard — runs early in build.js (after the frozen
// assets copy, before pages are generated).
//
// robots.txt exists twice in the repo: _backup_dist/robots.txt is what ships,
// public/robots.txt is a mirror that had gone stale (missing the
// Disallow: /account/ and /api/ lines). Treat _backup_dist as the single source:
// copy it into dist/ explicitly, re-sync the public/ mirror, and abort the build
// if the Disallow/Sitemap directives are ever absent — a deploy must not be able
// to silently drop them.
//
// Also ships public/favicon.ico → dist/favicon.ico. Pages link
// rel="icon" href="/favicon.ico" but the file only lived in public/, so every
// page 404'd on /favicon.ico.

const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const SRC = path.join(ROOT, '_backup_dist');
const DST = path.join(ROOT, 'dist');

function run() {
  const robotsSrc = path.join(SRC, 'robots.txt');
  if (!fs.existsSync(robotsSrc)) {
    console.error('  ⛔ _backup_dist/robots.txt not found — aborting (robots.txt must ship)');
    process.exit(1);
  }
  const robots = fs.readFileSync(robotsSrc, 'utf8');
  if (!/^Disallow:\s*\/account\//m.test(robots) || !/^Sitemap:/m.test(robots)) {
    console.error('  ⛔ robots.txt is missing Disallow/Sitemap lines — refusing to ship a weakened file');
    process.exit(1);
  }
  fs.mkdirSync(DST, { recursive: true });
  fs.writeFileSync(path.join(DST, 'robots.txt'), robots);
  const pubRobots = path.join(ROOT, 'public', 'robots.txt');
  if (!fs.existsSync(pubRobots) || fs.readFileSync(pubRobots, 'utf8') !== robots) {
    fs.mkdirSync(path.dirname(pubRobots), { recursive: true });
    fs.writeFileSync(pubRobots, robots);
  }
  console.log('  ✅ robots.txt → dist/ (+ public/ mirror synced, Disallow lines verified)');

  const faviconSrc = path.join(ROOT, 'public', 'favicon.ico');
  if (fs.existsSync(faviconSrc)) {
    fs.copyFileSync(faviconSrc, path.join(DST, 'favicon.ico'));
    console.log('  ✅ public/favicon.ico → dist/favicon.ico (fixes sitewide /favicon.ico 404)');
  } else {
    console.warn('  ⚠️  public/favicon.ico not found — /favicon.ico will 404');
  }
}

// Execute on require() as well as standalone (build.js does require() it).
run();

module.exports = { run };
