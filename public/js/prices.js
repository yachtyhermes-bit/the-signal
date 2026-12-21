// Live price updater for The Signal
//
// Feed: /api/prices/ — which serves the same data/prices.json snapshot the pages
// were rendered from (see api/prices.mjs). Numbers are refreshed from that single
// snapshot and the "Prices as of ..." labels are set from the snapshot's quote
// time (marketTime), never from the browser clock.
(function() {
  'use strict';

  var INTERVAL = 300000; // 5 minutes

  function formatNum(n) {
    if (n == null || isNaN(n)) return '---';
    return n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function formatAsOf(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    if (isNaN(d.getTime())) return '';
    try {
      var p = new Intl.DateTimeFormat('en-US', {
        timeZone: 'America/New_York',
        year: 'numeric', month: 'short', day: 'numeric',
        hour: 'numeric', minute: '2-digit', hour12: true
      }).formatToParts(d).reduce(function(acc, x) { acc[x.type] = x.value; return acc; }, {});
      return p.month + ' ' + p.day + ', ' + p.year + ', ' + p.hour + ':' + p.minute + ' ' + p.dayPeriod + ' ET';
    } catch (e) {
      return '';
    }
  }

  // Direction classes differ per component (homepage = up/down, stocks = positive/negative).
  // Set both so one renderer works everywhere.
  function setDirection(el, isUp) {
    var cls = el.className.replace(/positive|negative|up|down/g, '').replace(/\s+/g, ' ').trim();
    el.className = (cls + (isUp ? ' positive up' : ' negative down')).trim();
  }

  function updateTickerTape(prices) {
    var items = document.querySelectorAll('.ticker-item');
    if (!items.length) return;

    for (var i = 0; i < items.length; i++) {
      var el = items[i];
      var symEl = el.querySelector('.ticker-sym');
      var prcEl = el.querySelector('.ticker-prc');
      var chgEl = el.querySelector('.ticker-chg');
      if (!symEl || !prcEl || !chgEl) continue;

      var sym = symEl.textContent.trim();
      var p = prices[sym];
      if (!p || p.price == null) continue;

      prcEl.textContent = '$' + formatNum(p.price);
      if (p.changePercent != null) {
        chgEl.textContent = (p.changePercent >= 0 ? '+' : '') + p.changePercent.toFixed(2) + '%';
        chgEl.className = 'ticker-chg ' + (p.changePercent >= 0 ? 'up' : 'down');
      }
    }
  }

  // Update stock cards + trending rows (data-price / data-change attributes)
  function updateCardPrices(prices) {
    document.querySelectorAll('[data-price]').forEach(function(el) {
      var sym = el.getAttribute('data-price');
      var p = prices[sym];
      if (p && p.price != null) el.textContent = '$' + formatNum(p.price);
    });
    document.querySelectorAll('[data-change]').forEach(function(el) {
      var sym = el.getAttribute('data-change');
      var p = prices[sym];
      if (p && p.changePercent != null) {
        el.textContent = (p.changePercent >= 0 ? '+' : '') + p.changePercent.toFixed(2) + '%';
        setDirection(el, p.changePercent >= 0);
      }
    });
  }

  // Update "The Numbers That Matter" stats tables on article pages
  // (cells marked data-live-ticker + data-live-field, e.g. data-live-field="price")
  function updateStatsTables(prices) {
    document.querySelectorAll('.stats-table [data-live-ticker], .stats-card [data-live-ticker]').forEach(function(cell) {
      var sym = cell.getAttribute('data-live-ticker');
      var field = cell.getAttribute('data-live-field') || 'price';
      var p = prices[sym];
      if (!p) return;

      if (field === 'price' && p.price != null) {
        cell.textContent = '$' + formatNum(p.price);
        if (p.changePercent != null) {
          var chip = cell.querySelector('.stat-live-chip');
          if (!chip) {
            chip = document.createElement('span');
            cell.appendChild(chip);
          }
          chip.className = 'stat-live-chip ' + (p.changePercent >= 0 ? 'up' : 'down');
          chip.textContent = (p.changePercent >= 0 ? '+' : '') + p.changePercent.toFixed(2) + '%';
        }
      } else if (field === 'changePercent' && p.changePercent != null) {
        cell.textContent = (p.changePercent >= 0 ? '+' : '') + p.changePercent.toFixed(2) + '%';
        cell.classList.remove('positive', 'negative');
        cell.classList.add(p.changePercent >= 0 ? 'positive' : 'negative');
      }
    });
  }

  // "Prices as of Dec 18, 2026, 4:00 PM ET" — driven by the snapshot quote time.
  function updateAsOf(lastUpdated) {
    var label = formatAsOf(lastUpdated);
    if (!label) return;
    document.querySelectorAll('[data-price-asof]').forEach(function(el) {
      var pfx = el.getAttribute('data-price-asof-prefix');
      var prefix = pfx === null ? 'Prices as of ' : pfx;
      el.textContent = prefix + label;
    });
  }

  async function fetchPrices() {
    try {
      var res = await fetch('/api/prices/', { cache: 'no-store' });
      if (!res.ok) return null;
      var data = await res.json();
      return data;
    } catch (e) {
      console.warn('Price fetch failed:', e);
      return null;
    }
  }

  async function refresh() {
    var data = await fetchPrices();
    if (!data) return;
    var prices = data.prices || data;
    updateTickerTape(prices);
    updateCardPrices(prices);
    updateStatsTables(prices);
    if (data.lastUpdated) updateAsOf(data.lastUpdated);
  }

  // Initial fetch after page loads
  if (document.readyState === 'complete') {
    refresh();
  } else {
    window.addEventListener('load', refresh);
  }

  // Then every 5 minutes
  setInterval(refresh, INTERVAL);
})();
