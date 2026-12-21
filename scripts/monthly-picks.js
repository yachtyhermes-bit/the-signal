// Monthly Stock Picks section builder (moved out of build.js to keep the build script small).
const fs = require('fs');
const path = require('path');

function escapeHtml(str) {
  return (str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function escapeAttr(str) {
  return (str || '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

const MONTHS_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function buildMonthlyPicks(ROOT) {
  const picksDir = path.join(ROOT, 'articles', 'monthly-picks');
  if (!fs.existsSync(picksDir)) return '';

  const files = fs.readdirSync(picksDir)
    .filter(f => f.endsWith('.json'))
    .sort()
    .reverse();

  if (files.length === 0) return '';

  const latest = JSON.parse(fs.readFileSync(path.join(picksDir, files[0]), 'utf8'));

  if (!latest.youtubeEmbed) return '';

  const monthDisplay = MONTHS_SHORT[latest.month - 1] + ' ' + latest.year;

  return `
    <section class="monthly-picks-section">
      <div class="monthly-picks-bg"></div>
      <div class="monthly-picks-inner">
        <div class="monthly-picks-header">
          <div class="monthly-picks-badge">
            <span class="monthly-picks-badge-dot"></span>
            Monthly Picks
          </div>
          <h2 class="monthly-picks-title">Our <span class="monthly-picks-gradient">Top Picks</span> for <span class="monthly-picks-month">${monthDisplay}</span></h2>
          <p class="monthly-picks-desc">${escapeHtml(latest.description || 'This month we\'re bullish on AI infrastructure, defense contracts, and space expansion. Here are our 6 top stock picks for July 2025.')}</p>
        </div>
        <div class="monthly-picks-video-full">
          <div class="monthly-picks-video-wrapper">
            <iframe src="${latest.youtubeEmbed}" title="${escapeAttr(latest.youtubeTitle || latest.title)}"
              frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen loading="lazy"></iframe>
          </div>
          <div class="monthly-picks-video-caption">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
            Watch the full breakdown
          </div>
        </div>
      </div>
    </section>`;
}

module.exports = { buildMonthlyPicks };
