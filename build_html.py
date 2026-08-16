import json
import os
import sys
import player_gen
from transfer_pathways import PATHWAYS, DEST_CITY_POOLS, COUNTRY_TLD, COUNTRY_FEDERATION

DATA_FILE = sys.argv[1] if len(sys.argv) > 1 else "players_current.json"
players = json.load(open(DATA_FILE))
ORDER = ["name","country","league","tier","club","position","age","minutes","goals","assists",
         "progPasses","progCarries","tklInt","saves","goalsConceded","passCompletionPct",
         "sweeperActions","cleanSheets","marketValue","hasAgent","contractExpires",
         "clubContactEmail","contactRoute","federationRegistry","dateAdded","lastUpdated"]

rows_js = []
for p in players:
    vals = [p[f] for f in ORDER]
    rows_js.append(json.dumps(vals))
# Privacy: do NOT embed player records in the served HTML. The app fetches the
# dataset from the authenticated /api/players/all endpoint after sign-in, so
# view-source never exposes player data. (Set EMBED_PLAYERS=1 to embed for a
# fully-offline build.)
raw_players_js = ",\n".join(rows_js) if os.environ.get("EMBED_PLAYERS") == "1" else ""

fields_js = json.dumps(ORDER)

# Data for the "Realistic Transfer Targets" modal section: source-country city
# pools (for domestic step-up/lateral candidates), the pathway map to two
# realistic destination countries, that destination's city pool, and the
# shared club-suffix list -- all reused straight from player_gen.py /
# transfer_pathways.py so the app never drifts from the generator's data.
source_cities_js = json.dumps({c: pool[2] for c, pool in player_gen.NAME_POOLS.items()})
pathways_js = json.dumps(PATHWAYS)
dest_cities_js = json.dumps(DEST_CITY_POOLS)
club_suffix_js = json.dumps(player_gen.CLUB_SUFFIX)
country_tld_js = json.dumps(COUNTRY_TLD)
country_federation_js = json.dumps(COUNTRY_FEDERATION)

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Global Lower-Tier Scouting Prototype</title>
<style>
  :root {
    --bg: #1f1b17;
    --bg-grad-a: #171310;
    --bg-grad-b: #262019;
    --card: #262019;
    --card-alt: #2e2620;
    --border: #3d3527;
    --text: #f0e6d8;
    --muted: #a89a86;
    --navy: #c1653f;
    --navy-light: #cf7d5a;
    --accent: #6fa87a;
    --accent-light: rgba(76,175,125,0.16);
    --danger: #b8543f;
    --danger-bg: rgba(239,106,99,0.16);
    --amber: #b08a45;
    --amber-bg: rgba(224,168,79,0.16);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  header {
    background: linear-gradient(135deg, var(--bg-grad-a), var(--bg-grad-b));
    color: #fff;
    padding: 22px 28px;
    border-bottom: 1px solid var(--border);
  }
  header h1 { margin: 0 0 4px; font-size: 22px; }
  header p { margin: 0; font-size: 13px; color: #c4b7a3; }
  .header-inner { display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; max-width: 1500px; }
  .header-titles { flex: 1; min-width: 0; }

  /* Account control (top-right) */
  .header-account { position: relative; flex-shrink: 0; }
  .account-toggle {
    background: var(--navy); color: #fff; border: 1px solid var(--navy-light); border-radius: 8px;
    padding: 9px 16px; font-size: 13px; font-weight: 700; cursor: pointer; white-space: nowrap;
  }
  .account-toggle:hover { background: var(--navy-light); }
  .account-panel {
    display: none; position: absolute; top: calc(100% + 8px); right: 0; z-index: 60; width: 280px;
    background: var(--card); border: 1px solid var(--navy-light); border-radius: 10px; padding: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,.4);
  }
  .account-panel.open { display: block; }
  .account-panel .ap-title { font-size: 14px; font-weight: 700; color: var(--text); margin-bottom: 2px; }
  .account-panel .ap-title b { color: var(--navy-light); }
  .account-panel .ap-sub { font-size: 11.5px; color: var(--muted); margin-bottom: 12px; line-height: 1.4; }
  .account-panel .ap-success { font-size: 15px; font-weight: 800; color: var(--accent); margin-bottom: 4px; }
  .account-panel .field label { color: var(--text); }

  .layout {
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 18px;
    padding: 18px;
    align-items: start;
  }
  @media (max-width: 900px) {
    /* minmax(0, 1fr), not 1fr: a bare 1fr track is minmax(auto, 1fr) and so
       refuses to shrink below its content's min-content width -- the table's
       min-width:640px was inflating the whole column to ~642px on a 375px
       phone, and overflow-x:hidden then just clipped it. */
    .layout { grid-template-columns: minmax(0, 1fr); }
  }
  /* Grid/flex children must be allowed to shrink past their content, or an
     inner scroll container (.table-wrap) can't actually contain its overflow. */
  .layout > * { min-width: 0; }
  .table-wrap { min-width: 0; max-width: 100%; }

  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
  }
  .card h2 {
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: .04em;
    color: var(--muted);
    margin: 0 0 12px;
  }

  .field { margin-bottom: 14px; }
  .field label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 4px;
    color: var(--text);
  }
  .field select, .field input[type=text], .field input[type=number], .field input[type=password] {
    width: 100%;
    padding: 7px 8px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 13px;
    background: var(--card-alt);
    color: var(--text);
    box-sizing: border-box;
  }
  .field select option { background: var(--card-alt); color: var(--text); }
  .value-range { display: flex; align-items: center; gap: 6px; }
  .value-range input[type=number] { min-width: 0; }
  .value-range-sep { color: var(--muted); font-size: 13px; }
  .value-range-note { font-size: 10px; color: var(--muted); margin-top: 4px; line-height: 1.35; }
  .agent-checks label {
    display: flex; align-items: center; gap: 6px;
    font-size: 12px; font-weight: 500; margin-bottom: 6px; cursor: pointer;
    color: var(--text);
  }

  .weight-row { margin-bottom: 12px; }
  .weight-row .weight-label {
    display: flex; justify-content: space-between;
    font-size: 12px; margin-bottom: 3px;
  }
  .weight-row .weight-label span.val { color: var(--accent); font-weight: 700; }
  input[type=range] { width: 100%; accent-color: var(--navy-light); }
  .weight-total {
    font-size: 12px; margin-top: 8px; padding: 6px 8px; border-radius: 6px;
    background: var(--card-alt); text-align: center; font-weight: 600; color: var(--text);
  }
  .weight-total.off { background: var(--danger-bg); color: var(--danger); }
  .weight-total.ok { background: var(--accent-light); color: var(--accent); }

  button.reset-btn {
    width: 100%; margin-top: 6px; padding: 8px; border-radius: 6px;
    border: 1px solid var(--border); background: var(--card-alt); color: var(--text); cursor: pointer; font-size: 12px; font-weight: 600;
  }
  button.reset-btn:hover { background: #332b20; }

  .summary-bar {
    display: flex; gap: 10px; margin-bottom: 14px; flex-wrap: wrap;
  }
  .stat-chip {
    background: var(--card); border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 14px; font-size: 12px; color: var(--muted);
  }
  .stat-chip b { display: block; font-size: 18px; color: var(--navy-light); font-weight: 700; }

  /* ---- Customizable dashboard ---- */
  .dash-bar {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 10px 18px 0; flex-wrap: wrap;
  }
  .dash-bar-left { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .dash-layout-wrap { font-size: 12px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
  .dash-layout { background: var(--card-alt); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 5px 8px; font-size: 12px; }
  .dash-layout option { background: var(--card-alt); color: var(--text); }
  .dash-title { font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: var(--text); }
  .dash-hint { font-size: 11.5px; color: var(--muted); }
  .dash-bar-right { display: flex; align-items: center; gap: 8px; }
  .dash-btn {
    padding: 7px 12px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--card-alt); color: var(--text); cursor: pointer; font-size: 12px; font-weight: 600;
  }
  .dash-btn:hover { background: #332b20; }
  .dash-btn-primary { border-color: var(--navy); color: var(--navy-light); }
  .dash-btn-primary:hover { background: rgba(193,101,63,0.14); }
  body.customizing .dash-btn-primary { background: var(--navy); color: #fff; border-color: var(--navy); }
  .demo-btn { border-color: var(--amber); color: var(--amber); }
  .demo-btn:hover { background: rgba(176,138,69,0.16); }
  .demo-btn.demo-on { background: var(--danger); border-color: var(--danger); color: #fff; }

  /* ---- Auth gate ---- */
  .auth-gate {
    position: fixed; inset: 0; z-index: 200; display: none;
    align-items: center; justify-content: center; padding: 20px;
    background:
      radial-gradient(900px 500px at 70% -10%, rgba(193,101,63,0.22), transparent 60%),
      linear-gradient(180deg, #1b1712, #131009);
  }
  .auth-gate.open { display: flex; }
  body.gated { overflow: hidden; }
  .gate-card {
    width: 100%; max-width: 380px; background: var(--card);
    border: 1px solid var(--border); border-radius: 16px; padding: 26px 24px;
    box-shadow: 0 30px 80px rgba(0,0,0,0.55);
  }
  .gate-brand { display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: 800; letter-spacing: -0.01em; color: var(--text); }
  .gate-mark { width: 24px; height: 24px; border-radius: 6px; background: linear-gradient(150deg, var(--navy-light), var(--navy)); box-shadow: 0 0 0 1px rgba(207,125,90,0.4); }
  .gate-lede { color: var(--muted); font-size: 13px; margin: 8px 0 18px; }
  .gate-tabs { display: flex; gap: 6px; background: var(--card-alt); border: 1px solid var(--border); border-radius: 9px; padding: 4px; margin-bottom: 16px; }
  .gate-tab { flex: 1; padding: 8px; border: 0; background: none; color: var(--muted); font-weight: 600; font-size: 13px; border-radius: 6px; cursor: pointer; }
  .gate-tab.active { background: var(--navy); color: #fff; }
  .gate-card .field { margin-bottom: 12px; }
  .gate-tos { display: flex; align-items: flex-start; gap: 8px; font-size: 12px; color: var(--muted); margin: 4px 0 14px; cursor: pointer; line-height: 1.4; }
  .gate-tos input { width: auto; margin-top: 2px; }
  .gate-tos a { color: var(--navy-light); }
  .gate-submit { width: 100%; padding: 11px; border-radius: 9px; border: 1px solid var(--navy); background: var(--navy); color: #fff; font-weight: 700; font-size: 14px; cursor: pointer; }
  .gate-submit:hover { background: var(--navy-light); }
  .gate-status { min-height: 16px; font-size: 12px; margin-top: 10px; color: var(--muted); text-align: center; }
  .gate-status.err { color: var(--danger); }
  .gate-status.ok { color: var(--accent); }
  .gate-switch { text-align: center; font-size: 12.5px; color: var(--muted); margin-top: 14px; }
  .gate-switch a { color: var(--navy-light); font-weight: 600; }

  /* ---- TOS + tutorial overlays ---- */
  .tos-overlay, .tour-overlay {
    position: fixed; inset: 0; z-index: 260; display: none;
    align-items: center; justify-content: center; padding: 20px;
    background: rgba(10,8,6,0.72);
  }
  .tos-overlay.open, .tour-overlay.open { display: flex; }
  .tos-modal, .tour-card {
    width: 100%; max-width: 440px; background: var(--card);
    border: 1px solid var(--border); border-radius: 14px; padding: 22px;
    box-shadow: 0 30px 80px rgba(0,0,0,0.55);
  }
  .tos-modal h3 { margin: 0 0 12px; font-size: 17px; color: var(--text); }
  .tos-body { max-height: 46vh; overflow-y: auto; font-size: 12.5px; color: var(--muted); line-height: 1.55; }
  .tos-body p { margin: 0 0 10px; }
  .tos-body b { color: var(--text); }
  .tos-actions, .tour-actions { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-top: 16px; }
  .tour-step { font-family: monospace; font-size: 11px; letter-spacing: 0.14em; color: var(--navy-light); text-transform: uppercase; }
  .tour-title { margin: 8px 0 8px; font-size: 18px; color: var(--text); }
  .tour-text { margin: 0; color: var(--muted); font-size: 14px; line-height: 1.55; }
  .tour-nav { display: flex; gap: 8px; }

  /* ---- Feature bar: wedge presets + Pro / Ledger / Saved Views / Admin ---- */
  .feature-bar { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 8px 18px 0; flex-wrap: wrap; }
  .presets { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .presets .plabel { font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--faint); margin-right: 2px; }
  .chip { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 12.5px; font-weight: 600; cursor: pointer; }
  .chip:hover { border-color: var(--navy-light); }
  .chip.hero { border-color: var(--navy); color: var(--navy-light); background: rgba(193,101,63,0.10); }
  .chip.hero:hover { background: rgba(193,101,63,0.18); }
  .feature-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .pro-badge { font-size: 11px; font-weight: 800; letter-spacing: .08em; padding: 4px 9px; border-radius: 6px; background: linear-gradient(150deg, var(--amber), #caa25a); color: #201a10; }
  .feat-modal-overlay { position: fixed; inset: 0; z-index: 240; display: none; align-items: center; justify-content: center; padding: 20px; background: rgba(10,8,6,0.72); }
  .feat-modal-overlay.open { display: flex; }
  .feat-modal { width: 100%; max-width: 560px; max-height: 88vh; overflow-y: auto; background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; box-shadow: 0 30px 80px rgba(0,0,0,.55); }
  .feat-modal h3 { margin: 0 0 4px; font-size: 18px; color: var(--text); }
  .feat-modal .sub { font-size: 12.5px; color: var(--muted); margin-bottom: 16px; }
  .feat-modal .mrow { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
  .feat-close { background: none; border: none; color: var(--muted); font-size: 20px; cursor: pointer; line-height: 1; }
  .ledger-list, .views-list { display: flex; flex-direction: column; gap: 8px; margin-top: 12px; }
  .ledger-row, .view-row { display: flex; align-items: center; gap: 10px; padding: 9px 12px; border: 1px solid var(--border); border-radius: 8px; background: var(--card-alt); font-size: 13px; }
  .ledger-row .lp { flex: 1; font-weight: 600; color: var(--text); }
  .ledger-row .luv { font-family: monospace; color: var(--accent); font-weight: 700; }
  .ledger-row select, .admin-form select { background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 5px 7px; font-size: 12px; }
  .view-row .vn { flex: 1; font-weight: 600; color: var(--text); }
  .view-row .vlink { color: var(--navy-light); font-size: 11.5px; cursor: pointer; }
  .icon-btn { background: none; border: none; color: var(--danger); cursor: pointer; font-size: 15px; }
  .stat-row { display: flex; gap: 18px; margin: 6px 0 4px; }
  .stat-row .s b { display: block; font-size: 22px; color: var(--navy-light); }
  .stat-row .s span { font-size: 11px; color: var(--muted); }
  .pricing-feats { list-style: none; padding: 0; margin: 6px 0 16px; }
  .pricing-feats li { padding: 6px 0; font-size: 13.5px; color: var(--text); }
  .pricing-feats li b { color: var(--accent); margin-right: 8px; }
  .admin-form { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 12px; margin-top: 10px; }
  .admin-form .fld { display: flex; flex-direction: column; gap: 3px; }
  .admin-form .fld.full { grid-column: 1 / -1; }
  .admin-form label { font-size: 11px; color: var(--muted); }
  .admin-form input, .admin-form select { padding: 6px 8px; border: 1px solid var(--border); border-radius: 6px; background: var(--card-alt); color: var(--text); font-size: 13px; }
  .feat-status { font-size: 12px; margin-top: 10px; min-height: 15px; color: var(--muted); }
  .feat-status.err { color: var(--danger); } .feat-status.ok { color: var(--accent); }

  /* ---- Bottom-left profile widget (Claude-style) ---- */
  .profile-widget { position: fixed; left: 14px; bottom: 14px; z-index: 150; width: 210px; }
  .profile-btn { width: 100%; display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--card); color: var(--text); cursor: pointer; text-align: left; box-shadow: 0 8px 24px rgba(0,0,0,.35); }
  .profile-btn:hover { background: var(--card-alt); }
  .profile-avatar { width: 30px; height: 30px; border-radius: 8px; flex: none; display: flex; align-items: center; justify-content: center;
    background: linear-gradient(150deg, var(--navy-light), var(--navy)); color: #1a130e; font-weight: 800; font-size: 14px; }
  .profile-meta { flex: 1; min-width: 0; display: flex; flex-direction: column; line-height: 1.25; }
  .profile-name { font-size: 13px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .profile-plan { font-size: 11px; color: var(--muted); }
  .profile-plan.pro { color: var(--amber); font-weight: 700; }
  .profile-chev { color: var(--muted); font-size: 11px; }
  .profile-menu { display: none; position: absolute; left: 0; bottom: 100%; margin-bottom: 8px; width: 100%;
    background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 6px; box-shadow: 0 12px 34px rgba(0,0,0,.5); }
  .profile-menu.open { display: block; }
  .pm-item { display: block; width: 100%; text-align: left; padding: 9px 11px; border: none; background: none;
    color: var(--text); cursor: pointer; font-size: 13px; border-radius: 7px; }
  .pm-item:hover { background: var(--card-alt); }
  .pm-item.pm-danger { color: var(--danger); }
  @media (max-width: 900px) { .profile-widget { left: 8px; bottom: 8px; width: 170px; } }

  /* ---- Settings modal ---- */
  .settings-modal { max-width: 640px; }
  /* 2FA setup: QR sits on white so authenticator apps can always read it */
  .mfa-qr-wrap {
    background: #fff; padding: 12px; border-radius: 10px; display: inline-block;
    margin: 4px 0 10px; max-width: 100%;
  }
  .mfa-qr-wrap img { display: block; width: 190px; max-width: 100%; height: auto; }
  .mfa-secret {
    display: inline-block; margin-top: 5px; padding: 6px 9px; border-radius: 6px;
    background: rgba(255,255,255,.06); border: 1px solid var(--border);
    font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 12.5px;
    letter-spacing: .06em; word-break: break-all; user-select: all;
  }
  .mfa-code-list {
    display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; margin: 10px 0 12px;
  }
  .mfa-code-list span {
    font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 13px;
    padding: 7px 9px; border-radius: 6px; background: rgba(255,255,255,.05);
    border: 1px solid var(--border); text-align: center; user-select: all;
  }
  @media (max-width: 480px) { .mfa-code-list { grid-template-columns: 1fr; } }
  .settings-body { display: grid; grid-template-columns: 150px 1fr; gap: 18px; margin-top: 8px; min-height: 260px; }
  .settings-nav { display: flex; flex-direction: column; gap: 4px; border-right: 1px solid var(--border); padding-right: 12px; }
  .sn-item { text-align: left; padding: 9px 11px; border: none; background: none; color: var(--muted); cursor: pointer; font-size: 13px; font-weight: 600; border-radius: 7px; }
  .sn-item:hover { background: var(--card-alt); color: var(--text); }
  .sn-item.active { background: var(--navy); color: #fff; }
  .settings-content h4 { margin: 0 0 14px; font-size: 15px; color: var(--text); }
  .set-row { display: flex; justify-content: space-between; padding: 9px 0; border-bottom: 1px solid var(--border-soft); font-size: 13.5px; }
  .set-row .set-k { color: var(--muted); }
  .set-row .set-v { font-weight: 600; color: var(--text); }
  .set-desc { font-size: 13px; color: var(--muted); line-height: 1.5; margin: 0 0 14px; }
  @media (max-width: 640px) { .settings-body { grid-template-columns: 1fr; } .settings-nav { flex-direction: row; flex-wrap: wrap; border-right: none; border-bottom: 1px solid var(--border); padding: 0 0 10px; } }
  .dash-add-wrap { position: relative; }
  .dash-add-menu {
    display: none; position: absolute; right: 0; top: 110%; z-index: 40; min-width: 200px;
    background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 6px;
    box-shadow: 0 10px 30px rgba(0,0,0,.4);
  }
  .dash-add-menu.open { display: block; }
  .dash-add-menu .add-item {
    display: flex; align-items: center; gap: 8px; width: 100%; text-align: left;
    padding: 8px 10px; border: none; background: none; color: var(--text); cursor: pointer;
    font-size: 12.5px; border-radius: 6px;
  }
  .dash-add-menu .add-item:hover { background: var(--card-alt); }
  .dash-add-menu .add-item .plus { color: var(--accent); font-weight: 800; }
  .dash-add-menu .add-empty { padding: 8px 10px; font-size: 12px; color: var(--muted); }

  /* customize-mode affordances on every widget */
  body.customizing [data-widget] {
    position: relative; outline: 1px dashed var(--navy);
    outline-offset: 2px; border-radius: 8px;
  }
  body.customizing [data-widget]:hover { outline-color: var(--navy-light); }
  body.customizing [data-widget].drag-over { outline: 2px solid var(--accent); outline-offset: 2px; }
  body.customizing [data-widget].dragging { opacity: .45; }
  .wgt-tools {
    position: absolute; top: -11px; right: -7px; z-index: 30;
    display: flex; gap: 4px;
  }
  /* give the top row of widgets room so their tool handles never crowd the bar above */
  body.customizing .layout { padding-top: 26px; }
  body.customizing .summary-bar { margin-top: 4px; }
  .wgt-tools button {
    width: 20px; height: 20px; line-height: 1; padding: 0; border-radius: 50%;
    border: 1px solid var(--border); background: var(--card); color: var(--text);
    cursor: pointer; font-size: 12px; display: flex; align-items: center; justify-content: center;
    box-shadow: 0 2px 6px rgba(0,0,0,.35);
  }
  .wgt-tools .wgt-drag { cursor: grab; color: var(--muted); }
  .wgt-tools .wgt-remove { color: var(--danger); font-weight: 800; }
  .wgt-tools .wgt-remove:hover { background: var(--danger-bg); }
  body:not(.customizing) .wgt-tools { display: none; }

  /* RevOps Insights panel */
  .insights { margin-bottom: 16px; }
  .insights-head {
    display: flex; align-items: center; gap: 10px; cursor: pointer; user-select: none;
    padding: 6px 2px; margin-bottom: 4px;
  }
  .insights-head h2 {
    font-size: 13px; text-transform: uppercase; letter-spacing: .05em; color: var(--text); margin: 0; font-weight: 700;
  }
  .insights-head .chev { color: var(--muted); font-size: 12px; transition: transform .15s; }
  .insights.collapsed .chev { transform: rotate(-90deg); }
  .insights-head .subtle { font-size: 11px; color: var(--muted); font-weight: 400; text-transform: none; letter-spacing: 0; }
  .insights-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;
  }
  @media (max-width: 1100px) { .insights-grid { grid-template-columns: 1fr; } }
  .insights.collapsed .insights-grid { display: none; }
  .ins-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px;
  }
  .ins-card h3 {
    font-size: 11px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 0 0 12px; font-weight: 700;
  }
  .ins-card h3 .pill-score {
    float: right; font-weight: 800; letter-spacing: 0; text-transform: none; font-size: 13px;
  }
  .grade-a { color: var(--accent); }
  .grade-b { color: var(--amber); }
  .grade-c { color: var(--danger); }

  /* Data Health */
  .health-gauge {
    display: flex; align-items: baseline; gap: 8px; margin-bottom: 12px;
  }
  .health-gauge .big { font-size: 30px; font-weight: 800; }
  .health-gauge .lbl { font-size: 11px; color: var(--muted); }
  .health-row {
    display: flex; align-items: center; gap: 8px; margin-bottom: 7px; font-size: 11.5px;
  }
  .health-row .hr-label { flex: 1; color: var(--muted); }
  .health-row .hr-track { width: 90px; height: 6px; background: var(--card-alt); border-radius: 4px; overflow: hidden; }
  .health-row .hr-fill { height: 100%; }
  .health-row .hr-val { width: 42px; text-align: right; font-weight: 700; color: var(--text); }
  .health-flag { color: var(--danger); }
  .health-ok { color: var(--accent); }

  /* Pipeline funnel */
  .funnel-stage { margin-bottom: 9px; }
  .funnel-bar-row { display: flex; align-items: center; gap: 8px; }
  .funnel-bar {
    height: 26px; border-radius: 5px; display: flex; align-items: center; padding: 0 9px;
    color: #1f1b17; font-weight: 800; font-size: 12px; min-width: 34px; transition: width .3s;
  }
  .funnel-meta { font-size: 10.5px; color: var(--muted); }
  .funnel-conv { font-size: 10px; color: var(--muted); margin: 1px 0 0 2px; }
  .f0 { background: #6f8fbf; } .f1 { background: var(--amber); } .f2 { background: var(--navy-light); } .f3 { background: var(--accent); }

  /* Routing engine */
  .route-rule {
    border: 1px solid var(--border); border-radius: 7px; padding: 8px 10px; margin-bottom: 8px; background: var(--card-alt);
  }
  .route-rule .rr-top { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
  .route-rule .rr-when { font-size: 11px; color: var(--muted); }
  .route-rule .rr-when b { color: var(--navy-light); }
  .route-rule .rr-count { font-weight: 800; color: var(--text); font-size: 13px; white-space: nowrap; }
  .route-rule .rr-then { font-size: 11.5px; color: var(--text); margin-top: 3px; }
  .route-note { font-size: 10.5px; color: var(--muted); margin-top: 4px; line-height: 1.5; }

  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  thead th {
    position: sticky; top: 0; background: var(--bg-grad-b); color: #fff;
    text-align: left; padding: 9px 8px; cursor: pointer; user-select: none;
    white-space: nowrap; border-bottom: 1px solid var(--border);
  }
  thead th:hover { background: #332b20; }
  thead th.sorted::after { content: " " attr(data-dir); font-size: 10px; }
  tbody tr { cursor: pointer; border-bottom: 1px solid var(--border); }
  tbody tr:hover { background: var(--card-alt); }
  tbody td { padding: 8px 8px; white-space: nowrap; color: var(--text); }
  tbody td.name { font-weight: 600; }

  .badge {
    display: inline-block; padding: 3px 8px; border-radius: 20px;
    font-size: 10.5px; font-weight: 700; white-space: nowrap;
  }
  .badge.hp-unrep { background: #2f6b48; color: #fff; }
  .badge.hp { background: var(--accent-light); color: var(--accent); }
  .badge.wl-unrep { background: #725322; color: #f2dcb0; }
  .badge.wl { background: var(--amber-bg); color: var(--amber); }
  .badge.none { background: transparent; color: var(--muted); }

  .uv-score { font-weight: 700; }
  .uv-pos { color: var(--accent); }
  .uv-neg { color: var(--danger); }

  .agent-tag { font-size: 11px; padding: 2px 7px; border-radius: 5px; font-weight: 600; }
  .agent-tag.no { background: var(--accent-light); color: var(--accent); }
  .agent-tag.yes { background: #332b20; color: #c4b7a3; }
  .agent-tag.unknown { background: rgba(224,168,79,0.14); color: var(--amber); }

  .table-wrap { max-height: 640px; overflow: auto; border: 1px solid var(--border); border-radius: 8px; }

  .empty-state { text-align: center; padding: 40px 20px; color: var(--muted); font-size: 13px; }

  /* Modal */
  .modal-overlay {
    display: none; position: fixed; inset: 0; background: rgba(10,7,5,.75);
    align-items: center; justify-content: center; z-index: 50; padding: 20px;
  }
  .modal-overlay.open { display: flex; }
  .modal {
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; max-width: 640px; width: 100%;
    max-height: 88vh; overflow-y: auto; padding: 24px; color: var(--text);
  }
  .modal-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px; }
  .modal-head h3 { margin: 0; font-size: 20px; color: var(--text); }
  .modal-head .sub { color: var(--muted); font-size: 13px; margin-top: 2px; }
  .modal-close { background: none; border: none; font-size: 20px; cursor: pointer; color: var(--muted); line-height: 1; }

  .pill-row { display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0 18px; }
  .pill { background: var(--card-alt); border: 1px solid var(--border); border-radius: 20px; padding: 5px 12px; font-size: 12px; font-weight: 600; color: var(--navy-light); }

  .bar-block { margin-bottom: 14px; }
  .bar-label { display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 4px; font-weight: 600; color: var(--text); }
  .bar-track { background: #332b20; border-radius: 6px; height: 10px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 6px; background: var(--navy-light); }

  .uv-explain {
    margin-top: 18px; padding: 14px; border-radius: 8px; background: var(--card-alt); font-size: 12.5px; line-height: 1.5; color: var(--text);
  }
  .uv-explain b { color: var(--navy-light); }

  .contact-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border); font-size: 12.5px;
  }
  .contact-card h4 {
    margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .contact-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 8px; }
  .contact-row .label { color: var(--muted); font-weight: 600; }
  .contact-row a { color: var(--navy-light); font-weight: 600; text-decoration: none; }
  .contact-row a:hover { text-decoration: underline; }
  .minor-warning {
    margin-top: 10px; padding: 8px 10px; border-radius: 6px; background: var(--danger-bg); color: var(--danger);
    font-weight: 700; font-size: 12px;
  }
  .verify-note {
    margin-top: 10px; font-size: 11.5px; color: var(--muted); line-height: 1.5;
  }

  .system-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--card-alt); font-size: 12.5px;
  }
  .system-card h4 {
    margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .system-badge {
    display: inline-block; padding: 5px 12px; border-radius: 20px; font-size: 13px; font-weight: 700;
    background: var(--accent-light); color: var(--accent); margin-bottom: 8px;
  }
  .system-note { line-height: 1.55; color: var(--text); }

  /* System fit breakdown */
  .fit-breakdown { margin-top: 12px; }
  .fit-breakdown h5 {
    margin: 0 0 6px; font-size: 10.5px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); font-weight: 700;
  }
  .fit-driver {
    display: flex; align-items: center; gap: 8px; margin-bottom: 5px; font-size: 11.5px;
  }
  .fit-driver .fd-label { width: 150px; flex-shrink: 0; color: var(--muted); }
  .fit-driver .fd-track {
    flex: 1; height: 7px; background: var(--card); border-radius: 4px; overflow: hidden; border: 1px solid var(--border);
  }
  .fit-driver .fd-fill { height: 100%; background: var(--navy-light); }
  .fit-driver.key .fd-fill { background: var(--accent); }
  .fit-driver .fd-val { width: 42px; text-align: right; font-weight: 700; color: var(--text); flex-shrink: 0; }
  .fit-driver.key .fd-label { color: var(--accent); font-weight: 700; }

  /* Market value chart */
  .market-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--card-alt); font-size: 12.5px;
  }
  .market-card h4 {
    margin: 0 0 4px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .market-head {
    display: flex; align-items: baseline; justify-content: space-between; gap: 10px; margin-bottom: 8px; flex-wrap: wrap;
  }
  .market-current { font-size: 20px; font-weight: 800; color: var(--text); }
  .market-current .mv-est-tag {
    font-size: 10px; font-weight: 700; color: var(--amber); background: var(--amber-bg);
    padding: 2px 7px; border-radius: 5px; margin-left: 8px; vertical-align: middle; letter-spacing: .02em;
  }
  .market-delta { font-size: 12px; font-weight: 700; }
  .market-delta.up { color: var(--accent); }
  .market-delta.down { color: var(--danger); }
  .market-chart { width: 100%; height: 120px; display: block; }
  .market-live {
    display: inline-flex; align-items: center; gap: 5px; font-size: 10.5px; color: var(--muted); margin-top: 6px;
  }
  .market-live .live-dot {
    width: 7px; height: 7px; border-radius: 50%; background: var(--accent); display: inline-block;
    animation: livepulse 1.8s ease-in-out infinite;
  }
  @keyframes livepulse { 0%,100% { opacity: 1; } 50% { opacity: .25; } }
  .market-note { font-size: 10.5px; color: var(--muted); margin-top: 6px; line-height: 1.5; }

  /* Detailed stat grid */
  .stats-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border); font-size: 12.5px;
  }
  .stats-card h4 {
    margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .stat-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
  }
  @media (max-width: 560px) { .stat-grid { grid-template-columns: repeat(2, 1fr); } }
  .stat-cell {
    background: var(--card-alt); border: 1px solid var(--border); border-radius: 7px; padding: 8px 10px;
  }
  .stat-cell .sc-val { font-size: 16px; font-weight: 800; color: var(--text); }
  .stat-cell .sc-label { font-size: 10.5px; color: var(--muted); margin-top: 2px; line-height: 1.35; }

  .new-badge {
    display: inline-block; margin-left: 7px; padding: 1px 7px; border-radius: 4px; font-size: 9.5px;
    font-weight: 800; letter-spacing: .03em; background: var(--accent); color: #1f1b17; vertical-align: middle;
  }

  .transfer-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border); font-size: 12.5px;
  }
  .transfer-card h4 {
    margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .transfer-item {
    display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--border);
  }
  .transfer-item:last-child { border-bottom: none; }
  .transfer-rank {
    width: 20px; text-align: center; font-weight: 800; color: var(--navy-light); font-size: 13px; flex-shrink: 0;
  }
  .transfer-main { flex: 1; min-width: 0; }
  .transfer-club { font-weight: 700; color: var(--text); }
  .transfer-meta { font-size: 11px; color: var(--muted); margin-top: 1px; }
  .transfer-contact { font-size: 11px; color: var(--muted); margin-top: 3px; }
  .transfer-contact a { color: var(--navy-light); text-decoration: none; }
  .transfer-contact a:hover { text-decoration: underline; }
  .transfer-federation { color: var(--muted); }
  .move-type-badge {
    display: inline-block; padding: 2px 7px; border-radius: 5px; font-size: 10px; font-weight: 700;
    margin-left: 6px; vertical-align: middle;
  }
  .move-type-badge.step-up { background: var(--accent-light); color: var(--accent); }
  .move-type-badge.lateral-domestic { background: var(--card-alt); color: var(--navy-light); }
  .move-type-badge.lateral-europe { background: var(--amber-bg); color: var(--amber); }
  .transfer-fit { width: 74px; text-align: right; flex-shrink: 0; }
  .transfer-fit b { font-size: 13px; color: var(--text); }
  .transfer-fit-track { background: #332b20; border-radius: 5px; height: 6px; overflow: hidden; margin-top: 3px; }
  .transfer-fit-fill { height: 100%; border-radius: 5px; background: var(--navy-light); }
  .transfer-note { margin-top: 10px; font-size: 11.5px; color: var(--muted); line-height: 1.5; }

  footer.note {
    padding: 14px 28px 28px; font-size: 11.5px; color: var(--muted); max-width: 900px;
  }

  /* Shortlist star */
  .star-btn {
    background: none; border: none; cursor: pointer; font-size: 15px; padding: 0 6px 0 0;
    color: var(--border); vertical-align: middle; line-height: 1;
  }
  .star-btn.saved { color: var(--amber); }
  .star-btn:hover { color: var(--navy-light); }
  .modal-star-btn {
    background: var(--card-alt); border: 1px solid var(--border); border-radius: 6px; cursor: pointer;
    padding: 6px 12px; font-size: 12px; font-weight: 600; color: var(--text); margin-left: 10px;
  }
  .modal-star-btn.saved { background: var(--amber-bg); color: var(--amber); border-color: var(--amber); }

  /* Compare */
  .compare-cb { margin-right: 6px; vertical-align: middle; }
  .compare-bar {
    position: fixed; bottom: 0; left: 0; right: 0; background: var(--bg-grad-b); border-top: 1px solid var(--border);
    padding: 10px 20px; display: none; align-items: center; gap: 12px; z-index: 40; color: #fff; font-size: 13px;
  }
  .compare-bar.open { display: flex; }
  .compare-bar button {
    background: var(--navy); color: #fff; border: none; border-radius: 6px; padding: 7px 14px;
    font-weight: 700; font-size: 12.5px; cursor: pointer;
  }
  .compare-bar button.clear { background: transparent; border: 1px solid var(--border); }
  .compare-table { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 6px; }
  .compare-table th, .compare-table td { padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }
  .compare-table th { color: var(--muted); font-weight: 600; white-space: nowrap; }

  /* Notes */
  .notes-card {
    margin-top: 14px; padding: 14px; border-radius: 8px; border: 1px solid var(--border); font-size: 12.5px;
  }
  .notes-card h4 {
    margin: 0 0 8px; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
  }
  .notes-card textarea {
    width: 100%; min-height: 64px; background: var(--card-alt); border: 1px solid var(--border); border-radius: 6px;
    color: var(--text); padding: 8px; font-size: 12.5px; font-family: inherit; resize: vertical;
  }
  .notes-saved-hint { font-size: 10.5px; color: var(--muted); margin-top: 4px; }

  /* Toolbar: CSV export + pagination */
  .toolbar { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }
  .tb-btn {
    background: var(--card-alt); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 7px 12px; font-size: 12px; font-weight: 600; cursor: pointer;
  }
  .tb-btn:hover { background: #332b20; }
  .tb-btn:disabled { opacity: .4; cursor: default; }
  .pager { display: flex; align-items: center; gap: 8px; margin-left: auto; font-size: 12px; }
  .pager select {
    background: var(--card-alt); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 6px 8px; font-size: 12px;
  }
  #page-info { color: var(--muted); font-weight: 600; min-width: 90px; text-align: center; }
  .api-status { flex-basis: 100%; font-size: 10.5px; color: var(--muted); }

  /* Auth (client-server mode only) */
  .auth-btn-row { display: flex; gap: 8px; }
  .auth-btn-row button {
    flex: 1; padding: 8px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--card-alt); color: var(--text); cursor: pointer; font-size: 12px; font-weight: 600;
  }
  .auth-btn-row button.primary { background: var(--navy); border-color: var(--navy); color: #fff; }
  .auth-status { font-size: 11px; margin-top: 8px; color: var(--muted); min-height: 14px; line-height: 1.4; }
  .auth-status.err { color: var(--danger); }
  .auth-status.ok { color: var(--accent); }
  #auth-logged { font-size: 12.5px; line-height: 1.5; }
  #auth-logged b { color: var(--navy-light); }

  /* Compare radar chart */
  .radar-wrap { margin: 10px 0 16px; text-align: center; }
  .radar-wrap svg { max-width: 420px; width: 100%; height: auto; }
  .radar-legend { display: flex; gap: 14px; flex-wrap: wrap; justify-content: center; margin-top: 6px; font-size: 12px; }
  .radar-legend .rl-swatch {
    display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: middle;
  }

  /* Model transparency panel -- the differentiator, always visible */
  .score-calc {
    margin-top: 14px; padding: 16px; border-radius: 10px;
    border: 1px solid var(--navy-light); background: linear-gradient(180deg, rgba(193,101,63,0.06), rgba(0,0,0,0));
  }
  .score-calc h4 {
    margin: 0 0 3px; font-size: 12px; text-transform: uppercase; letter-spacing: .05em; color: var(--navy-light); font-weight: 800;
  }
  .score-calc .sc-sub { font-size: 11px; color: var(--muted); margin-bottom: 12px; }
  .calc-col-head {
    display: grid; grid-template-columns: 1fr 52px 46px; gap: 8px; font-size: 9.5px;
    text-transform: uppercase; letter-spacing: .03em; color: var(--muted); padding: 0 2px 4px; font-weight: 700;
  }
  .calc-factor {
    display: grid; grid-template-columns: 1fr 52px 46px; gap: 8px; align-items: center; margin-bottom: 9px;
  }
  .calc-label { font-size: 11.5px; color: var(--text); }
  .calc-label .cl-raw { color: var(--muted); font-size: 10px; margin-left: 4px; }
  .calc-barwrap { grid-column: 1 / -1; height: 7px; background: var(--card); border: 1px solid var(--border); border-radius: 4px; overflow: hidden; margin: -3px 0 3px; }
  .calc-barfill { height: 100%; background: var(--navy-light); }
  .calc-pct { text-align: right; font-weight: 700; font-size: 11.5px; color: var(--text); }
  .calc-wgt { text-align: right; font-size: 11px; color: var(--muted); }
  .calc-contribrow {
    display: flex; align-items: center; gap: 8px; margin: 10px 0 4px; padding-top: 10px; border-top: 1px dashed var(--border);
    font-size: 11.5px; color: var(--muted);
  }
  .calc-chip {
    background: var(--card-alt); border: 1px solid var(--border); border-radius: 6px; padding: 4px 9px;
    font-size: 11px; color: var(--text);
  }
  .calc-chip b { color: var(--navy-light); }
  .calc-formula {
    margin-top: 12px; padding: 12px 14px; border-radius: 8px; background: var(--bg-grad-b);
    border: 1px solid var(--border); text-align: center;
  }
  .calc-formula .cf-eq { font-size: 12px; color: var(--muted); }
  .calc-formula .cf-eq b { color: var(--text); }
  .calc-formula .cf-result { font-size: 30px; font-weight: 800; margin-top: 4px; display: block; }
  .calc-formula .cf-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
  .cf-pos { color: var(--accent); } .cf-neg { color: var(--danger); }
  .calc-note { font-size: 10.5px; color: var(--muted); margin-top: 8px; line-height: 1.5; }

  /* Explainability box -- why this player carries the flag they carry. */
  .ex-box { margin: 12px 0 4px; padding: 11px 13px; border-radius: 8px;
            background: var(--panel2, rgba(127,127,127,0.07));
            border-left: 3px solid var(--accent); }
  .ex-summary { font-size: 12.5px; line-height: 1.5; font-weight: 600; }
  .ex-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 9px; }
  .ex-chip { font-size: 10.5px; padding: 3px 8px; border-radius: 999px;
             background: rgba(127,127,127,0.14); white-space: nowrap; }
  .ex-chip b { font-weight: 700; }
  .ex-chip.ex-warn { background: rgba(239,106,99,0.18); }
  .ex-dim { opacity: 0.7; }
  .ex-notes { margin: 9px 0 0; padding-left: 17px; }
  .ex-notes li { font-size: 10.5px; color: var(--muted); line-height: 1.5; margin-bottom: 3px; }
  .low-sample-badge { font-size: 9.5px; padding: 1px 5px; border-radius: 4px; margin-left: 5px;
                      background: rgba(239,106,99,0.18); color: var(--danger); white-space: nowrap; }
  .ex-box.deal-hot { border-left-color: #e8843a; }
  .ex-drivers { margin-top: 8px; }
  .ex-driver-line { font-size: 10.5px; color: var(--muted); line-height: 1.5; }

  /* Keyboard focus */
  tbody tr.kb-focused { background: var(--card-alt); outline: 2px solid var(--navy-light); outline-offset: -2px; }
  a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, tr:focus-visible {
    outline: 2px solid var(--navy-light); outline-offset: 2px;
  }
  .kb-hint { font-size: 11px; color: var(--muted); margin-top: 4px; }

  /* Positioning blurb */
  .positioning-note {
    font-size: 11.5px; color: var(--muted); margin-top: 6px; max-width: 640px; line-height: 1.5;
  }

  /* Media elements never exceed their container -- the root cause of images
     and charts blowing out the layout (and forcing horizontal scroll) on
     phones. Explicit sizes on .market-chart etc. still win by specificity. */
  img, svg, canvas, video, iframe { max-width: 100%; }
  img, video { height: auto; }

  /* Mobile responsiveness */
  @media (max-width: 720px) {
    /* header: stack titles above a full-width account control */
    .header-inner { flex-direction: column; gap: 12px; }
    .header-account { width: 100%; }
    .account-toggle { width: 100%; }
    .account-panel { width: 100%; left: 0; right: 0; box-sizing: border-box; }
    .positioning-note, .kb-hint { display: none; }  /* trim dense text on small screens */
  }
  @media (max-width: 640px) {
    html, body { max-width: 100%; overflow-x: hidden; }
    header { padding: 14px 14px; }
    header h1 { font-size: 17px; line-height: 1.25; }
    header p { font-size: 12px; }
    .layout { padding: 10px; gap: 12px; }
    .card { padding: 13px; }
    .summary-bar { gap: 6px; }
    .stat-chip { padding: 6px 10px; font-size: 11px; flex: 1 1 40%; }
    .stat-chip b { font-size: 16px; }
    /* insights cards already stack (single column under 1100px) -- tighten them */
    .ins-card { padding: 12px; }
    /* toolbar wraps instead of overflowing */
    .toolbar, #table-toolbar { flex-wrap: wrap; gap: 8px; row-gap: 8px; }
    .toolbar .pager, #table-toolbar .pager { flex-wrap: wrap; }
    /* table scrolls horizontally inside its wrapper, never breaks the page */
    .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    table { font-size: 11px; min-width: 640px; }
    thead th, tbody td { padding: 6px 5px; }
    /* modal + its inner grids fit the viewport */
    .modal { padding: 15px; max-height: 94vh; width: 100%; }
    .modal-head h3 { font-size: 17px; }
    .modal-star-btn { padding: 6px 9px; font-size: 11px; }
    .stat-grid { grid-template-columns: repeat(2, 1fr); }
    .calc-formula .cf-result { font-size: 26px; }
    .compare-bar { flex-wrap: wrap; padding: 8px 12px; }
    #compare-modal { max-width: 100% !important; }
    .compare-table { font-size: 11px; }
    footer.note { padding: 10px 16px 20px; font-size: 11px; }
  }
  @media (max-width: 380px) {
    .stat-chip { flex: 1 1 100%; }
    .auth-btn-row { flex-direction: column; }
  }

  /* ---- Touch / small-screen ergonomics ----------------------------------
     Applies to real touch devices as well as narrow windows. iOS zooms the
     page whenever a focused input is under 16px, which is what makes the app
     look "wrong" after tapping a field -- so inputs go to 16px on mobile. */
  @media (max-width: 720px) {
    input, select, textarea { font-size: 16px; }
    button, .dash-btn, .sn-item, .gate-submit, .account-toggle { min-height: 44px; }
    .feat-modal, .settings-modal {
      width: 100%; max-width: 100%; max-height: 92vh; overflow-y: auto;
      -webkit-overflow-scrolling: touch; box-sizing: border-box;
    }
    .settings-body { grid-template-columns: 1fr; }
    /* the floating profile widget shouldn't cover the content it sits on */
    .profile-widget { position: static; width: auto; margin: 10px; }
    .auth-gate { padding: 14px; align-items: flex-start; overflow-y: auto; }
    .gate-card { width: 100%; max-width: 100%; box-sizing: border-box; margin: 24px 0; }
  }
  @media (hover: none) and (pointer: coarse) {
    /* hover-only affordances never trigger on touch -- keep them visible */
    .row-actions, .modal-star-btn { opacity: 1; }
  }
</style>
</head>
<body>

<!-- ===== Auth gate: no data is shown until the user signs in ===== -->
<div class="auth-gate" id="auth-gate" role="dialog" aria-modal="true" aria-label="Sign in to ScoutEdge">
  <div class="gate-card" id="gate-login-card">
    <div class="gate-brand"><span class="gate-mark" aria-hidden="true"></span>ScoutEdge</div>
    <div class="gate-lede" id="gate-lede">Sign in to your scouting workspace.</div>
    <div class="gate-tabs">
      <button type="button" class="gate-tab active" id="gate-tab-login" data-mode="login">Sign in</button>
      <button type="button" class="gate-tab" id="gate-tab-signup" data-mode="signup">Create account</button>
    </div>
    <div class="field">
      <label for="gate-username">Username</label>
      <input type="text" id="gate-username" autocomplete="username" placeholder="Your username">
    </div>
    <div class="field">
      <label for="gate-password">Password</label>
      <input type="password" id="gate-password" autocomplete="current-password" placeholder="At least 6 characters">
    </div>
    <label class="gate-tos" id="gate-tos-wrap" style="display:none;">
      <input type="checkbox" id="gate-tos">
      <span>I agree to the <a href="/terms" target="_blank" rel="noopener">Terms of Service</a> and <a href="/privacy" target="_blank" rel="noopener">Privacy Policy</a>.</span>
    </label>
    <button type="button" class="gate-submit" id="gate-submit">Sign in</button>
    <div class="gate-status" id="gate-status"></div>
    <div class="gate-switch" id="gate-switch">New to ScoutEdge? <a href="#" id="gate-switch-link">Create an account</a></div>
  </div>
  <!-- Second step: shown only when the account has 2FA switched on -->
  <div class="gate-card" id="gate-mfa-card" style="display:none;">
    <div class="gate-brand">ScoutEdge</div>
    <div class="gate-sub">Two-factor authentication</div>
    <p class="set-desc">Enter the 6-digit code from your authenticator app. You can also use one of your backup codes.</p>
    <div class="field">
      <label for="gate-mfa-code">Authentication code</label>
      <input type="text" id="gate-mfa-code" inputmode="numeric" autocomplete="one-time-code"
             placeholder="123456" maxlength="32">
    </div>
    <button type="button" class="gate-submit" id="gate-mfa-submit">Verify</button>
    <div class="gate-status" id="gate-mfa-status"></div>
    <div class="gate-switch"><a href="#" id="gate-mfa-back">Back to sign in</a></div>
  </div>
</div>

<!-- Terms of Service modal -->
<div class="tos-overlay" id="tos-overlay">
  <div class="tos-modal">
    <h3>ScoutEdge — Terms of Service</h3>
    <div class="tos-body">
      <p><b>1. Demo software.</b> ScoutEdge is a demonstration product. All player records, market values, and scores are procedurally generated sample data and are not real scouting information.</p>
      <p><b>2. Your account.</b> You are responsible for keeping your login credentials secure. Do not enter a real or reused password — this is a demo environment.</p>
      <p><b>3. Acceptable use.</b> Use ScoutEdge only for lawful evaluation. Do not attempt to disrupt the service, access other users' data, or scrape the platform.</p>
      <p><b>4. Data &amp; privacy.</b> Your shortlist and notes are stored against your account so they follow you across devices. We do not sell your data.</p>
      <p><b>5. No warranty.</b> The service is provided "as is," without warranty of any kind. Scores and estimates are model output, not professional advice — always follow up with real scouting.</p>
      <p><b>6. Changes.</b> These terms may be updated as the product evolves. Continued use constitutes acceptance of the current terms.</p>
    </div>
    <div class="tos-actions">
      <button type="button" class="tb-btn" id="tos-close">Close</button>
      <button type="button" class="dash-btn dash-btn-primary" id="tos-agree">I agree</button>
    </div>
  </div>
</div>

<!-- First-run tutorial -->
<div class="tour-overlay" id="tour-overlay">
  <div class="tour-card">
    <div class="tour-step" id="tour-step">1 / 5</div>
    <h3 class="tour-title" id="tour-title"></h3>
    <p class="tour-text" id="tour-text"></p>
    <div class="tour-actions">
      <button type="button" class="tb-btn" id="tour-skip">Skip</button>
      <div class="tour-nav">
        <button type="button" class="tb-btn" id="tour-prev">Back</button>
        <button type="button" class="dash-btn dash-btn-primary" id="tour-next">Next</button>
      </div>
    </div>
  </div>
</div>

<!-- Scout Ledger -->
<div class="feat-modal-overlay" id="ledger-modal-overlay">
  <div class="feat-modal">
    <div class="mrow"><h3>Scout Ledger</h3><button class="feat-close" data-close="ledger">&times;</button></div>
    <div class="sub">Lock in today's top undervalued picks, then record what happened. Your calls vs. reality become data nobody else has.</div>
    <div class="stat-row" id="ledger-stats"></div>
    <button class="dash-btn dash-btn-primary" id="ledger-snapshot-btn">&#9733; Snapshot today's top 10 picks</button>
    <div class="ledger-list" id="ledger-list"></div>
    <div class="feat-status" id="ledger-status"></div>
  </div>
</div>

<!-- Saved Views -->
<div class="feat-modal-overlay" id="views-modal-overlay">
  <div class="feat-modal">
    <div class="mrow"><h3>Saved Views</h3><button class="feat-close" data-close="views">&times;</button></div>
    <div class="sub">Save your current filters as a named view, reload it in one click, or share it as a public link.</div>
    <div class="mrow" style="gap:8px;">
      <input type="text" id="view-name" placeholder="Name this view (e.g. Young unrepresented GKs)" style="flex:1;padding:8px;border:1px solid var(--border);border-radius:6px;background:var(--card-alt);color:var(--text);">
      <label style="display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);white-space:nowrap;"><input type="checkbox" id="view-share" style="width:auto;"> shareable</label>
      <button class="dash-btn dash-btn-primary" id="view-save-btn">Save</button>
    </div>
    <div class="views-list" id="views-list"></div>
    <div class="feat-status" id="views-status"></div>
  </div>
</div>

<!-- Pricing / Upgrade -->
<div class="feat-modal-overlay" id="pricing-modal-overlay">
  <div class="feat-modal">
    <div class="mrow"><h3>ScoutEdge Pro</h3><button class="feat-close" data-close="pricing">&times;</button></div>
    <div class="sub">Unlock the tools that turn browsing into a scouting operation.</div>
    <ul class="pricing-feats">
      <li><b>&#10003;</b> Scout Ledger &mdash; track your predictions and prove your hit rate</li>
      <li><b>&#10003;</b> Saved &amp; shareable views &mdash; your segments, one click away</li>
      <li><b>&#10003;</b> CSV export of any view or shortlist</li>
      <li><b>&#10003;</b> Priority access to new leagues as real data lands</li>
    </ul>
    <button class="dash-btn dash-btn-primary" id="pricing-go-btn" style="width:100%;padding:12px;">Go Pro</button>
    <div class="feat-status" id="pricing-status"></div>
  </div>
</div>

<!-- Admin: add a real player -->
<div class="feat-modal-overlay" id="admin-modal-overlay">
  <div class="feat-modal">
    <div class="mrow"><h3>Add a real player</h3><button class="feat-close" data-close="admin">&times;</button></div>
    <div class="sub">The moat-collection backbone &mdash; capture a real long-tail player, their representation status, and a contact route in seconds.</div>
    <div class="admin-form" id="admin-form">
      <div class="fld full"><label>Name</label><input id="ad-name" type="text" placeholder="Full name"></div>
      <div class="fld"><label>Country</label><input id="ad-country" type="text" placeholder="Country"></div>
      <div class="fld"><label>Club</label><input id="ad-club" type="text" placeholder="Club"></div>
      <div class="fld"><label>Position</label><select id="ad-position"><option>GK</option><option>DF</option><option selected>MF</option><option>FW</option></select></div>
      <div class="fld"><label>Tier</label><select id="ad-tier"><option>2</option><option selected>3</option><option>4</option></select></div>
      <div class="fld"><label>Age</label><input id="ad-age" type="number" value="19" min="15" max="40"></div>
      <div class="fld"><label>Minutes</label><input id="ad-minutes" type="number" value="1800" min="0"></div>
      <div class="fld"><label>Goals</label><input id="ad-goals" type="number" value="0" min="0"></div>
      <div class="fld"><label>Assists</label><input id="ad-assists" type="number" value="0" min="0"></div>
      <div class="fld"><label>Prog. passes</label><input id="ad-progPasses" type="number" value="0" min="0"></div>
      <div class="fld"><label>Prog. carries</label><input id="ad-progCarries" type="number" value="0" min="0"></div>
      <div class="fld"><label>Tackles+Int.</label><input id="ad-tklInt" type="number" value="0" min="0"></div>
      <div class="fld"><label>Market value (&euro;)</label><input id="ad-marketValue" type="number" value="0" min="0"></div>
      <div class="fld"><label>Representation</label><select id="ad-hasAgent"><option selected>No</option><option>Unknown</option><option>Yes</option></select></div>
      <div class="fld"><label>Contract expires</label><input id="ad-contractExpires" type="number" value="2027" min="2024" max="2040"></div>
      <div class="fld full"><label>Club contact email</label><input id="ad-clubContactEmail" type="text" placeholder="scouting@club.com"></div>
    </div>
    <button class="dash-btn dash-btn-primary" id="admin-save-btn" style="width:100%;margin-top:12px;padding:11px;">Add player</button>
    <div class="feat-status" id="admin-status"></div>
  </div>
</div>

<!-- Bottom-left profile (like Claude's) -->
<div class="profile-widget" id="profile-widget" style="display:none;">
  <div class="profile-menu" id="profile-menu">
    <button class="pm-item" id="pm-settings">&#9881;&nbsp; Settings</button>
    <button class="pm-item" id="pm-upgrade">&#9650;&nbsp; Upgrade to Pro</button>
    <button class="pm-item pm-danger" id="pm-logout">&#10138;&nbsp; Log out</button>
  </div>
  <button class="profile-btn" id="profile-btn">
    <span class="profile-avatar" id="profile-avatar">S</span>
    <span class="profile-meta">
      <span class="profile-name" id="profile-name">&mdash;</span>
      <span class="profile-plan" id="profile-plan">Free plan</span>
    </span>
    <span class="profile-chev">&#9652;</span>
  </button>
</div>

<!-- Full Settings UI -->
<div class="feat-modal-overlay" id="settings-modal-overlay">
  <div class="feat-modal settings-modal">
    <div class="mrow"><h3>Settings</h3><button class="feat-close" data-close="settings">&times;</button></div>
    <div class="settings-body">
      <div class="settings-nav" id="settings-nav">
        <button class="sn-item active" data-panel="account">Account</button>
        <button class="sn-item" data-panel="security">Security</button>
        <button class="sn-item" data-panel="subscription">Subscription</button>
        <button class="sn-item" data-panel="dashboard">Dashboard</button>
        <button class="sn-item" data-panel="admin" id="sn-admin" style="display:none;">Admin</button>
      </div>
      <div class="settings-content">
        <div class="settings-panel" data-panel="account">
          <h4>Account</h4>
          <div class="set-row"><span class="set-k">Username</span><span class="set-v" id="set-username">&mdash;</span></div>
          <div class="set-row"><span class="set-k">Plan</span><span class="set-v" id="set-plan">Free</span></div>
          <button class="dash-btn" id="set-logout" style="margin-top:14px;">Log out</button>
        </div>
        <div class="settings-panel" data-panel="security" style="display:none;">
          <h4>Two-factor authentication</h4>
          <div class="set-row">
            <span class="set-k">Status</span>
            <span class="set-v" id="mfa-status-label">&mdash;</span>
          </div>

          <!-- OFF: offer setup -->
          <div id="mfa-off">
            <p class="set-desc">Add a second step at sign-in using an authenticator app (Google Authenticator, Authy, 1Password). Even if your password leaks, your account stays locked.</p>
            <button class="dash-btn dash-btn-primary" id="mfa-start">Set up two-factor</button>
          </div>

          <!-- SETUP: scan the QR, confirm a code -->
          <div id="mfa-setup" style="display:none;">
            <p class="set-desc">1. Scan this code with your authenticator app:</p>
            <div class="mfa-qr-wrap"><img id="mfa-qr" alt="Two-factor setup QR code"></div>
            <p class="set-desc">Can't scan? Enter this key manually:<br><code class="mfa-secret" id="mfa-secret"></code></p>
            <p class="set-desc">2. Enter the 6-digit code it shows:</p>
            <div class="field">
              <input type="text" id="mfa-verify-code" inputmode="numeric" autocomplete="one-time-code" placeholder="123456" maxlength="32">
            </div>
            <div class="auth-btn-row">
              <button class="dash-btn dash-btn-primary" id="mfa-confirm">Turn on two-factor</button>
              <button class="dash-btn" id="mfa-cancel">Cancel</button>
            </div>
          </div>

          <!-- CODES: shown once, right after enabling -->
          <div id="mfa-codes" style="display:none;">
            <p class="set-desc"><b>Save these backup codes now.</b> Each works once if you lose your phone &mdash; this is the only time they're shown.</p>
            <div class="mfa-code-list" id="mfa-code-list"></div>
            <button class="dash-btn" id="mfa-codes-done">I've saved them</button>
          </div>

          <!-- ON: allow regenerating codes / turning off -->
          <div id="mfa-on" style="display:none;">
            <p class="set-desc">Two-factor is <b>on</b>. You'll be asked for a code each time you sign in.</p>
            <div class="auth-btn-row">
              <button class="dash-btn" id="mfa-regen">New backup codes</button>
              <button class="dash-btn" id="mfa-disable">Turn off</button>
            </div>
            <div id="mfa-disable-form" style="display:none; margin-top:12px;">
              <p class="set-desc">Confirm with your password and a current code.</p>
              <div class="field"><input type="password" id="mfa-off-pw" autocomplete="current-password" placeholder="Password"></div>
              <div class="field"><input type="text" id="mfa-off-code" inputmode="numeric" placeholder="123456" maxlength="32"></div>
              <button class="dash-btn" id="mfa-off-confirm">Turn off two-factor</button>
            </div>
          </div>
          <div class="feat-status" id="mfa-msg"></div>
        </div>
        <div class="settings-panel" data-panel="subscription" style="display:none;">
          <h4>Subscription</h4>
          <div id="set-sub-free">
            <p class="set-desc">You're on the <b>Free</b> plan. Pro unlocks the Scout Ledger, saved &amp; shareable views, and CSV export.</p>
            <button class="dash-btn dash-btn-primary" id="set-upgrade">Upgrade to Pro</button>
          </div>
          <div id="set-sub-pro" style="display:none;">
            <p class="set-desc">You're on <b>ScoutEdge Pro</b> &mdash; thank you. You can cancel anytime.</p>
            <button class="dash-btn" id="set-cancel">Cancel subscription</button>
          </div>
          <div class="feat-status" id="set-billing-status"></div>
        </div>
        <div class="settings-panel" data-panel="dashboard" style="display:none;">
          <h4>Dashboard</h4>
          <p class="set-desc">Reset your dashboard back to the shared Base layout at any time.</p>
          <button class="dash-btn" id="set-reset-layout">Reset layout to Base</button>
        </div>
        <div class="settings-panel" data-panel="admin" style="display:none;">
          <h4>Admin</h4>
          <p class="set-desc">Add real players to grow the database &mdash; the moat-collection tool.</p>
          <button class="dash-btn dash-btn-primary" id="set-add-player">Add a player</button>
        </div>
      </div>
    </div>
  </div>
</div>

<header>
  <div class="header-inner">
    <div class="header-titles">
      <h1>ScoutEdge</h1>
    </div>
    <div class="header-account" id="auth-card" style="display:none;">
      <button class="account-toggle" id="account-toggle" aria-expanded="false">&#128100; Sign in / Sign up</button>
      <div class="account-panel" id="account-panel">
        <div id="auth-form">
          <div class="ap-title">Sign in or create a free account</div>
          <div class="ap-sub">Save your shortlist &amp; notes so they follow you across devices.</div>
          <div class="field">
            <label for="auth-username">Username</label>
            <input type="text" id="auth-username" autocomplete="username" placeholder="Choose a username">
          </div>
          <div class="field">
            <label for="auth-password">Password</label>
            <input type="password" id="auth-password" autocomplete="current-password" placeholder="At least 6 characters">
          </div>
          <div class="auth-btn-row">
            <button id="auth-login-btn" class="primary">Log in</button>
            <button id="auth-register-btn">Create account</button>
          </div>
          <div class="auth-status" id="auth-status">New here? Pick a username &amp; password, then tap <b>Create account</b>.</div>
        </div>
        <div id="auth-logged" style="display:none;">
          <div class="ap-success">&#10003; You're in!</div>
          <div class="ap-title">Signed in as <b id="auth-user"></b></div>
          <div class="ap-sub">Your shortlist &amp; notes now sync to your account across devices.</div>
          <button class="reset-btn" id="auth-logout-btn" style="margin-top:10px;">Log out</button>
        </div>
      </div>
    </div>
  </div>
</header>

<div class="dash-bar">
  <div class="dash-bar-left">
    <span class="dash-title">Dashboard</span>
    <label class="dash-layout-wrap">Layout:
      <select id="dash-layout" class="dash-layout">
        <option value="base">Base (default)</option>
        <option value="custom">My layout</option>
      </select>
    </label>
    <span class="dash-hint" id="dash-hint">Customize your view &mdash; add, remove, or drag panels. Your layout is saved automatically.</span>
  </div>
  <div class="dash-bar-right">
    <div class="dash-add-wrap" id="dash-add-wrap" style="display:none;">
      <button class="dash-btn" id="dash-add-btn">+ Add widget &#9662;</button>
      <div class="dash-add-menu" id="dash-add-menu"></div>
    </div>
    <button class="dash-btn" id="dash-reset-btn" style="display:none;">Reset layout</button>
    <button class="dash-btn" id="dash-views-btn">&#9635; Saved Views</button>
    <button class="dash-btn dash-btn-primary" id="dash-customize-btn">&#9881; Customize</button>
  </div>
</div>

<div class="feature-bar" id="feature-bar">
  <div class="presets">
    <span class="plabel">Quick views</span>
    <button class="chip hero" id="preset-gems">&#9733; Unrepresented Gems</button>
    <button class="chip" id="preset-u20">Under-20</button>
    <button class="chip" id="preset-gk">Goalkeepers</button>
    <button class="chip" id="preset-reset">Reset</button>
  </div>
  <div class="feature-actions" id="feature-actions">
    <button class="dash-btn" id="feat-ledger-btn">&#9733; Scout Ledger</button>
  </div>
</div>

<div class="layout">
  <div class="sidebar" data-container="sidebar">
    <div class="card" data-widget="filters" data-widget-name="Filters" style="margin-bottom:16px;">
      <h2>Filters</h2>
      <div class="field">
        <label for="f-search">Search player</label>
        <input type="text" id="f-search" placeholder="Name, club, or country...">
      </div>
      <div class="field">
        <label for="f-position">Position</label>
        <select id="f-position">
          <option value="">All positions</option>
          <option value="GK">GK</option>
          <option value="DF">DF</option>
          <option value="MF">MF</option>
          <option value="FW">FW</option>
        </select>
      </div>
      <div class="field">
        <label for="f-country">Country</label>
        <select id="f-country"><option value="">All countries</option></select>
      </div>
      <div class="field">
        <label for="f-tier">League tier</label>
        <select id="f-tier">
          <option value="">All tiers</option>
          <option value="2">Tier 2</option>
          <option value="3">Tier 3</option>
          <option value="4">Tier 4</option>
        </select>
      </div>
      <div class="field">
        <label for="f-age">Max age: <span id="f-age-val">26</span></label>
        <input type="range" id="f-age" min="17" max="26" value="26">
      </div>
      <div class="field">
        <label for="f-value-min">Market value (&euro;)</label>
        <div class="value-range">
          <input type="number" id="f-value-min" placeholder="Min" min="0" step="1000">
          <span class="value-range-sep">&ndash;</span>
          <input type="number" id="f-value-max" placeholder="Max" min="0" step="1000">
        </div>
        <div class="value-range-note">Matches the value shown in the table &mdash; the model's estimate where none is on record.</div>
      </div>
      <div class="field">
        <label>Representation</label>
        <div class="agent-checks">
          <label><input type="checkbox" class="agent-cb" value="No" checked> No agent</label>
          <label><input type="checkbox" class="agent-cb" value="Unknown" checked> Unknown</label>
          <label><input type="checkbox" class="agent-cb" value="Yes" checked> Has agent</label>
        </div>
      </div>
      <div class="field">
        <label><input type="checkbox" id="f-shortlist-only" style="width:auto;"> Show shortlist only &#9733;</label>
      </div>
      <button class="reset-btn" id="reset-filters">Reset filters</button>
    </div>

    <div class="card" data-widget="weights" data-widget-name="Scoring Weights">
      <h2>Scoring weights</h2>
      <div class="weight-row">
        <div class="weight-label"><span>Goals + Assists /90</span><span class="val" id="w-ga-val">25%</span></div>
        <input type="range" id="w-ga" min="0" max="100" value="25">
      </div>
      <div class="weight-row">
        <div class="weight-label"><span>Progressive actions /90</span><span class="val" id="w-prog-val">35%</span></div>
        <input type="range" id="w-prog" min="0" max="100" value="35">
      </div>
      <div class="weight-row">
        <div class="weight-label"><span>Defensive actions /90</span><span class="val" id="w-def-val">20%</span></div>
        <input type="range" id="w-def" min="0" max="100" value="20">
      </div>
      <div class="weight-row">
        <div class="weight-label"><span>Youth factor</span><span class="val" id="w-age-val">20%</span></div>
        <input type="range" id="w-age" min="0" max="100" value="20">
      </div>
      <div class="weight-total ok" id="weight-total">Total: 100% -- weights are normalized automatically</div>
      <button class="reset-btn" id="reset-weights">Reset weights to default</button>
    </div>

  </div>

  <div class="main" data-container="main">
    <div class="summary-bar" data-widget="kpi-summary" data-widget-name="KPI Summary Bar" data-container="summary">
      <div class="stat-chip" data-widget="kpi-health" data-widget-name="Data Confidence"><b id="stat-health" title="Overall data-completeness grade for the database">--</b>data confidence</div>
      <div class="stat-chip" data-widget="kpi-count" data-widget-name="Players Shown"><b id="stat-count">0</b>players shown</div>
      <div class="stat-chip" data-widget="kpi-hp" data-widget-name="High Priority"><b id="stat-hp">0</b>high priority</div>
      <div class="stat-chip" data-widget="kpi-unrep" data-widget-name="Unrepresented Flags"><b id="stat-unrep">0</b>unrepresented flags</div>
      <div class="stat-chip" data-widget="kpi-avgage" data-widget-name="Avg. Age"><b id="stat-avg-age">0</b>avg. age</div>
      <div class="stat-chip" data-widget="kpi-new" data-widget-name="Added This Week"><b id="stat-new">0</b>added this week</div>
      <div class="stat-chip" data-widget="kpi-refreshed" data-widget-name="Last Refreshed"><b id="stat-refreshed">--</b>database last refreshed</div>
    </div>

    <div class="insights" id="insights" data-widget="insights" data-widget-name="RevOps Insights">
      <div class="insights-head" id="insights-head">
        <span class="chev">&#9660;</span>
        <h2>RevOps Insights</h2>
        <span class="subtle">&mdash; data health scan, pipeline funnel &amp; routing rules (updates with your filters)</span>
      </div>
      <div class="insights-grid">
        <div class="ins-card" id="ins-health"></div>
        <div class="ins-card" id="ins-funnel"></div>
        <div class="ins-card" id="ins-routing"></div>
      </div>
    </div>

    <div data-widget="table" data-widget-name="Player Table">
    <div class="toolbar" id="table-toolbar">
      <button class="tb-btn" id="export-view-btn" title="Download the current filtered + sorted view as CSV">Export view (CSV)</button>
      <button class="tb-btn" id="export-shortlist-btn" title="Download your shortlisted players as CSV">Export shortlist (CSV)</button>
      <span class="pager">
        <button class="tb-btn" id="page-prev">&larr; Prev</button>
        <span id="page-info">Page 1 of 1</span>
        <button class="tb-btn" id="page-next">Next &rarr;</button>
        <select id="page-size" title="Players per page">
          <option value="25">25 / page</option>
          <option value="50" selected>50 / page</option>
          <option value="100">100 / page</option>
          <option value="all">All</option>
        </select>
      </span>
      <span class="api-status" id="api-status"></span>
    </div>

    <div class="table-wrap">
      <table id="player-table">
        <thead>
          <tr>
            <th></th>
            <th></th>
            <th data-key="name">Player</th>
            <th data-key="position">Pos</th>
            <th data-key="country">Country</th>
            <th data-key="tier">Tier</th>
            <th data-key="age">Age</th>
            <th data-key="marketValue">Market Value</th>
            <th data-key="hasAgent">Agent</th>
            <th data-key="contractExpires">Contract</th>
            <th data-key="undervaluedScore">Undervalued</th>
            <th data-key="flag">Flag</th>
          </tr>
        </thead>
        <tbody id="table-body"></tbody>
      </table>
      <div class="empty-state" id="empty-state" style="display:none;">No players match the current filters. Try widening the age range or clearing a filter.</div>
    </div>
    </div>
  </div>
</div>

<div class="modal-overlay" id="modal-overlay">
  <div class="modal" id="modal">
    <div class="modal-head">
      <div>
        <h3 id="m-name"></h3>
        <div class="sub" id="m-sub"></div>
      </div>
      <div>
        <button class="modal-star-btn" id="modal-star-btn">&#9734; Add to Shortlist</button>
        <button class="modal-close" id="modal-close">&times;</button>
      </div>
    </div>
    <div class="pill-row" id="m-pills"></div>
    <div class="market-card" id="m-market"></div>
    <div id="m-bars"></div>
    <div class="stats-card" id="m-stats"></div>
    <div class="uv-explain" id="m-explain"></div>
    <div class="system-card" id="m-system"></div>
    <div class="contact-card" id="m-contact"></div>
    <div class="transfer-card" id="m-transfer"></div>
    <div class="notes-card" id="m-notes">
      <h4>Your Notes</h4>
      <textarea id="m-notes-text" placeholder="Private notes about this player -- saved locally in your browser only, never sent anywhere."></textarea>
      <div class="notes-saved-hint" id="m-notes-hint"></div>
    </div>
  </div>
</div>

<div class="compare-bar" id="compare-bar">
  <span id="compare-count">0 selected for comparison</span>
  <button id="compare-view-btn">Compare</button>
  <button class="clear" id="compare-clear-btn">Clear</button>
</div>

<div class="modal-overlay" id="compare-modal-overlay">
  <div class="modal" id="compare-modal" style="max-width:920px;">
    <div class="modal-head">
      <div>
        <h3>Compare Players</h3>
        <div class="sub">Side-by-side view of the players you've checked below the table (up to 4 at once)</div>
      </div>
      <button class="modal-close" id="compare-modal-close">&times;</button>
    </div>
    <div class="radar-wrap" id="compare-radar-wrap"></div>
    <div id="compare-table-wrap"></div>
  </div>
</div>

<script>
/* ---------------------------------------------------------------------
   SAMPLE DATA -- 100 fictional players mirroring the Player Data sheet in
   Scouting_Model.xlsx. Ages 17-26, spanning 32 countries across six
   continents. Replace with real scraped data (see Research & Build Plan
   doc for sources) by swapping this array.
--------------------------------------------------------------------- */
const RAW_PLAYERS = [
__RAW_PLAYERS__
];

const FIELDS = __FIELDS__;

/* ---------------------------------------------------------------------
   Realistic Transfer Targets data -- reused verbatim from player_gen.py /
   transfer_pathways.py so the app's fictional destination clubs are drawn
   from the exact same name pools as the rest of the sample dataset.
--------------------------------------------------------------------- */
const SOURCE_CITIES = __SOURCE_CITIES__;
const PATHWAYS = __PATHWAYS__;
const DEST_CITIES = __DEST_CITIES__;
const CLUB_SUFFIX = __CLUB_SUFFIX__;
const COUNTRY_TLD = __COUNTRY_TLD__;
const COUNTRY_FEDERATION = __COUNTRY_FEDERATION__;

let PLAYERS = RAW_PLAYERS.map(row => {
  const p = {};
  FIELDS.forEach((f,i) => p[f] = row[i]);
  return p;
});

const DEFAULT_WEIGHTS = {ga: 25, prog: 35, def: 20, age: 20};
const HP_THRESHOLD = 40, WL_THRESHOLD = 20;

/* ---------------------------------------------------------------------
   Scoring-engine constants. Every value below is mirrored exactly in
   scoring.py -- the API server and this file must produce identical
   numbers, so the two copies are kept literally in step.
--------------------------------------------------------------------- */

/* Empirical-Bayes shrinkage: each per-90 rate is pulled toward its
   position-group minutes-weighted mean with a prior worth SHRINK_K minutes
   (~10 matches), so a small-sample fluke cannot top the leaderboard. */
const SHRINK_K = 900.0;
const LOW_SAMPLE_MINUTES = 900;

/* Continuous league strength, replacing the old tier 2/3/4 buckets.
   LEAGUE_STRENGTH is the override table keyed by the exact league name; it is
   deliberately empty until real per-league coefficients are available, and
   every league falls back to the smooth tier curve. */
const LEAGUE_STRENGTH = {};
const TIER_REF = 2.0, TIER_DECAY = 0.155, LEAGUE_STRENGTH_DEFAULT = 0.80;

/* Age-value curve: rising limb to 24, flat 24-27 peak, decline after. */
const AGE_PEAK_LO = 24.0, AGE_PEAK_HI = 27.0;
const AGE_YOUNG_REF = 16.0, AGE_YOUNG_FLOOR = 0.70, AGE_YOUNG_EXP = 0.85;
const AGE_DECLINE_RATE = 0.055, AGE_DECLINE_EXP = 1.35;

/* Value scale, calibrated against the recorded market values in the dataset
   (n=3,750: min 80k, median 102k, max 200k) -- not against global transfer
   headlines, since these are lower-division players. The roster sits on a
   narrow 80k-120k band (players below that aren't worth a commission), which
   is only 1.5x wide; league x age x minutes alone already spread 1.69x, so
   VALUE_FACTOR_EXP damps them to leave the quality term room to move the
   number. Fitted on the live roster -- see scoring.py for the constraints. */
const VALUE_FLOOR = 80000.0, VALUE_CEIL = 200000.0;
const VALUE_MEDIAN = 121452.0, VALUE_SPREAD = 0.4385, VALUE_BASE_REF = 0.561641;
const VALUE_FACTOR_EXP = 0.6701;
const MINUTES_REF = 2200.0, MINUTES_FACTOR_FLOOR = 0.85;

/* Position-relative reference points for the quality composite. The old
   engine used single global constants (ga90/0.7, prog90/7, def90/4.5) that
   were badly miscalibrated for this roster -- MF progression and GK
   distribution were 100% clamped, so those terms carried no information at
   all. A player at POS_REF_MULT times their group's minutes-weighted mean now
   scores a full 1.0 on that term. */
/* Acquirability + Deal Score (see acquirability_spec.md). Deterministic
   per-row math only; every constant mirrored exactly in scoring.py. */
const SEASON_YEAR = 2026;
const CONTRACT_URGENCY = {0: 1.00, 1: 0.75, 2: 0.35, 3: 0.15};
const CONTRACT_URGENCY_NULL = 0.35;
const RESIGN_AGE_LO = 20.0, RESIGN_AGE_SPAN = 3.0, RESIGN_FLOOR = 0.75;
const REP_NO = 1.00, REP_UNKNOWN = 0.70, REP_YES = 0.35;
const FEE_REF = 80000.0, FEE_EXP = 0.35;
const LS_MAX = 1.000, LS_SPAN = 0.267, LEAGUE_MULT_FLOOR = 0.85;
const MINOR_GATE = 0.40;
const W_CONTRACT = 0.45, W_REP = 0.30, W_FEE = 0.25;
const DEAL_EXP_UV = 0.60, DEAL_EXP_ACQ = 0.40;
const HOT_DEAL_THRESHOLD = 55;

const POS_REF_MULT = 1.8;
const DEFAULT_POS_REFS = {
  FW: {ga: 1.7172, prog: 11.7424, def: 0.9308},
  MF: {ga: 1.3627, prog: 20.3451, def: 3.9788},
  DF: {ga: 0.3698, prog: 8.3605, def: 9.6036},
  GK: {ga: 1.6224, prog: 132.1557, def: 1.4207},
};

function transfermarktSearchUrl(name) {
  return "https://www.transfermarkt.com/schnellsuche/ergebnis/schnellsuche?query=" + encodeURIComponent(name);
}

let weights = {...DEFAULT_WEIGHTS};
let sortState = {key: "undervaluedScore", dir: "desc"};

/* ---------------------------------------------------------------------
   Client-server mode. On load the app pings the REST API (api_server.py)
   at API_BASE with a short timeout. If it answers, the app switches to
   server-side filter/sort/pagination plus accounts (JWT auth, per-user
   shortlist + notes). If not, everything below silently keeps working
   exactly as before against the embedded RAW_PLAYERS data -- the file
   still works double-clicked offline.
--------------------------------------------------------------------- */
const API_BASE = (typeof location !== "undefined" && location.protocol && location.protocol.indexOf("http") === 0)
  ? location.origin : "http://localhost:8000";
const AUTH_KEY = "scoutingAuthV1";
let apiMode = false;
let apiMeta = null;
let authToken = null;
let authUser = null;
let keyToId = {};   // "name|country" -> server player id (API mode)
let idToKey = {};   // server player id -> "name|country"
let pageState = { page: 1, size: 50 };
/* Mirrors MAX_PAGE_SIZE in api_server.py. "All" asks for one page big enough to
   hold the whole roster; anything smaller silently truncates the view. */
const API_ALL_PAGE_SIZE = 10000;

/* When the page was served over http(s) it came *from* api_server.py, so the
   API is definitionally there and the only question is how long it takes to
   answer. A container waking from sleep can spend several seconds on boot +
   the startup seed/migrate pass, and the old flat 1.5s budget gave up long
   before that -- dropping a perfectly good deployment into offline mode, where
   accounts and server-side shortlists/notes simply don't appear. Give the
   served case a real budget and one retry; keep the short budget for the
   double-clicked file:// copy, where there usually is no server and waiting
   15s before showing anything would be pure delay. */
const API_IS_EXPECTED = (typeof location !== "undefined" && location.protocol
  && location.protocol.indexOf("http") === 0);
const API_PING_MS = API_IS_EXPECTED ? 15000 : 1500;
const API_PING_TRIES = API_IS_EXPECTED ? 3 : 1;

function pingApi(timeoutMs) {
  return new Promise(resolve => {
    let settled = false;
    const finish = v => { if (!settled) { settled = true; resolve(v); } };
    setTimeout(() => finish(null), timeoutMs);
    try {
      fetch(API_BASE + "/api/meta")
        .then(r => (r && r.ok) ? r.json() : null)
        .then(m => finish(m && m.players ? m : null))
        .catch(() => finish(null));
    } catch (e) { finish(null); }
  });
}

async function detectApi() {
  if (typeof fetch !== "function") return null;
  const per = Math.round(API_PING_MS / API_PING_TRIES);
  for (let i = 0; i < API_PING_TRIES; i++) {
    const m = await pingApi(per);
    if (m) return m;
  }
  return null;
}

function apiFetch(path, opts) {
  opts = opts || {};
  const headers = Object.assign({}, opts.headers || {});
  if (authToken) headers["Authorization"] = "Bearer " + authToken;
  if (opts.body) headers["Content-Type"] = "application/json";
  return fetch(API_BASE + path, Object.assign({}, opts, { headers }));
}

function setApiMode(on) {
  apiMode = on;
  const authCard = document.getElementById("auth-card");
  if (authCard) authCard.style.display = on ? "" : "none";
  // "All" used to be offline-only because the API capped a page at 2,000 rows
  // and silently truncated. MAX_PAGE_SIZE now covers the whole roster, so the
  // option works in both modes.
  const status = document.getElementById("api-status");
  if (status) status.textContent = "";
}

/* ---------------------------------------------------------------------
   Shortlists, comparison, notes, keyboard nav -- all client-side only,
   backed by localStorage where noted. This file is opened directly as a
   standalone HTML file in a real browser (not inside a sandboxed iframe),
   so localStorage is available and persists between visits on this device.
--------------------------------------------------------------------- */
const SHORTLIST_KEY = "scoutingShortlistV1";
const NOTES_KEY = "scoutingNotesV1";
const COMPARE_MAX = 4;

function playerKey(p) { return p.name + "|" + p.country; }

function loadShortlist() {
  try { return new Set(JSON.parse(localStorage.getItem(SHORTLIST_KEY) || "[]")); }
  catch (e) { return new Set(); }
}
function saveShortlist() {
  try { localStorage.setItem(SHORTLIST_KEY, JSON.stringify([...shortlist])); }
  catch (e) { /* localStorage unavailable -- shortlist still works for this session */ }
}
function isShortlisted(p) { return shortlist.has(playerKey(p)); }
function toggleShortlist(p) {
  const k = playerKey(p);
  if (shortlist.has(k)) shortlist.delete(k); else shortlist.add(k);
  saveShortlist();
  pushShortlistToServer();
}

/* Server sync for shortlist (API mode + logged in only; fire-and-forget). */
function shortlistIds() {
  return [...shortlist].map(k => keyToId[k]).filter(v => v !== undefined);
}
function pushShortlistToServer() {
  if (!apiMode || !authToken) return;
  try {
    apiFetch("/api/me/shortlist", {
      method: "PUT",
      body: JSON.stringify({ playerIds: shortlistIds() }),
    }).catch(() => {});
  } catch (e) { /* offline blip -- local copy still saved */ }
}
async function mergeAndSyncShortlist() {
  if (!apiMode || !authToken) return;
  try {
    const r = await apiFetch("/api/me/shortlist");
    if (!r.ok) return;
    const server = (await r.json()).playerIds || [];
    const union = [...new Set([...server, ...shortlistIds()])];
    await apiFetch("/api/me/shortlist", {
      method: "PUT",
      body: JSON.stringify({ playerIds: union }),
    });
    union.forEach(id => { const k = idToKey[id]; if (k) shortlist.add(k); });
    saveShortlist();
  } catch (e) { /* keep local shortlist */ }
}

function loadNotes() {
  try { return JSON.parse(localStorage.getItem(NOTES_KEY) || "{}"); }
  catch (e) { return {}; }
}
function saveNotes() {
  try { localStorage.setItem(NOTES_KEY, JSON.stringify(notesStore)); }
  catch (e) { /* localStorage unavailable -- notes still work for this session */ }
}

let shortlist = loadShortlist();
let notesStore = loadNotes();
let compareSet = new Set();
let currentRows = [];
let activeModalPlayerKey = null;
let activeModalPlayer = null;
let kbIndex = -1;

function updateCompareBar() {
  const bar = document.getElementById("compare-bar");
  const count = compareSet.size;
  document.getElementById("compare-count").textContent =
    count + " selected for comparison (max " + COMPARE_MAX + ")";
  bar.classList.toggle("open", count > 0);
}

/* ---------------------------------------------------------------------
   Compare radar chart -- pure inline SVG, one colored polygon per player
   over 5 percentile axes. GK-only comparisons get keeper axis labels
   (the underlying percentiles are the keeper-specific ones already).
--------------------------------------------------------------------- */
const RADAR_COLORS = ["#cf7d5a", "#6fa87a", "#b08a45", "#7d9cc0"];

function radarSVG(selected) {
  const allGK = selected.length > 0 && selected.every(p => p.position === "GK");
  const axes = allGK
    ? ["Shot-stopping", "Distribution", "Sweeper", "Youth", "Performance"]
    : ["GA/90", "Progression", "Defensive", "Youth", "Performance"];
  const valsOf = p => [p.gaPct, p.progPct, p.defPct, p.youthPct, p.performancePct];
  const W = 420, H = 320, cx = W / 2, cy = H / 2 + 6, R = 108;
  const angle = i => -Math.PI / 2 + i * 2 * Math.PI / axes.length;
  const pt = (i, frac) => [cx + Math.cos(angle(i)) * R * frac, cy + Math.sin(angle(i)) * R * frac];

  let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Percentile radar comparison">`;
  // rings at 25/50/75/100%
  [0.25, 0.5, 0.75, 1].forEach(frac => {
    const ring = axes.map((_, i) => pt(i, frac).map(v => v.toFixed(1)).join(",")).join(" ");
    s += `<polygon points="${ring}" fill="none" stroke="var(--border)" stroke-width="1" ${frac === 1 ? '' : 'stroke-dasharray="3,3"'} />`;
  });
  // axis spokes + labels
  axes.forEach((label, i) => {
    const [x, y] = pt(i, 1);
    s += `<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-width="1" />`;
    const [lx, ly] = pt(i, 1.22);
    const anchor = Math.abs(lx - cx) < 8 ? "middle" : (lx > cx ? "start" : "end");
    s += `<text x="${lx.toFixed(1)}" y="${(ly + 4).toFixed(1)}" text-anchor="${anchor}" font-size="11" fill="var(--muted)">${label}</text>`;
  });
  // one polygon per player
  selected.forEach((p, idx) => {
    const color = RADAR_COLORS[idx % RADAR_COLORS.length];
    const pts = valsOf(p).map((v, i) => pt(i, Math.max(0.02, v || 0)).map(c => c.toFixed(1)).join(",")).join(" ");
    s += `<polygon class="radar-poly" points="${pts}" fill="${color}" fill-opacity="0.14" stroke="${color}" stroke-width="2" stroke-linejoin="round" />`;
  });
  s += `</svg>`;
  const legend = `<div class="radar-legend">` + selected.map((p, idx) =>
    `<span><span class="rl-swatch" style="background:${RADAR_COLORS[idx % RADAR_COLORS.length]}"></span>${p.name}</span>`
  ).join("") + `</div>`;
  return s + legend;
}

function openCompareModal() {
  if (compareSet.size === 0) return;
  const scored = computeScores(PLAYERS, weights);
  const selected = scored.filter(p => compareSet.has(playerKey(p)));
  document.getElementById("compare-radar-wrap").innerHTML = radarSVG(selected);
  const rowsDef = [
    ["Position", p => p.position],
    ["Country", p => p.country],
    ["Club", p => p.club],
    ["League tier", p => p.tier],
    ["Age", p => p.age],
    ["Minutes", p => p.minutes],
    ["Market value", p => fmtMoney(p.displayMarketValue) + (p.marketValueEstimated ? " (est.)" : "")],
    ["Has agent", p => p.hasAgent],
    ["Contract expires", p => p.contractExpires],
    ["Undervalued score", p => p.undervaluedScore.toFixed(1)],
    ["Flag", p => p.flag || "--"],
    ["Tactical system fit", p => p.systemFit],
    ["Attacking output/distribution per90", p => p.gaPer90.toFixed(2)],
    ["Progression per90", p => p.progPer90.toFixed(2)],
    ["Defensive/sweeper actions per90", p => p.defPer90.toFixed(2)],
  ];
  let html = '<table class="compare-table"><thead><tr><th></th>';
  selected.forEach(p => { html += "<th>" + p.name + "</th>"; });
  html += "</tr></thead><tbody>";
  rowsDef.forEach(([label, fn]) => {
    html += "<tr><th>" + label + "</th>";
    selected.forEach(p => { html += "<td>" + fn(p) + "</td>"; });
    html += "</tr>";
  });
  html += "</tbody></table>";
  document.getElementById("compare-table-wrap").innerHTML = html;
  document.getElementById("compare-modal-overlay").classList.add("open");
}
function closeCompareModal() {
  document.getElementById("compare-modal-overlay").classList.remove("open");
}

function clearKbFocus() {
  document.querySelectorAll("#table-body tr.kb-focused").forEach(tr => tr.classList.remove("kb-focused"));
}
function setKbFocus(idx) {
  const rows = document.querySelectorAll("#table-body tr");
  if (!rows.length) { kbIndex = -1; return; }
  clearKbFocus();
  kbIndex = Math.max(0, Math.min(rows.length - 1, idx));
  const tr = rows[kbIndex];
  tr.classList.add("kb-focused");
  if (typeof tr.scrollIntoView === "function") tr.scrollIntoView({block: "nearest"});
}

/* ---------------------------------------------------------------------
   Scoring engine -- mirrors the formulas in Scoring Model sheet of
   Scouting_Model.xlsx (per-90 rates, position-relative percentiles,
   tier-adjusted composite score, undervalued gap, flag thresholds).
--------------------------------------------------------------------- */
function percentileRank(values, value) {
  if (values.length === 0) return 0;
  const countLE = values.filter(v => v <= value).length;
  return countLE / values.length;
}

/* Sorted-once version of percentileRank. Counting via binary search over a
   sorted copy is integer-exact, so results are bit-identical to the linear
   scan -- but the scan made computeScores O(n^2) (150M comparisons on the
   5,000-player roster), which stalled the UI on every weight change. */
function percentileRanker(values) {
  const ordered = values.slice().sort((a, b) => a - b);
  const n = ordered.length;
  if (n === 0) return () => 0;
  return function (value) {
    // Upper bound: index of the first element strictly greater than value,
    // which equals the count of elements <= value.
    let lo = 0, hi = n;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (ordered[mid] <= value) lo = mid + 1; else hi = mid;
    }
    return lo / n;
  };
}

/* ---------------------------------------------------------------------
   Tactical system fit -- a rules-based read of which system a player's
   statistical profile suits best, from the same percentiles used for
   scoring plus a pass-vs-carry tendency. Mirrors the System Fit formula
   in the Scoring Model sheet of Scouting_Model.xlsx (Assumptions sheet
   has the same four cutoffs: 65% high, 55% youth, 62% pass-driven, 45% low).
--------------------------------------------------------------------- */
const SF_HI = 0.65, SF_YOUTH = 0.55, SF_PASS = 0.62, SF_LO = 0.45;

function classifySystem(p) {
  const pct = x => (x * 100).toFixed(0);

  // Goalkeepers get their own branch entirely -- research-grounded GK metrics
  // (see the Read Me / build_xlsx_v3.py sheet for the same logic): shot-stopping
  // (gaPct here), distribution (progPct here), sweeper actions (defPct here).
  if (p.position === "GK") {
    if (p.defPct >= SF_HI && p.progPct >= SF_HI) {
      return {
        label: "Sweeper-Keeper / Build-from-the-Back",
        note: `High sweeper-actions output (${pct(p.defPct)}th percentile) combined with strong distribution (${pct(p.progPct)}th percentile pass completion) -- suited to a high defensive line and playing out from the back.`,
      };
    }
    if (p.defPct >= SF_HI) {
      return {
        label: "Sweeper-Keeper / High Line",
        note: `High sweeper-actions output (${pct(p.defPct)}th percentile defensive actions outside the box) -- comfortable operating off the line behind a high defense, even if distribution isn't the standout trait.`,
      };
    }
    if (p.gaPct >= SF_HI) {
      return {
        label: "Shot-Stopper / Traditional",
        note: `Strong shot-stopping output (${pct(p.gaPct)}th percentile) -- fits a system that asks the keeper to hold the line and make saves rather than sweep or build attacks.`,
      };
    }
    return {
      label: "Flexible / Multi-System",
      note: "No single standout trait among shot-stopping, distribution, or sweeper activity -- a serviceable, well-rounded goalkeeping profile.",
    };
  }

  if (p.defPct >= SF_HI && p.youthPct >= SF_YOUTH) {
    return {
      label: "High Press / Gegenpressing",
      note: `High defensive activity (${pct(p.defPct)}th percentile) combined with youth (age ${p.age}) is the engine profile a pressing system needs -- energy to win the ball back high up the pitch.`,
    };
  }
  if (p.progPct >= SF_HI && p.passCarryRatio >= SF_PASS) {
    return {
      label: "Possession / Build-from-the-Back",
      note: `Progresses play mainly through passing (${pct(p.passCarryRatio)}% of progressive actions are passes) with strong overall progression (${pct(p.progPct)}th percentile) -- comfortable circulating the ball and building attacks patiently.`,
    };
  }
  if (p.progPct >= SF_HI) {
    return {
      label: "Counter-Attack / Transition",
      note: `Progresses play mainly by carrying the ball (${pct(1 - p.passCarryRatio)}% of progressive actions are carries) with strong overall progression (${pct(p.progPct)}th percentile) -- a threat in fast transition moments.`,
    };
  }
  if (p.defPct >= SF_HI && p.progPct < SF_LO) {
    return {
      label: "Low Block / Park the Bus",
      note: `Strong defensive output (${pct(p.defPct)}th percentile) without needing to progress much play -- suited to a disciplined deep block that absorbs pressure and defends the box.`,
    };
  }
  if (p.position === "FW" && p.gaPct >= SF_HI && p.progPct < SF_LO) {
    return {
      label: "Direct / Target Approach",
      note: `High end product (${pct(p.gaPct)}th percentile goals + assists) without heavy build-up involvement -- fits systems that get the ball forward quickly and look to finish.`,
    };
  }
  return {
    label: "Flexible / Multi-System",
    note: "No single standout trait -- percentiles are fairly balanced across attacking, progression, and defensive metrics, so this player could plausibly slot into more than one system.",
  };
}

/* ---------------------------------------------------------------------
   Realistic Transfer Targets -- a rules-based, deterministic (seeded by
   player name, so it's stable across re-opens) generator for the top 5
   destinations a player's statistical profile could realistically land at
   right now: a domestic step-up, a domestic lateral move, and 2-3 lateral
   moves to Europe along well-known scouting corridors (see
   transfer_pathways.py). Destination clubs are fictional, generated from
   the same name pools as the rest of the sample dataset -- this is model
   output for planning purposes, not a claim of real interest from any club.
--------------------------------------------------------------------- */
function hashSeed(str) {
  let h = 1779033703 ^ str.length;
  for (let i = 0; i < str.length; i++) {
    h = Math.imul(h ^ str.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  return h >>> 0;
}

function mulberry32(seed) {
  let a = seed;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function pickClub(cities, rng, avoidCity) {
  let pool = cities;
  if (avoidCity && cities.length > 1) pool = cities.filter(c => c !== avoidCity);
  const city = pool[Math.floor(rng() * pool.length)];
  const suffix = CLUB_SUFFIX[Math.floor(rng() * CLUB_SUFFIX.length)];
  return `${city} ${suffix}`;
}

function tierLabel(tier) {
  return tier <= 1 ? "Top Flight" : `Tier ${tier}`;
}

// Illustrative contact info for a suggested target club -- same generated,
// not-a-verified-address pattern as the player's own clubContactEmail field
// (see player_gen.py's slug()/TLD/FEDERATION, mirrored here so the numbers
// never drift). Falls back gracefully if a country is ever missing from the
// lookup rather than throwing.
function slugClub(name) {
  return name.toLowerCase().replace(/[^a-z0-9]+/g, "");
}
function clubContact(club, country) {
  const tld = COUNTRY_TLD[country];
  const federation = COUNTRY_FEDERATION[country];
  return {
    email: tld ? `info@${slugClub(club)}.${tld}` : null,
    federation: federation || null,
  };
}

function buildTransferTargets(p) {
  const rng = mulberry32(hashSeed(p.name + "|transfer"));
  const candidates = [];

  // 1. Domestic step-up: one tier stronger in the player's own country
  const stepUpTier = p.tier > 2 ? p.tier - 1 : 1;
  candidates.push({
    club: pickClub(SOURCE_CITIES[p.country] || [p.country], rng, p.club.split(" ")[0]),
    country: p.country,
    tierLabel: tierLabel(stepUpTier),
    moveType: "step-up",
    moveTypeLabel: "Domestic Step-Up",
  });

  // 2. Domestic lateral: a rival club at the same level
  candidates.push({
    club: pickClub(SOURCE_CITIES[p.country] || [p.country], rng, p.club.split(" ")[0]),
    country: p.country,
    tierLabel: tierLabel(p.tier),
    moveType: "lateral-domestic",
    moveTypeLabel: "Domestic Lateral",
  });

  // 3-5. Lateral-Europe candidates along the two mapped pathway countries
  const destCountries = PATHWAYS[p.country] || [];
  destCountries.forEach((destCountry, idx) => {
    const cities = DEST_CITIES[destCountry] || [destCountry];
    const strongerLean = p.performancePct >= 0.6;
    candidates.push({
      club: pickClub(cities, rng, null),
      country: destCountry,
      tierLabel: strongerLean ? "Similar level, stronger league" : "Similar level",
      moveType: "lateral-europe",
      moveTypeLabel: `Lateral -- ${destCountry}`,
    });
    // add a second candidate from the same pathway country for variety on the last one
    if (idx === destCountries.length - 1) {
      candidates.push({
        club: pickClub(cities, rng, null),
        country: destCountry,
        tierLabel: "Similar level",
        moveType: "lateral-europe",
        moveTypeLabel: `Lateral -- ${destCountry}`,
      });
    }
  });

  // fit score: baseline + performance/undervalued/youth signal + small deterministic jitter,
  // with a step-up penalty when performance doesn't yet support a bigger jump
  candidates.forEach(c => {
    let fit = 50 + p.performancePct * 25 + Math.max(0, Math.min(1, p.undervaluedScore / 100)) * 15;
    fit += (26 - p.age) * 1.1;
    if (c.moveType === "step-up" && p.performancePct < 0.55) fit -= 18;
    if (c.moveType === "lateral-domestic") fit -= 4;
    fit += (rng() - 0.5) * 12;
    c.fit = Math.max(5, Math.min(97, Math.round(fit)));
  });

  candidates.sort((a, b) => b.fit - a.fit);
  const top5 = candidates.slice(0, 5);
  top5.forEach((c, i) => {
    c.rank = i + 1;
    const contact = clubContact(c.club, c.country);
    c.contactEmail = contact.email;
    c.federation = contact.federation;
  });
  return top5;
}

/* ---------------------------------------------------------------------
   Estimated market value engine. When a player has no market value on
   record (marketValue is 0/unknown -- true for roughly a quarter of the
   sample, mirroring how lower-tier player data really has gaps), this
   estimates one from their statistical output, league tier, position, and
   age. Deterministic (seeded by name) so the number is stable across
   re-opens. This is a display/estimate aid; the Undervalued Score still
   uses only the known market value, so estimates never distort the scoring.
--------------------------------------------------------------------- */
const clamp01 = x => Math.max(0, Math.min(1, x));

/* Smooth continuous league-strength curve over tier -- exponential decay
   rather than a lookup, so a fractional or interpolated tier gets a sensible
   coefficient instead of snapping to a bucket. */
function tierStrength(tier) {
  const t = Number(tier);
  if (!isFinite(t)) return LEAGUE_STRENGTH_DEFAULT;
  return Math.exp(-TIER_DECAY * (t - TIER_REF));
}

function leagueStrength(p) {
  const ls = LEAGUE_STRENGTH[p.league];
  if (ls !== undefined && ls !== null && ls > 0) return Number(ls);
  return tierStrength(p.tier);
}

/* Replaces the old linear youth premium (1 + max(0, 24 - age) * 0.02), which
   wrongly implied a 17-year-old was worth more than a 24-year-old at identical
   output. Real values rise through the early twenties, plateau across the peak
   years, and decline after. */
function ageValueFactor(age) {
  const a = Number(age);
  if (a >= AGE_PEAK_LO && a <= AGE_PEAK_HI) return 1.0;
  if (a < AGE_PEAK_LO) {
    const t = clamp01((a - AGE_YOUNG_REF) / (AGE_PEAK_LO - AGE_YOUNG_REF));
    return AGE_YOUNG_FLOOR + (1.0 - AGE_YOUNG_FLOOR) * Math.pow(t, AGE_YOUNG_EXP);
  }
  return Math.exp(-AGE_DECLINE_RATE * Math.pow(a - AGE_PEAK_HI, AGE_DECLINE_EXP));
}

function ageBand(age) {
  const a = Number(age);
  if (a < AGE_PEAK_LO) return "pre-peak";
  if (a <= AGE_PEAK_HI) return "peak";
  return "post-peak";
}

/* shrunk = (rate * minutes + posMean * K) / (minutes + K) */
function shrinkRate(rate, minutes, posMean) {
  const m = minutes ? Number(minutes) : 0;
  return (rate * m + posMean * SHRINK_K) / (m + SHRINK_K);
}

function shrinkWeight(minutes) {
  const m = minutes ? Number(minutes) : 0;
  return m / (m + SHRINK_K);
}

/* Minutes-weighted mean, summed in array order so the JS and Python
   floating-point results are bit-identical. */
function weightedMean(pairs) {
  let num = 0.0, den = 0.0;
  for (let i = 0; i < pairs.length; i++) {
    const m = pairs[i][1] ? Number(pairs[i][1]) : 0;
    num += pairs[i][0] * m;
    den += m;
  }
  return den > 0 ? num / den : 0.0;
}

function ordinal(n) {
  n = Math.trunc(n);
  const rem100 = n % 100;
  if (rem100 >= 11 && rem100 <= 13) return n + "th";
  const rem10 = n % 10;
  if (rem10 === 1) return n + "st";
  if (rem10 === 2) return n + "nd";
  if (rem10 === 3) return n + "rd";
  return n + "th";
}

/* Hand-rolled so JS and Python agree regardless of locale. */
function groupThousands(n) {
  let s = String(Math.trunc(n));
  let neg = false;
  if (s.charAt(0) === "-") { neg = true; s = s.slice(1); }
  let out = "";
  while (s.length > 3) {
    out = "," + s.slice(-3) + out;
    s = s.slice(0, -3);
  }
  out = s + out;
  return neg ? "-" + out : out;
}

/* The 0..1 quality signal the value engine is built on. `rates` optionally
   supplies shrunk per-90 rates and `refs` the position group's reference
   rates; when omitted the player's own raw rates and DEFAULT_POS_REFS are
   used, so this stays callable for a single player. */
function qualityComposite(p, rates, refs) {
  const minutes = p.minutes || 1;
  const m90 = minutes / 90;
  if (p.position === "GK") {
    let savePct, gc90, csRate;
    if (rates) {
      savePct = rates.savePct; gc90 = rates.gcPer90; csRate = rates.csRate;
    } else {
      savePct = (p.saves + p.goalsConceded) > 0 ? p.saves / (p.saves + p.goalsConceded) : 0.6;
      gc90 = m90 ? p.goalsConceded / m90 : 1.5;
      csRate = m90 ? (p.cleanSheets || 0) / m90 : 0;
    }
    return 0.5 * clamp01((savePct - 0.55) / 0.35)
         + 0.3 * clamp01(1 - gc90 / 2.2)
         + 0.2 * clamp01(csRate / 0.45);
  }
  let ga90, prog90, def90;
  if (rates) {
    ga90 = rates.gaPer90; prog90 = rates.progPer90; def90 = rates.defPer90;
  } else {
    ga90 = m90 ? (p.goals + p.assists) / m90 : 0;
    prog90 = m90 ? (p.progPasses + p.progCarries) / m90 : 0;
    def90 = m90 ? p.tklInt / m90 : 0;
  }
  const attW = p.position === "FW" ? 0.55 : p.position === "MF" ? 0.4 : 0.25;
  const progW = p.position === "MF" ? 0.4 : 0.33;
  const defW = p.position === "DF" ? 0.45 : 0.27;
  const r = refs || DEFAULT_POS_REFS[p.position] || DEFAULT_POS_REFS.MF;
  return attW * clamp01(ga90 / r.ga)
       + progW * clamp01(prog90 / r.prog)
       + defW * clamp01(def90 / r.def);
}

function roundValue(val) {
  if (val < 250000) return Math.round(val / 100) * 100;
  if (val < 1000000) return Math.round(val / 1000) * 1000;
  return Math.round(val / 10000) * 10000;
}

/* Log-scale: a reference-quality player at peak age in a tier-2 league with a
   full season of minutes lands on VALUE_MEDIAN, and every factor moves that
   multiplicatively -- the economic factors damped by VALUE_FACTOR_EXP so they
   fit the narrow band without crowding out the quality term. The old engine
   was a linear ramp hard-clamped to 9k-160k with a random jitter term that
   added +-10% of pure noise to a number users read as an estimate; both are
   gone. */
function estimateMarketValue(p, rates, refs) {
  const minutes = p.minutes || 1;
  const base = qualityComposite(p, rates, refs);
  const ls = leagueStrength(p);
  const ageF = ageValueFactor(p.age);
  const minutesF = MINUTES_FACTOR_FLOOR + (1.0 - MINUTES_FACTOR_FLOOR) * clamp01(minutes / MINUTES_REF);
  let val = VALUE_MEDIAN
          * Math.exp(VALUE_SPREAD * (base - VALUE_BASE_REF))
          * Math.pow(ls * ageF * minutesF, VALUE_FACTOR_EXP);
  val = Math.max(VALUE_FLOOR, Math.min(VALUE_CEIL, val));
  return roundValue(val);
}

/* ---------------------------------------------------------------------
   Market value history + a live line chart. Builds a deterministic
   ~15-month value history for a player trending toward their current value,
   with the slope shaped by their Undervalued Score and age (undervalued +
   young -> rising line). Earlier versions added seeded random noise to every
   point; that noise was demo scaffolding -- it looked like market volatility
   but carried no information, and users read it as real month-to-month
   movement. The line is now a smooth geometric trajectory.
   The last point is "now"; the dataset refreshes weekly, so the latest
   point moves each refresh -- hence the live indicator on the chart.
--------------------------------------------------------------------- */
function marketHistory(p, currentValue) {
  const N = 15;
  if (!currentValue || currentValue <= 0) return new Array(N).fill(0);
  // Direction: undervalued & young trend up into the current value (so the
  // history started lower); overvalued/older trend flatter or down.
  const uv = typeof p.undervaluedScore === "number" ? p.undervaluedScore : 0;
  const youth = Math.max(0, 24 - p.age);
  const trend = (uv / 100) * 0.6 + youth * 0.03; // total fractional rise over the window
  const startFrac = Math.max(0.45, Math.min(1.1, 1 - trend));
  const startValue = Math.max(6000, currentValue * startFrac);
  const ratio = currentValue / startValue;
  const points = [];
  for (let i = 0; i < N; i++) {
    const t = i / (N - 1);
    const ease = t * t * (3 - 2 * t); // smoothstep: flat start, flat finish
    points.push(startValue * Math.pow(ratio, ease));
  }
  points[N - 1] = currentValue; // anchor the latest point to the shown value
  return points;
}

function renderMarketChart(points, opts) {
  const w = 460, h = 120, padX = 8, padY = 14;
  const min = Math.min(...points), max = Math.max(...points);
  const span = max - min || 1;
  const x = i => padX + (i / (points.length - 1)) * (w - 2 * padX);
  const y = v => padY + (1 - (v - min) / span) * (h - 2 * padY);
  const linePts = points.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const areaPts = `${padX},${h - padY} ` + linePts + ` ${(w - padX)},${h - padY}`;
  const lastX = x(points.length - 1), lastY = y(points[points.length - 1]);
  const up = points[points.length - 1] >= points[0];
  const stroke = up ? "var(--accent)" : "var(--danger)";
  return `
    <svg class="market-chart" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" role="img" aria-label="Market value trend">
      <polygon points="${areaPts}" fill="${up ? 'rgba(76,175,125,0.12)' : 'rgba(239,106,99,0.12)'}" />
      <polyline points="${linePts}" fill="none" stroke="${stroke}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" />
      <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="4.5" fill="${stroke}" />
      <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="4.5" fill="${stroke}" opacity="0.4">
        <animate attributeName="r" values="4.5;9;4.5" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="0.4;0;0.4" dur="1.8s" repeatCount="indefinite" />
      </circle>
    </svg>`;
}

/* ---------------------------------------------------------------------
   Per-player system-fit breakdown -- turns the tactical fit into an
   explicit set of percentile drivers so you can see WHY a player was
   tagged with a system, not just the label. Marks the driver(s) that
   actually triggered the classification as the "key" ones.
--------------------------------------------------------------------- */
function fitBreakdown(p) {
  const pctv = x => Math.round((x || 0) * 100);
  if (p.position === "GK") {
    const drivers = [
      { label: "Shot-stopping", pct: pctv(p.gaPct), key: p.gaPct >= SF_HI },
      { label: "Distribution", pct: pctv(p.progPct), key: p.progPct >= SF_HI },
      { label: "Sweeper activity", pct: pctv(p.defPct), key: p.defPct >= SF_HI },
      { label: "Youth", pct: pctv(p.youthPct), key: false },
    ];
    return drivers;
  }
  return [
    { label: "Attacking output", pct: pctv(p.gaPct), key: p.gaPct >= SF_HI },
    { label: "Progression", pct: pctv(p.progPct), key: p.progPct >= SF_HI },
    { label: "Defensive actions", pct: pctv(p.defPct), key: p.defPct >= SF_HI },
    { label: "Youth", pct: pctv(p.youthPct), key: p.youthPct >= SF_YOUTH },
  ];
}

/* ---------------------------------------------------------------------
   Explainability -- why this player carries the flag they carry. Turns the
   scoring internals into an inspectable object plus a one-line summary, so a
   flag is never an unexplained verdict.
--------------------------------------------------------------------- */
function buildExplain(p) {
  const outPct = Math.round(p.performancePct * 100);
  const valPct = Math.round(p.marketPct * 100);
  const parts = [
    ordinal(outPct) + " pct output",
    ordinal(valPct) + " pct value",
    "age " + p.age,
    groupThousands(p.minutes) + " mins",
  ];
  if (p.lowSample) parts.push("low sample");
  if (p.marketValueEstimated) parts.push("value estimated");

  const summary = (p.flag ? "Flagged because: " : "Not flagged: ") + parts.join(", ") + ".";

  const drivers = [
    {key: "performancePct", label: "Output percentile", value: p.performancePct, pct: outPct},
    {key: "marketPct", label: "Value percentile", value: p.marketPct, pct: valPct},
    {key: "gaPct", label: p.position !== "GK" ? "Attacking output" : "Shot-stopping",
     value: p.gaPct, pct: Math.round(p.gaPct * 100)},
    {key: "progPct", label: p.position !== "GK" ? "Progression" : "Distribution",
     value: p.progPct, pct: Math.round(p.progPct * 100)},
    {key: "defPct", label: p.position !== "GK" ? "Defensive actions" : "Sweeper activity",
     value: p.defPct, pct: Math.round(p.defPct * 100)},
    {key: "youthPct", label: "Youth", value: p.youthPct, pct: Math.round(p.youthPct * 100)},
  ];

  const notes = [];
  if (p.lowSample) {
    notes.push("Only " + groupThousands(p.minutes) + " minutes (" + LOW_SAMPLE_MINUTES +
      " needed): rates are heavily regressed to the position average and this player cannot be rated High Priority.");
  }
  if (p.marketValueEstimated) {
    notes.push("No market value on record -- the value percentile uses the model's estimate, " +
      "so the undervalued gap is more tentative than for a player with a known value.");
  }
  if (p.shrinkWeight < 0.75) {
    notes.push(Math.round(p.shrinkWeight * 100) + "% of this player's own per-90 rates survive shrinkage; " +
      "the rest is the position-group average.");
  }

  return {
    summary: summary,
    performancePct: p.performancePct,
    marketPct: p.marketPct,
    undervaluedScore: p.undervaluedScore,
    gaPct: p.gaPct, progPct: p.progPct, defPct: p.defPct, youthPct: p.youthPct,
    age: p.age, ageBand: ageBand(p.age), ageValueFactor: p.ageValueFactor,
    minutes: p.minutes, lowSample: p.lowSample, shrinkWeight: p.shrinkWeight,
    leagueStrength: p.leagueStrength, marketValueEstimated: p.marketValueEstimated,
    drivers: drivers, notes: notes,
  };
}

/* Acquirability 0-100: contract window x representation x fee feasibility,
   with league-friction and minor-transfer multipliers. Multiplicative because
   real-world blockers compound. Mirrored exactly in scoring.py. */
function acquirability(p) {
  const ce = p.contractExpires;
  let yrs, c;
  if (ce === null || ce === undefined) {
    yrs = null; c = CONTRACT_URGENCY_NULL;
  } else {
    yrs = Math.min(3, Math.max(0, Math.trunc(ce) - SEASON_YEAR));
    c = CONTRACT_URGENCY[yrs];
  }
  const r = RESIGN_FLOOR + (1.0 - RESIGN_FLOOR) * clamp01((p.age - RESIGN_AGE_LO) / RESIGN_AGE_SPAN);
  const contractComp = c * r;
  const rep = p.hasAgent === "No" ? REP_NO : p.hasAgent === "Yes" ? REP_YES : REP_UNKNOWN;
  const vEff = Math.max(p.displayMarketValue || 102000.0, FEE_REF);
  const fee = Math.pow(FEE_REF / vEff, FEE_EXP);
  const invLS = clamp01((LS_MAX - p.leagueStrength) / LS_SPAN);
  const lmult = LEAGUE_MULT_FLOOR + (1.0 - LEAGUE_MULT_FLOOR) * invLS;
  const minor = p.age < 18 ? MINOR_GATE : 1.0;
  const score = 100.0 * Math.pow(contractComp, W_CONTRACT) * Math.pow(rep, W_REP)
              * Math.pow(fee, W_FEE) * lmult * minor;
  return {score: score, yearsRemaining: yrs, contractComp: contractComp,
          repComp: rep, feeComp: fee, leagueFriction: lmult, minorGate: minor};
}

/* 0-100. uv <= 0 -> exactly 0: an overvalued player is never a deal. */
function dealScoreOf(uv, acq) {
  const u = Math.max(0.0, uv) / 100.0;
  return 100.0 * Math.pow(u, DEAL_EXP_UV) * Math.pow(acq / 100.0, DEAL_EXP_ACQ);
}

function fmtSigned(x) {
  const n = Math.round(x);
  return (n >= 0 ? "+" : "") + n;
}

/* Why this Deal Score -- drivers, phrases, and caveats. Mirrored in Python. */
function buildDealExplain(p, a) {
  const uv = p.undervaluedScore, acq = p.acquirabilityScore, deal = p.dealScore;
  const yrs = a.yearsRemaining;

  const uvPhrase = uv >= 40 ? "strongly undervalued" : uv >= 20 ? "undervalued"
                 : uv > 0 ? "mildly undervalued" : "not undervalued";
  const acqPhrase = acq >= 70 ? "highly gettable" : acq >= 45 ? "gettable"
                  : acq >= 25 ? "hard to get" : "locked away";

  const parts = [];
  if (yrs === 0) parts.push("contract expires this window");
  else if (yrs === 1) parts.push("final contract year");
  if (p.hasAgent === "No") parts.push("unrepresented");
  if (a.feeComp >= 0.65) parts.push("modest fee");
  const topDriver = parts.length ? parts.join(", ") : "no dominant access driver";

  let summary;
  if (uv <= 0) {
    summary = "Deal 0: not undervalued (UV " + fmtSigned(uv)
            + ") -- excluded from call list regardless of acquirability.";
  } else {
    summary = "Deal " + Math.round(deal) + ": " + uvPhrase + " (UV " + fmtSigned(uv)
            + ") x " + acqPhrase + " (" + Math.round(acq) + "/100) -- " + topDriver + ".";
  }

  const ce = p.contractExpires;
  let contractTxt;
  if (yrs === null) contractTxt = "Contract year unknown -- assumed two years remaining";
  else if (yrs === 0) contractTxt = "Contract expires this window (" + ce + ") -- free-transfer territory";
  else if (yrs === 1) contractTxt = "Final contract year (expires " + ce + ") -- selling club under pressure";
  else if (yrs === 2) contractTxt = "Two years remaining (" + ce + ") -- club holds leverage";
  else contractTxt = "Under contract to " + ce + " -- locked down";

  const repTxt = p.hasAgent === "No" ? "Unrepresented -- direct club/federation route"
               : p.hasAgent === "Yes" ? "Agented -- approach runs through representation"
               : "Representation unknown -- likely approachable at this level";
  const feeBand = a.feeComp >= 0.65 ? "high" : a.feeComp >= 0.40 ? "moderate" : "low";
  const feeTxt = "Est. fee EUR " + groupThousands(p.displayMarketValue) + " -- " + feeBand + " feasibility";
  const invLS = clamp01((LS_MAX - p.leagueStrength) / LS_SPAN);
  const levBand = invLS >= 0.67 ? "little" : invLS >= 0.33 ? "moderate" : "strong";
  const leagueTxt = "Tier " + p.tier + " seller -- " + levBand + " holding leverage";

  const drivers = [
    {key: "contractComp", label: "Contract window", value: a.contractComp, text: contractTxt},
    {key: "repComp", label: "Representation", value: a.repComp, text: repTxt},
    {key: "feeComp", label: "Fee feasibility", value: a.feeComp, text: feeTxt},
    {key: "leagueFriction", label: "League friction", value: a.leagueFriction, text: leagueTxt},
  ];

  const notes = [];
  if (p.age <= 20 && yrs !== null && yrs <= 1) notes.push("Age " + p.age + ": club likely to fight re-signing");
  if (p.age < 18) notes.push("Under 18 -- international transfer barred (FIFA Art. 19); domestic route only");
  if (yrs === null) notes.push("Contract year unknown -- assumed two years remaining");
  if (p.lowSample) notes.push("Low sample (" + groupThousands(p.minutes) + " mins): blocked from the call list");
  if (p.marketValueEstimated) notes.push("Fee based on the model's value estimate, not a recorded market value");

  return {summary: summary, uvPhrase: uvPhrase, acqPhrase: acqPhrase,
          topDriver: topDriver, drivers: drivers, notes: notes};
}

function computeScores(players, w) {
  const total = w.ga + w.prog + w.def + w.age;
  const norm = total > 0 ? {
    ga: w.ga/total, prog: w.prog/total, def: w.def/total, age: w.age/total
  } : {ga:0, prog:0, def:0, age:0};

  // Factor 1/2/3 are position-conditional, mirroring the xlsx formulas:
  // goalkeepers use Shot-Stopping (saves minus a goals-conceded penalty, a
  // simplified PSxG+/- proxy), Distribution (pass completion %), and
  // Sweeper Actions/90 instead of the outfield GA/Prog/Def metrics -- see
  // classifySystem()'s comment block for the research this is grounded in.
  const withRates = players.map(p => {
    const isGK = p.position === "GK";
    const m90 = p.minutes ? p.minutes / 90 : 0;
    // Detailed, statistics-based per-90 breakdowns surfaced in the modal.
    const derived = isGK ? {
      savePct: (p.saves + p.goalsConceded) > 0 ? p.saves / (p.saves + p.goalsConceded) : 0,
      gcPer90: m90 ? p.goalsConceded / m90 : 0,
      savesPer90: m90 ? p.saves / m90 : 0,
      csRate: m90 ? (p.cleanSheets || 0) / m90 : 0,     // clean sheets per 90 (per match)
      sweepPer90: m90 ? (p.sweeperActions || 0) / m90 : 0,
      distributionPct: p.passCompletionPct || 0,
    } : {
      goalsPer90: m90 ? p.goals / m90 : 0,
      assistsPer90: m90 ? p.assists / m90 : 0,
      progPassPer90: m90 ? p.progPasses / m90 : 0,
      progCarryPer90: m90 ? p.progCarries / m90 : 0,
      tklIntPer90: m90 ? p.tklInt / m90 : 0,
      gaShare: (p.goals + p.assists) > 0 ? p.goals / (p.goals + p.assists) : 0,
    };
    return {
      ...p,
      ...derived,
      rawGaPer90: isGK
        ? (p.minutes ? (p.saves - 1.5 * p.goalsConceded) / p.minutes * 90 : 0)
        : (p.minutes ? (p.goals + p.assists) / p.minutes * 90 : 0),
      rawProgPer90: isGK
        ? (p.passCompletionPct || 0)
        : (p.minutes ? (p.progPasses + p.progCarries) / p.minutes * 90 : 0),
      rawDefPer90: isGK
        ? (p.minutes ? (p.sweeperActions || 0) / p.minutes * 90 : 0)
        : (p.minutes ? p.tklInt / p.minutes * 90 : 0),
    };
  });

  const byPos = {};
  withRates.forEach(p => { (byPos[p.position] ||= []).push(p); });

  // ---- pass 2: position-group minutes-weighted means ----------------------
  const posMeans = {};
  Object.keys(byPos).forEach(pos => {
    const peers = byPos[pos];
    const m = {
      ga: weightedMean(peers.map(x => [x.rawGaPer90, x.minutes])),
      prog: weightedMean(peers.map(x => [x.rawProgPer90, x.minutes])),
      def: weightedMean(peers.map(x => [x.rawDefPer90, x.minutes])),
      savePct: weightedMean(peers.map(x => [x.savePct || 0, x.minutes])),
      gc: weightedMean(peers.map(x => [x.gcPer90 || 0, x.minutes])),
      cs: weightedMean(peers.map(x => [x.csRate || 0, x.minutes])),
    };
    // Position-relative reference points for the value composite.
    m.refs = {ga: m.ga * POS_REF_MULT, prog: m.prog * POS_REF_MULT, def: m.def * POS_REF_MULT};
    posMeans[pos] = m;
  });

  // ---- pass 3: shrink rates, then value the player ------------------------
  withRates.forEach(p => {
    const pm = posMeans[p.position];
    const mins = p.minutes;
    p.gaPer90 = shrinkRate(p.rawGaPer90, mins, pm.ga);
    p.progPer90 = shrinkRate(p.rawProgPer90, mins, pm.prog);
    p.defPer90 = shrinkRate(p.rawDefPer90, mins, pm.def);
    p.shrinkWeight = shrinkWeight(mins);
    p.lowSample = mins < LOW_SAMPLE_MINUTES;
    p.leagueStrength = leagueStrength(p);
    p.ageValueFactor = ageValueFactor(p.age);

    const rates = p.position === "GK" ? {
      savePct: shrinkRate(p.savePct, mins, pm.savePct),
      gcPer90: shrinkRate(p.gcPer90, mins, pm.gc),
      csRate: shrinkRate(p.csRate, mins, pm.cs),
    } : {
      gaPer90: p.gaPer90, progPer90: p.progPer90, defPer90: p.defPer90,
    };
    p.qualityComposite = qualityComposite(p, rates, pm.refs);
    const est = estimateMarketValue(p, rates, pm.refs);
    const known = p.marketValue && p.marketValue > 0;
    p.estimatedMarketValue = est;
    p.displayMarketValue = known ? p.marketValue : est;
    p.marketValueEstimated = !known;
  });

  // ---- pass 4: percentiles + composite ------------------------------------
  const rankByPos = {};
  Object.keys(byPos).forEach(pos => {
    const peers = byPos[pos];
    rankByPos[pos] = {
      ga: percentileRanker(peers.map(x => x.gaPer90)),
      prog: percentileRanker(peers.map(x => x.progPer90)),
      def: percentileRanker(peers.map(x => x.defPer90)),
      youth: percentileRanker(peers.map(x => -x.age)),
    };
  });

  withRates.forEach(p => {
    const rk = rankByPos[p.position];
    p.gaPct = rk.ga(p.gaPer90);
    p.progPct = rk.prog(p.progPer90);
    p.defPct = rk.def(p.defPer90);
    p.youthPct = rk.youth(-p.age);
    // tierMult kept as an alias so existing consumers keep working; it is now
    // the continuous league-strength coefficient, not a 3-way bucket.
    p.tierMult = p.leagueStrength;
    p.performanceScore = (p.gaPct*norm.ga + p.progPct*norm.prog + p.defPct*norm.def + p.youthPct*norm.age) * p.leagueStrength;
    p.passCarryRatio = (p.progPasses + p.progCarries) ? p.progPasses / (p.progPasses + p.progCarries) : 0;
    const fit = classifySystem(p);
    p.systemFit = fit.label;
    p.systemNote = fit.note;
  });

  // ---- pass 5: undervalued gap, flags, explainability ---------------------
  const finalByPos = {};
  Object.keys(byPos).forEach(pos => {
    const peers = byPos[pos];
    finalByPos[pos] = {
      perf: percentileRanker(peers.map(x => x.performanceScore)),
      value: percentileRanker(peers.map(x => x.displayMarketValue)),
    };
  });

  withRates.forEach(p => {
    const rk = finalByPos[p.position];
    p.performancePct = rk.perf(p.performanceScore);
    // displayMarketValue, NOT the raw marketValue: ranking on the raw field
    // sorted every unknown-value player (marketValue = 0) to the bottom of the
    // value distribution, handing them a near-maximal undervalued gap and
    // flooding the High Priority list with players whose only distinguishing
    // feature was missing data.
    p.marketPct = rk.value(p.displayMarketValue);
    p.undervaluedScore = (p.performancePct - p.marketPct) * 100;

    const unrep = p.hasAgent === "No";
    if (p.undervaluedScore >= HP_THRESHOLD && !p.lowSample) {
      p.flag = unrep ? "High Priority - Unrepresented" : "High Priority";
    } else if (p.undervaluedScore >= WL_THRESHOLD || (p.undervaluedScore >= HP_THRESHOLD && p.lowSample)) {
      p.flag = unrep ? "Watchlist - Unrepresented" : "Watchlist";
    } else {
      p.flag = "";
    }

    p.explain = buildExplain(p);

    // Acquirability + Deal Score (needs displayMarketValue, leagueStrength,
    // and undervaluedScore, so it lives at the end of pass 5).
    const a = acquirability(p);
    p.acquirabilityScore = a.score;
    p.dealScore = dealScoreOf(p.undervaluedScore, a.score);
    p.hotProspect = p.dealScore >= HOT_DEAL_THRESHOLD && !p.lowSample;
    p.contractYearsRemaining = a.yearsRemaining;
    p.dealExplain = buildDealExplain(p, a);
  });

  return withRates;
}

/* ---------------------------------------------------------------------
   Rendering
--------------------------------------------------------------------- */
function flagClass(flag) {
  if (flag === "High Priority - Unrepresented") return "hp-unrep";
  if (flag === "High Priority") return "hp";
  if (flag === "Watchlist - Unrepresented") return "wl-unrep";
  if (flag === "Watchlist") return "wl";
  return "none";
}

function fmtMoney(v) {
  if (!v) return "--";
  return "€" + v.toLocaleString("en-US");
}

function populateCountryFilter() {
  const sel = document.getElementById("f-country");
  const countries = [...new Set(PLAYERS.map(p => p.country))].sort();
  countries.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c; opt.textContent = c;
    sel.appendChild(opt);
  });
}

/* Blank/garbage in either value box means "no bound on that side", not 0 --
   parseInt("") is NaN and NaN comparisons silently drop every row. */
function valueBound(id) {
  const el = document.getElementById(id);
  if (!el || el.value.trim() === "") return null;
  const n = Math.floor(Number(el.value));
  return Number.isFinite(n) && n >= 0 ? n : null;
}

function getFilters() {
  const agentVals = [...document.querySelectorAll(".agent-cb:checked")].map(cb => cb.value);
  return {
    search: document.getElementById("f-search").value.trim().toLowerCase(),
    position: document.getElementById("f-position").value,
    country: document.getElementById("f-country").value,
    tier: document.getElementById("f-tier").value,
    maxAge: parseInt(document.getElementById("f-age").value, 10),
    minValue: valueBound("f-value-min"),
    maxValue: valueBound("f-value-max"),
    agents: agentVals,
    shortlistOnly: document.getElementById("f-shortlist-only").checked,
  };
}

function applyFiltersAndSort(scored) {
  const f = getFilters();
  let rows = scored.filter(p => {
    if (f.search && !(p.name.toLowerCase().includes(f.search)
                      || p.club.toLowerCase().includes(f.search)
                      || p.country.toLowerCase().includes(f.search))) return false;
    if (f.position && p.position !== f.position) return false;
    if (f.country && p.country !== f.country) return false;
    if (f.tier && String(p.tier) !== f.tier) return false;
    if (p.age > f.maxAge) return false;
    // Band on displayMarketValue -- the figure in the table -- so the 1,250
    // players with no value on record are matched on their estimate instead
    // of on a raw 0 that would exclude them from every band.
    if (f.minValue !== null || f.maxValue !== null) {
      const v = p.displayMarketValue || 0;
      if (f.minValue !== null && v < f.minValue) return false;
      if (f.maxValue !== null && v > f.maxValue) return false;
    }
    if (!f.agents.includes(p.hasAgent)) return false;
    if (f.shortlistOnly && !isShortlisted(p)) return false;
    return true;
  });

  rows.sort((a, b) => {
    let av = a[sortState.key], bv = b[sortState.key];
    if (typeof av === "string") { av = av.toLowerCase(); bv = bv.toLowerCase(); }
    if (av < bv) return sortState.dir === "asc" ? -1 : 1;
    if (av > bv) return sortState.dir === "asc" ? 1 : -1;
    return 0;
  });

  return rows;
}

function latestDateAdded() {
  return PLAYERS.reduce((max, p) => (p.dateAdded && p.dateAdded > max) ? p.dateAdded : max, "");
}

function latestDateUpdated() {
  return PLAYERS.reduce((max, p) => (p.lastUpdated && p.lastUpdated > max) ? p.lastUpdated : max, "");
}

function renderTable() {
  if (apiMode) { renderTableApi(); return; }
  const scored = computeScores(PLAYERS, weights);
  const allRows = applyFiltersAndSort(scored);
  const total = allRows.length;
  const size = pageState.size === "all" ? Math.max(1, total) : pageState.size;
  const pages = Math.max(1, Math.ceil(total / size));
  if (pageState.page > pages) pageState.page = pages;
  if (pageState.page < 1) pageState.page = 1;
  const rows = pageState.size === "all"
    ? allRows
    : allRows.slice((pageState.page - 1) * size, pageState.page * size);
  renderRows(rows);
  renderStats({
    total: total,
    hp: allRows.filter(p => p.flag.startsWith("High Priority")).length,
    unrep: allRows.filter(p => p.flag.endsWith("Unrepresented")).length,
    avgAge: total ? (allRows.reduce((s, p) => s + p.age, 0) / total).toFixed(1) : "0",
    newCount: PLAYERS.filter(p => p.dateAdded === latestDateAdded()).length,
    refreshed: latestDateUpdated() || "--",
  });
  updatePager(total, pages);
  updateSortHeaders();
}

/* Server-side filter/sort/pagination (API mode). Falls back to offline mode
   permanently if the API disappears mid-session. */
let apiFetchSeq = 0;

function buildPlayersQuery(includePaging) {
  const f = getFilters();
  const params = new URLSearchParams();
  if (f.search) params.set("q", f.search);
  if (f.position) params.set("position", f.position);
  if (f.country) params.set("country", f.country);
  if (f.tier) params.set("tier", f.tier);
  params.set("maxAge", String(f.maxAge));
  if (f.minValue !== null) params.set("minValue", String(f.minValue));
  if (f.maxValue !== null) params.set("maxValue", String(f.maxValue));
  if (f.agents.length === 0) params.set("hasAgent", "__none__");
  else if (f.agents.length < 3) params.set("hasAgent", f.agents.join(","));
  if (f.shortlistOnly) {
    const ids = shortlistIds();
    params.set("ids", ids.length ? ids.join(",") : "0");
  }
  params.set("sort", sortState.key);
  params.set("dir", sortState.dir);
  if (weights.ga !== DEFAULT_WEIGHTS.ga || weights.prog !== DEFAULT_WEIGHTS.prog
      || weights.def !== DEFAULT_WEIGHTS.def || weights.age !== DEFAULT_WEIGHTS.age) {
    params.set("wGa", String(weights.ga));
    params.set("wProg", String(weights.prog));
    params.set("wDef", String(weights.def));
    params.set("wAge", String(weights.age));
  }
  if (includePaging) {
    params.set("page", String(pageState.page));
    params.set("pageSize", String(pageState.size === "all" ? API_ALL_PAGE_SIZE : pageState.size));
  }
  return params;
}

async function renderTableApi() {
  const seq = ++apiFetchSeq;
  let data;
  try {
    const res = await apiFetch("/api/players?" + buildPlayersQuery(true).toString());
    if (!res.ok) throw new Error("HTTP " + res.status);
    data = await res.json();
  } catch (e) {
    setApiMode(false);   // API dropped -- degrade gracefully to embedded data
    renderTable();
    return;
  }
  if (seq !== apiFetchSeq) return;  // a newer request superseded this one
  const pages = Math.max(1, Math.ceil(data.total / data.pageSize));
  if (pageState.page > pages) pageState.page = pages;
  renderRows(data.items);
  renderStats({
    total: data.total,
    hp: data.summary.highPriority,
    unrep: data.summary.unrepresented,
    avgAge: data.summary.avgAge,
    newCount: apiMeta ? apiMeta.newThisWeek : 0,
    refreshed: apiMeta ? apiMeta.lastUpdated : "--",
  });
  updatePager(data.total, pages);
  updateSortHeaders();
}

function renderStats(s) {
  document.getElementById("stat-count").textContent = s.total;
  document.getElementById("stat-hp").textContent = s.hp;
  document.getElementById("stat-unrep").textContent = s.unrep;
  document.getElementById("stat-avg-age").textContent = s.avgAge;
  document.getElementById("stat-new").textContent = s.newCount;
  document.getElementById("stat-refreshed").textContent = s.refreshed;
  renderInsights();
}

/* ---------------------------------------------------------------------
   RevOps Insights -- three live panels that reframe this dataset the way a
   revenue-operations analyst would read a CRM:
     1. Data Health  -- a data-quality "scan" of the whole database
                        (completeness, missing values, unknown representation,
                        stale records, duplicate-review candidates) + a grade.
     2. Pipeline Funnel -- the flag tiers as pipeline stages with stage-to-
                        stage conversion, computed over the current filtered view.
     3. Routing Engine -- the explicit contact-routing rules the app applies,
                        with a live count of how many players hit each rule.
   All computed client-side from the embedded dataset, so they work in both
   API and offline mode and stay correct as filters change.
--------------------------------------------------------------------- */
function letterGrade(pct) {
  if (pct >= 85) return {g: "A", cls: "grade-a"};
  if (pct >= 70) return {g: "B", cls: "grade-b"};
  return {g: "C", cls: "grade-c"};
}

function computeDataHealth(all) {
  const n = all.length || 1;
  const missingMV = all.filter(p => !p.marketValue || p.marketValue <= 0).length;
  const unknownAgent = all.filter(p => p.hasAgent === "Unknown").length;
  const missingEmail = all.filter(p => !p.clubContactEmail).length;
  // stale = not updated within 30 days of the newest lastUpdated in the set
  const latest = all.reduce((m, p) => (p.lastUpdated && p.lastUpdated > m) ? p.lastUpdated : m, "");
  const latestMs = latest ? Date.parse(latest) : Date.now();
  const stale = all.filter(p => {
    if (!p.lastUpdated) return true;
    return (latestMs - Date.parse(p.lastUpdated)) > 30 * 864e5;
  }).length;
  // duplicate-review candidates = the same full name on more than one record
  const nameCounts = {};
  all.forEach(p => { nameCounts[p.name] = (nameCounts[p.name] || 0) + 1; });
  const dupeRecords = Object.values(nameCounts).filter(c => c > 1).reduce((s, c) => s + c, 0);
  // completeness dimensions (each 0..1, higher = healthier)
  const dims = [
    1 - missingMV / n,
    1 - unknownAgent / n,
    1 - missingEmail / n,
    1 - stale / n,
    1 - dupeRecords / n,
  ];
  const score = Math.round((dims.reduce((a, b) => a + b, 0) / dims.length) * 100);
  return { n, missingMV, unknownAgent, missingEmail, stale, dupeRecords, score };
}

function pct(n, d) { return d ? Math.round((n / d) * 100) : 0; }

function renderInsights() {
  const scoredAll = computeScores(PLAYERS, weights);
  const view = applyFiltersAndSort(scoredAll); // current filtered view
  const vN = view.length;

  /* ---- 1. Data Health (full database) ---- */
  const h = computeDataHealth(scoredAll);
  const grade = letterGrade(h.score);
  // mirror the grade into the summary-bar "data confidence" chip
  const gcol = grade.g === "A" ? "var(--accent)" : grade.g === "B" ? "var(--amber)" : "var(--danger)";
  const hchip = document.getElementById("stat-health");
  if (hchip) { hchip.textContent = h.score + "% " + grade.g; hchip.style.color = gcol; }
  const row = (label, count, flagInvert) => {
    const p = pct(count, h.n);
    // for these metrics a HIGH count is bad, so color accordingly
    const bad = p >= 20;
    const color = bad ? "var(--danger)" : (p >= 8 ? "var(--amber)" : "var(--accent)");
    return `<div class="health-row">
      <span class="hr-label">${label}</span>
      <span class="hr-track"><span class="hr-fill" style="width:${Math.min(100,p)}%;background:${color}"></span></span>
      <span class="hr-val">${count.toLocaleString("en-US")}</span>
    </div>`;
  };
  document.getElementById("ins-health").innerHTML = `
    <h3>Data Health Scan <span class="pill-score ${grade.cls}">${grade.g} &middot; ${h.score}%</span></h3>
    <div class="health-gauge"><span class="big ${grade.cls}">${h.score}%</span><span class="lbl">overall completeness &middot; ${h.n.toLocaleString("en-US")} records scanned</span></div>
    ${row("Missing market value", h.missingMV)}
    ${row("Unknown representation", h.unknownAgent)}
    ${row("Missing club contact", h.missingEmail)}
    ${row("Stale (>30d no update)", h.stale)}
    ${row("Duplicate-review candidates", h.dupeRecords)}
  `;

  /* ---- 2. Pipeline Funnel (current view) ---- */
  const s0 = vN;
  const s1 = view.filter(p => p.flag && p.flag.length).length;           // any flag (Watchlist+)
  const s2 = view.filter(p => p.flag && p.flag.startsWith("High Priority")).length;
  const s3 = view.filter(p => p.flag === "High Priority - Unrepresented").length;
  const stages = [
    { name: "All in view", count: s0, cls: "f0", prev: null },
    { name: "Flagged (Watchlist+)", count: s1, cls: "f1", prev: s0 },
    { name: "High Priority", count: s2, cls: "f2", prev: s1 },
    { name: "Priority & Unrepresented", count: s3, cls: "f3", prev: s2 },
  ];
  const maxC = Math.max(s0, 1);
  document.getElementById("ins-funnel").innerHTML = `
    <h3>Pipeline Funnel <span class="pill-score" style="color:var(--muted)">${vN.toLocaleString("en-US")} in view</span></h3>
    ${stages.map(st => {
      const w = Math.max(6, Math.round((st.count / maxC) * 100));
      const conv = st.prev != null ? ` &middot; ${pct(st.count, st.prev)}% of prev` : "";
      return `<div class="funnel-stage">
        <div class="funnel-meta">${st.name}${conv}</div>
        <div class="funnel-bar-row"><div class="funnel-bar ${st.cls}" style="width:${w}%">${st.count.toLocaleString("en-US")}</div></div>
      </div>`;
    }).join("")}
  `;

  /* ---- 3. Routing Engine (current view) ---- */
  const minors = view.filter(p => p.age < 18).length;
  const agented = view.filter(p => p.age >= 18 && p.hasAgent === "Yes").length;
  const direct = vN - minors - agented;
  const rule = (whenHtml, count, thenTxt) => `
    <div class="route-rule">
      <div class="rr-top"><span class="rr-when">IF ${whenHtml}</span><span class="rr-count">${count.toLocaleString("en-US")}</span></div>
      <div class="rr-then">&rarr; ${thenTxt}</div>
    </div>`;
  document.getElementById("ins-routing").innerHTML = `
    <h3>Routing Engine <span class="pill-score" style="color:var(--muted)">${vN.toLocaleString("en-US")} routed</span></h3>
    ${rule("age &lt; 18 <b>(minor)</b>", minors, "Club youth/academy office only")}
    ${rule("has agent = <b>Yes</b>", agented, "Route through the player's agent")}
    ${rule("<b>otherwise</b>", direct, "Club sporting director / first-team office")}
  `;
}

function updatePager(total, pages) {
  document.getElementById("page-info").textContent = "Page " + pageState.page + " of " + pages;
  document.getElementById("page-prev").disabled = pageState.page <= 1;
  document.getElementById("page-next").disabled = pageState.page >= pages;
}

/* One row's markup. Kept pure (player -> HTML string) so the whole table can be
   built as a single string and handed to the parser in one go. */
function rowHtml(p, idx, newestBatch) {
  const isNew = p.dateAdded === newestBatch;
  const starred = isShortlisted(p);
  const compareChecked = compareSet.has(playerKey(p)) ? "checked" : "";
  return `<tr tabindex="0" data-idx="${idx}">
      <td><button class="star-btn ${starred ? 'saved' : ''}" title="Toggle shortlist">${starred ? '★' : '☆'}</button></td>
      <td><input type="checkbox" class="compare-cb" title="Add to comparison" ${compareChecked}></td>
      <td class="name">${p.name}${isNew ? '<span class="new-badge">NEW</span>' : ''}</td>
      <td>${p.position}</td>
      <td>${p.country}</td>
      <td>${p.tier}</td>
      <td>${p.age}</td>
      <td>${p.marketValueEstimated ? `<span title="Estimated -- no value on record" style="color:var(--amber)">${fmtMoney(p.displayMarketValue)} <span style="font-size:9px;">est</span></span>` : fmtMoney(p.marketValue)}</td>
      <td><span class="agent-tag ${p.hasAgent.toLowerCase()}">${p.hasAgent}</span></td>
      <td>${p.contractExpires}</td>
      <td class="uv-score ${p.undervaluedScore >= 0 ? 'uv-pos' : 'uv-neg'}">${p.undervaluedScore.toFixed(1)}</td>
      <td>${p.flag ? `<span class="badge ${flagClass(p.flag)}">${p.flag}</span>` : `<span class="badge none">--</span>`}</td>
    </tr>`;
}

/* Row interaction is delegated to the tbody and bound exactly once. The old
   code attached four listeners to every row and appended each <tr> to the live
   table one at a time; at 5,000 rows that meant 20,000 listeners and 5,000
   separate insertions, and it locked the tab for ~10 seconds. Delegation also
   means a re-render costs nothing in listener setup. */
let rowEventsBound = false;

function rowPlayer(el) {
  const tr = el.closest("tr[data-idx]");
  return tr ? currentRows[Number(tr.dataset.idx)] : null;
}

function bindRowEvents(tbody) {
  if (rowEventsBound) return;
  rowEventsBound = true;

  tbody.addEventListener("click", e => {
    const p = rowPlayer(e.target);
    if (!p) return;
    if (e.target.closest(".star-btn")) {
      toggleShortlist(p);
      renderTable();
      return;
    }
    if (e.target.closest(".compare-cb")) return;  // the change handler owns this
    openModal(p);
  });

  tbody.addEventListener("change", e => {
    const cb = e.target.closest(".compare-cb");
    if (!cb) return;
    const p = rowPlayer(cb);
    if (!p) return;
    const pk = playerKey(p);
    if (cb.checked) {
      if (compareSet.size >= COMPARE_MAX) {
        cb.checked = false;
        alert("You can compare up to " + COMPARE_MAX + " players at once. Uncheck one first.");
        return;
      }
      compareSet.add(pk);
    } else {
      compareSet.delete(pk);
    }
    updateCompareBar();
  });
}

function renderRows(rows) {
  const tbody = document.getElementById("table-body");

  document.getElementById("empty-state").style.display = rows.length ? "none" : "block";
  document.getElementById("player-table").style.display = rows.length ? "table" : "none";

  const newestBatch = latestDateAdded();
  currentRows = rows;
  kbIndex = -1;

  bindRowEvents(tbody);
  // One string, one parse, one reflow -- the whole point of the rewrite.
  tbody.innerHTML = rows.map((p, i) => rowHtml(p, i, newestBatch)).join("");
}

/* ---------------------------------------------------------------------
   CSV export. buildCsv() is a pure function (rows -> CSV string with
   RFC-4180 quoting) so it's directly testable; the two export buttons
   feed it the current filtered+sorted view or the shortlist and trigger
   a Blob download.
--------------------------------------------------------------------- */
const CSV_COLUMNS = ["name","position","country","tier","age","marketValue","hasAgent",
                     "contractExpires","undervaluedScore","flag","club","league",
                     "systemFit","displayMarketValue","marketValueEstimated"];

function csvEscape(v) {
  if (v === null || v === undefined) v = "";
  v = String(v);
  return /[",\\n\\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
}

function buildCsv(rows) {
  const lines = [CSV_COLUMNS.join(",")];
  rows.forEach(p => {
    lines.push(CSV_COLUMNS.map(c => {
      let v = p[c];
      if (c === "undervaluedScore" && typeof v === "number") v = v.toFixed(1);
      if (typeof v === "boolean") v = v ? "yes" : "no";
      return csvEscape(v);
    }).join(","));
  });
  return lines.join("\\n");
}

function buildViewCsv() {
  return buildCsv(applyFiltersAndSort(computeScores(PLAYERS, weights)));
}

function buildShortlistCsv() {
  return buildCsv(computeScores(PLAYERS, weights).filter(p => isShortlisted(p)));
}

function downloadCsv(filename, text) {
  try {
    const blob = new Blob([text], { type: "text/csv;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  } catch (e) {
    alert("CSV export isn't supported in this browser.");
  }
}

async function exportViewCsv() {
  if (!apiMode) { downloadCsv("scouting_view.csv", buildViewCsv()); return; }
  try {
    const params = buildPlayersQuery(false);
    params.set("page", "1");
    params.set("pageSize", String(API_ALL_PAGE_SIZE));
    const res = await apiFetch("/api/players?" + params.toString());
    const data = await res.json();
    downloadCsv("scouting_view.csv", buildCsv(data.items));
  } catch (e) {
    downloadCsv("scouting_view.csv", buildViewCsv());  // offline fallback
  }
}

async function exportShortlistCsv() {
  if (!apiMode) { downloadCsv("scouting_shortlist.csv", buildShortlistCsv()); return; }
  try {
    const ids = shortlistIds();
    const params = new URLSearchParams();
    params.set("ids", ids.length ? ids.join(",") : "0");
    params.set("page", "1");
    params.set("pageSize", String(API_ALL_PAGE_SIZE));
    params.set("sort", "undervaluedScore");
    params.set("dir", "desc");
    const res = await apiFetch("/api/players?" + params.toString());
    const data = await res.json();
    downloadCsv("scouting_shortlist.csv", buildCsv(data.items));
  } catch (e) {
    downloadCsv("scouting_shortlist.csv", buildShortlistCsv());
  }
}

function updateSortHeaders() {
  document.querySelectorAll("#player-table thead th").forEach(th => {
    th.classList.remove("sorted");
    th.removeAttribute("data-dir");
    if (th.dataset.key === sortState.key) {
      th.classList.add("sorted");
      th.setAttribute("data-dir", sortState.dir === "asc" ? "▲" : "▼");
    }
  });
}

function openModal(p) {
  document.getElementById("m-name").textContent = p.name;
  document.getElementById("m-sub").textContent = `${p.position} · ${p.club} · ${p.league} (Tier ${p.tier}) · ${p.country}`;

  const pk = playerKey(p);
  activeModalPlayerKey = pk;
  activeModalPlayer = p;
  const starBtn = document.getElementById("modal-star-btn");
  function syncStarBtn() {
    const starred = isShortlisted(p);
    starBtn.textContent = starred ? "★ In Shortlist" : "☆ Add to Shortlist";
    starBtn.className = "modal-star-btn" + (starred ? " saved" : "");
  }
  syncStarBtn();
  starBtn.onclick = () => { toggleShortlist(p); syncStarBtn(); renderTable(); };

  const notesText = notesStore[pk] || "";
  document.getElementById("m-notes-text").value = notesText;
  document.getElementById("m-notes-hint").textContent =
    notesText ? "Saved locally in your browser." : "Not saved yet -- notes save automatically as you type (this device only).";
  // Logged in against the API: prefer the server copy of the note.
  if (apiMode && authToken && p.id !== undefined) {
    apiFetch("/api/me/notes/" + p.id).then(r => r.ok ? r.json() : null).then(d => {
      if (d && activeModalPlayerKey === pk && d.text) {
        document.getElementById("m-notes-text").value = d.text;
        notesStore[pk] = d.text;
        saveNotes();
        document.getElementById("m-notes-hint").textContent = "Synced with your account on the server.";
      }
    }).catch(() => {});
  }

  const mvPill = p.marketValueEstimated
    ? `${fmtMoney(p.displayMarketValue)} (est.)`
    : fmtMoney(p.marketValue);
  document.getElementById("m-pills").innerHTML = `
    <span class="pill">Age ${p.age}</span>
    <span class="pill">${p.minutes} min</span>
    <span class="pill">${mvPill}</span>
    <span class="pill">Agent: ${p.hasAgent}</span>
    <span class="pill">Contract to ${p.contractExpires}</span>
    <span class="pill">Added ${p.dateAdded}</span>
    <span class="pill">Updated ${p.lastUpdated}</span>
  `;

  // Live market value graph -- history trends into the current (or estimated)
  // value, with the latest point marked live because the dataset refreshes weekly.
  const mvCurrent = p.displayMarketValue || 0;
  const history = marketHistory(p, mvCurrent);
  const first = history[0], last = history[history.length - 1];
  const deltaPct = first > 0 ? ((last - first) / first) * 100 : 0;
  const up = deltaPct >= 0;
  document.getElementById("m-market").innerHTML = `
    <h4>Market Value Trend</h4>
    <div class="market-head">
      <div class="market-current">${fmtMoney(mvCurrent)}${p.marketValueEstimated ? '<span class="mv-est-tag">ESTIMATED</span>' : ''}</div>
      <div class="market-delta ${up ? 'up' : 'down'}">${up ? '&#9650;' : '&#9660;'} ${Math.abs(deltaPct).toFixed(1)}% over ~15 mo</div>
    </div>
    ${renderMarketChart(history)}
    <div class="market-live"><span class="live-dot"></span>Live -- latest point updates with the weekly database refresh</div>
    ${p.marketValueEstimated
      ? '<div class="market-note">No market value on record for this player, so the engine estimated one from their stats, league tier, position, and age. The trend line is modeled around that estimate.</div>'
      : '<div class="market-note">Illustrative value history modeled around the current sample value -- not a real transfer-market feed.</div>'}
  `;

  const isGK = p.position === "GK";
  const bars = isGK ? [
    ["Shot-Stopping /90 (saves minus goals-conceded penalty, percentile vs. peer GKs)", p.gaPct, p.gaPer90.toFixed(2)],
    ["Distribution (pass completion %)", p.progPct, p.progPer90.toFixed(1) + "%"],
    ["Sweeper actions /90 (defensive actions outside the box)", p.defPct, p.defPer90.toFixed(2)],
    ["Youth factor (younger = higher)", p.youthPct, p.age],
    ["Overall performance percentile", p.performancePct, p.performanceScore.toFixed(3)],
    ["Market visibility percentile", p.marketPct, fmtMoney(p.marketValue)],
  ] : [
    ["Goals+Assists /90 (percentile vs. peers at position)", p.gaPct, p.gaPer90.toFixed(2)],
    ["Progressive actions /90", p.progPct, p.progPer90.toFixed(2)],
    ["Defensive actions /90", p.defPct, p.defPer90.toFixed(2)],
    ["Youth factor (younger = higher)", p.youthPct, p.age],
    ["Overall performance percentile", p.performancePct, p.performanceScore.toFixed(3)],
    ["Market visibility percentile", p.marketPct, fmtMoney(p.marketValue)],
  ];
  document.getElementById("m-bars").innerHTML = bars.map(([label, pct, raw]) => `
    <div class="bar-block">
      <div class="bar-label"><span>${label}</span><span>${(pct*100).toFixed(0)}% &nbsp;(${raw})</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${(pct*100).toFixed(1)}%"></div></div>
    </div>
  `).join("");

  // Detailed, statistics-based evaluation grid (raw numbers behind the
  // percentiles). Goalkeepers get their own keeper-specific stat set.
  const num = (v, d) => (v === undefined || v === null || isNaN(v)) ? "--" : (d === 0 ? Math.round(v).toLocaleString("en-US") : v.toFixed(d));
  const statCells = isGK ? [
    [num(p.savePct * 100, 1) + "%", "Save % (saves / shots on target faced)"],
    [num(p.savesPer90, 2), "Saves per 90"],
    [num(p.gcPer90, 2), "Goals conceded per 90"],
    [num(p.distributionPct, 1) + "%", "Pass completion (distribution)"],
    [num(p.sweepPer90, 2), "Sweeper actions per 90 (outside box)"],
    [num(p.csRate, 2), "Clean sheets per 90"],
    [num(p.cleanSheets, 0), "Clean sheets (total)"],
    [num(p.saves, 0), "Saves (total)"],
    [num(p.minutes, 0), "Minutes played"],
  ] : [
    [num(p.goalsPer90, 2), "Goals per 90"],
    [num(p.assistsPer90, 2), "Assists per 90"],
    [num(p.gaPer90, 2), "Goals + assists per 90"],
    [num(p.progPassPer90, 2), "Progressive passes per 90"],
    [num(p.progCarryPer90, 2), "Progressive carries per 90"],
    [num(p.tklIntPer90, 2), "Tackles + interceptions per 90"],
    [num(p.gaShare * 100, 0) + "%", "Share of G+A that are goals"],
    [num(p.goals + p.assists, 0), "Goal contributions (total)"],
    [num(p.minutes, 0), "Minutes played"],
  ];
  document.getElementById("m-stats").innerHTML = `
    <h4>${isGK ? "Goalkeeper Statistics" : "Statistics"} &mdash; per-90 &amp; totals</h4>
    <div class="stat-grid">
      ${statCells.map(([v, l]) => `<div class="stat-cell"><div class="sc-val">${v}</div><div class="sc-label">${l}</div></div>`).join("")}
    </div>
  `;

  const gapDesc = p.undervaluedScore >= 0
    ? "performs better than the market currently prices them"
    : "is currently priced above what their underlying performance supports";

  // Model transparency: every factor's raw per-90 -> percentile -> weight ->
  // contribution, the tier multiplier, and the final formula with this
  // player's actual numbers substituted in.
  const twTotal = weights.ga + weights.prog + weights.def + weights.age;
  const tw = twTotal > 0
    ? { ga: weights.ga / twTotal, prog: weights.prog / twTotal, def: weights.def / twTotal, age: weights.age / twTotal }
    : { ga: 0, prog: 0, def: 0, age: 0 };
  const factorRows = isGK ? [
    ["Shot-stopping /90", p.gaPer90.toFixed(2), p.gaPct, tw.ga],
    ["Distribution (pass completion %)", p.progPer90.toFixed(1), p.progPct, tw.prog],
    ["Sweeper actions /90", p.defPer90.toFixed(2), p.defPct, tw.def],
    ["Youth (age " + p.age + ")", p.age, p.youthPct, tw.age],
  ] : [
    ["Goals + Assists /90", p.gaPer90.toFixed(2), p.gaPct, tw.ga],
    ["Progressive actions /90", p.progPer90.toFixed(2), p.progPct, tw.prog],
    ["Defensive actions /90", p.defPer90.toFixed(2), p.defPct, tw.def],
    ["Youth (age " + p.age + ")", p.age, p.youthPct, tw.age],
  ];
  const weightedSum = factorRows.reduce((s, r) => s + r[2] * r[3], 0);
  const uvPos = p.undervaluedScore >= 0;
  const factorsHtml = factorRows.map(([label, raw, pct, wgt]) => `
    <div class="calc-factor">
      <span class="calc-label">${label}<span class="cl-raw">(${raw})</span></span>
      <span class="calc-pct">${(pct * 100).toFixed(0)}%</span>
      <span class="calc-wgt">&times;${(wgt * 100).toFixed(0)}%</span>
      <span class="calc-barwrap"><span class="calc-barfill" style="width:${(pct * 100).toFixed(1)}%"></span></span>
    </div>`).join("");
  const transparencyHtml = `
    <div class="score-calc" id="m-transparency">
      <h4>How this score was calculated</h4>
      <div class="sc-sub">Every factor, fully transparent: raw stat &rarr; percentile vs. ${p.position} peers &rarr; weight &rarr; contribution. No black box.</div>
      <div class="calc-col-head"><span>Factor &nbsp;(raw)</span><span>Pctile</span><span>Weight</span></div>
      ${factorsHtml}
      <div class="calc-contribrow">
        <span class="calc-chip">Weighted sum <b>${weightedSum.toFixed(3)}</b></span>
        <span>&times;</span>
        <span class="calc-chip">League strength (tier ${p.tier}) <b>${p.leagueStrength.toFixed(3)}</b></span>
        <span>=</span>
        <span class="calc-chip">Performance <b>${(p.performancePct * 100).toFixed(0)}th pct</b></span>
      </div>
      <div class="calc-formula">
        <span class="cf-eq">Performance <b>${(p.performancePct * 100).toFixed(0)}th</b> &minus; Market visibility <b>${(p.marketPct * 100).toFixed(0)}th</b> percentile</span>
        <span class="cf-result ${uvPos ? 'cf-pos' : 'cf-neg'}">${uvPos ? '+' : ''}${p.undervaluedScore.toFixed(1)}</span>
        <span class="cf-lbl">Undervalued Score${p.flag ? ' &middot; ' + p.flag : ''}</span>
      </div>
      <div class="calc-note">A positive score means the player performs better than the market currently values them${p.marketValueEstimated ? ". No market value is on record here, so the market percentile uses the model's estimate. Ranking the raw 0 instead would place every unknown-value player at the bottom of the market and hand them an artificially high score." : "."}</div>
    </div>`;

  // Explainability: the one-line "why" plus every caveat the model knows about,
  // so a flag is never an unexplained verdict.
  //
  // The list endpoint omits explain/dealExplain -- together they were 59% of a
  // full-roster response and only this modal reads them. Rebuild them here from
  // fields that do ship; offline mode has already computed them, and the cache
  // on the player object means reopening the same modal costs nothing.
  const ex = p.explain || (p.explain = buildExplain(p));
  const exNotesHtml = ex && ex.notes.length
    ? `<ul class="ex-notes">${ex.notes.map(n => `<li>${n}</li>`).join("")}</ul>`
    : "";
  const explainHtml = ex ? `
    <div class="ex-box">
      <div class="ex-summary">${ex.summary}</div>
      <div class="ex-chips">
        <span class="ex-chip">Output <b>${ex.drivers[0].pct}th</b></span>
        <span class="ex-chip">Value <b>${ex.drivers[1].pct}th</b></span>
        <span class="ex-chip">Age <b>${ex.age}</b> <span class="ex-dim">${ex.ageBand}</span></span>
        <span class="ex-chip${ex.lowSample ? ' ex-warn' : ''}">Minutes <b>${groupThousands(ex.minutes)}</b>${ex.lowSample ? ' <span class="ex-dim">low sample</span>' : ''}</span>
        <span class="ex-chip">League strength <b>${ex.leagueStrength.toFixed(3)}</b></span>
      </div>
      ${exNotesHtml}
    </div>` : "";

  // Deal Score box: undervaluation x acquirability, with the access drivers.
  // Same on-demand rebuild as explain above; acquirability() is a pure function
  // of contract, representation, value and league, all of which ship in the list.
  const dx = p.dealExplain || (p.dealExplain = buildDealExplain(p, acquirability(p)));
  const dealNotesHtml = dx && dx.notes.length
    ? `<ul class="ex-notes">${dx.notes.map(n => `<li>${n}</li>`).join("")}</ul>`
    : "";
  const dealHtml = dx ? `
    <div class="ex-box${p.hotProspect ? ' deal-hot' : ''}">
      <div class="ex-summary">${p.hotProspect ? '&#128293; Hot Prospect &middot; ' : ''}${dx.summary}</div>
      <div class="ex-chips">
        <span class="ex-chip">Deal <b>${Math.round(p.dealScore)}</b></span>
        <span class="ex-chip">Acquirability <b>${Math.round(p.acquirabilityScore)}</b>/100</span>
        ${dx.drivers.map(d => `<span class="ex-chip" title="${d.text}">${d.label} <b>${d.value.toFixed(2)}</b></span>`).join("")}
      </div>
      <div class="ex-drivers">${dx.drivers.map(d => `<div class="ex-driver-line">${d.text}</div>`).join("")}</div>
      ${dealNotesHtml}
    </div>` : "";

  document.getElementById("m-explain").innerHTML = `
    <b>Undervalued Score: ${p.undervaluedScore.toFixed(1)}</b> -- this player ${gapDesc}
    within their position group. ${p.flag ? `Flagged as <b>${p.flag}</b>.` : "Not currently flagged at the selected thresholds."}
    ${p.hasAgent === "No" ? " No agent on record -- see the Contact &amp; Verification section below before reaching out." : ""}
    ${explainHtml}
    ${dealHtml}
    ${transparencyHtml}
  `;

  const drivers = fitBreakdown(p);
  const driversHtml = drivers.map(d => `
    <div class="fit-driver ${d.key ? 'key' : ''}">
      <span class="fd-label">${d.label}${d.key ? ' &#9733;' : ''}</span>
      <span class="fd-track"><span class="fd-fill" style="width:${d.pct}%"></span></span>
      <span class="fd-val">${d.pct}%</span>
    </div>`).join("");
  const keyDrivers = drivers.filter(d => d.key).map(d => d.label);
  const whyLine = keyDrivers.length
    ? `Why this system: the profile is driven by ${keyDrivers.join(" + ").toLowerCase()} (starred above), which is what tips it into <b>${p.systemFit}</b>.`
    : `Why this system: no single trait dominates, so the profile reads as balanced and flexible rather than specialized.`;
  document.getElementById("m-system").innerHTML = `
    <h4>Tactical System Fit</h4>
    <div class="system-badge">${p.systemFit}</div>
    <div class="system-note">${p.systemNote}</div>
    <div class="fit-breakdown">
      <h5>Breakdown -- percentile drivers (vs. peers at this position)</h5>
      ${driversHtml}
      <div class="system-note" style="margin-top:8px;">${whyLine}</div>
    </div>
  `;

  const tmUrl = transfermarktSearchUrl(p.name);
  const isMinor = p.age < 18;
  document.getElementById("m-contact").innerHTML = `
    <h4>Contact &amp; Verification</h4>
    <div class="contact-row">
      <span class="label">Club contact (official)</span>
      <a href="mailto:${p.clubContactEmail}">${p.clubContactEmail}</a>
    </div>
    <div class="contact-row">
      <span class="label">Preferred route</span>
      <span>${p.contactRoute}</span>
    </div>
    <div class="contact-row">
      <span class="label">Verify age / identity</span>
      <a href="${tmUrl}" target="_blank" rel="noopener noreferrer">Search Transfermarkt &#8599;</a>
    </div>
    <div class="contact-row">
      <span class="label">Also check</span>
      <span>${p.federationRegistry}</span>
    </div>
    ${isMinor ? `<div class="minor-warning">This player is ${p.age} -- a minor. Contact the club's youth/academy office only. Do not attempt to reach the player directly.</div>` : ""}
    <div class="verify-note">Club email is an illustrative sample format, not a verified address -- confirm it on the club's official website before use. The Transfermarkt link runs a live search rather than a fixed profile, so it never misattributes this sample data to a real person.</div>
  `;

  const targets = buildTransferTargets(p);
  document.getElementById("m-transfer").innerHTML = `
    <h4>Realistic Transfer Targets</h4>
    ${targets.map(t => `
      <div class="transfer-item">
        <div class="transfer-rank">${t.rank}</div>
        <div class="transfer-main">
          <div class="transfer-club">${t.club} <span class="move-type-badge ${t.moveType}">${t.moveTypeLabel}</span></div>
          <div class="transfer-meta">${t.country} &middot; ${t.tierLabel}</div>
          <div class="transfer-contact">
            ${t.contactEmail ? `<a href="mailto:${t.contactEmail}">${t.contactEmail}</a>` : "Contact email not available for this country"}
            ${t.federation ? ` &middot; <span class="transfer-federation">${t.federation}</span>` : ""}
          </div>
        </div>
        <div class="transfer-fit">
          <b>${t.fit}%</b> fit
          <div class="transfer-fit-track"><div class="transfer-fit-fill" style="width:${t.fit}%"></div></div>
        </div>
      </div>
    `).join("")}
    <div class="transfer-note">Illustrative destinations generated from the same sample-data pools as the rest of this dataset, along realistic scouting corridors for ${p.country} -- not real clubs' actual interest. Fit % blends performance percentile, the Undervalued Score gap, and age. Contact emails are generated in the same illustrative format as the player's own club contact (info@[club-name].[country domain]) -- not verified addresses. Confirm on the club's official website before reaching out, same as any contact in this app.</div>
  `;

  document.getElementById("modal-overlay").classList.add("open");
}

function closeModal() {
  document.getElementById("modal-overlay").classList.remove("open");
}

/* ---------------------------------------------------------------------
   Wiring
--------------------------------------------------------------------- */
function syncWeightLabels() {
  document.getElementById("w-ga-val").textContent = weights.ga + "%";
  document.getElementById("w-prog-val").textContent = weights.prog + "%";
  document.getElementById("w-def-val").textContent = weights.def + "%";
  document.getElementById("w-age-val").textContent = weights.age + "%";
  const total = weights.ga + weights.prog + weights.def + weights.age;
  const totalEl = document.getElementById("weight-total");
  totalEl.textContent = `Total: ${total}% -- weights are normalized automatically`;
  totalEl.className = "weight-total " + (total === 100 ? "ok" : "off");
}

/* ---------------------------------------------------------------------
   Auth (API mode only). JWT stored in localStorage; on first login the
   browser-local shortlist is pushed to the server and merged with any
   shortlist already saved on the account.
--------------------------------------------------------------------- */
function loadAuth() {
  try {
    const saved = JSON.parse(localStorage.getItem(AUTH_KEY) || "null");
    if (saved && saved.token) { authToken = saved.token; authUser = saved.username; }
  } catch (e) { /* ignore */ }
}

function updateAuthUI() {
  const form = document.getElementById("auth-form");
  const logged = document.getElementById("auth-logged");
  const toggle = document.getElementById("account-toggle");
  if (!form || !logged) return;
  if (authToken) {
    form.style.display = "none";
    logged.style.display = "";
    document.getElementById("auth-user").textContent = authUser || "";
    if (toggle) toggle.innerHTML = "&#9679; " + (authUser || "Account") + " &#9662;";
    // NOTE: intentionally do NOT auto-close the dropdown here. When a user
    // signs in / creates an account we want the panel to stay open and show
    // the "Signed in as X" confirmation, otherwise success looks like nothing
    // happened. On initial page load the panel has no .open class anyway, so
    // it stays closed; it only becomes visible when the user opens it.
  } else {
    form.style.display = "";
    logged.style.display = "none";
    if (toggle) toggle.innerHTML = "&#128100; Sign in / Sign up";
  }
}

function setAuthStatus(msg, cls) {
  const el = document.getElementById("auth-status");
  if (el) { el.textContent = msg; el.className = "auth-status" + (cls ? " " + cls : ""); }
}

async function doAuth(path, actionLabel) {
  const username = document.getElementById("auth-username").value.trim();
  const password = document.getElementById("auth-password").value;
  if (!username || !password) { setAuthStatus("Enter a username and password first.", "err"); return; }
  setAuthStatus(actionLabel + "...", "");
  let data = {};
  try {
    const res = await fetch(API_BASE + path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    data = await res.json().catch(() => ({}));
    if (!res.ok) {
      setAuthStatus(typeof data.detail === "string" ? data.detail : (actionLabel + " failed."), "err");
      return;
    }
  } catch (e) {
    setAuthStatus("Could not reach the API server.", "err");
    return;
  }
  authToken = data.token;
  authUser = data.username;
  try { localStorage.setItem(AUTH_KEY, JSON.stringify({ token: authToken, username: authUser })); } catch (e) {}
  document.getElementById("auth-password").value = "";
  setAuthStatus("Signed in as " + authUser + ".", "ok");
  updateAuthUI();
  await mergeAndSyncShortlist();
  renderTable();
}

function logout() {
  authToken = null;
  authUser = null;
  try { localStorage.removeItem(AUTH_KEY); } catch (e) {}
  // Full reload so no player data remains on screen and the sign-in gate returns.
  location.reload();
}

/* Drop a token the server has stopped accepting -- expired past TOKEN_TTL_HOURS,
   or signed with a JWT_SECRET that has since been rotated. Without this the app
   stays "signed in" against a server that 401s every call, and the resulting
   empty table gets blamed on the filters.

   Deliberately not logout(): that reloads the page, and reloading on every 401
   turns one expired session into a refresh loop. Clearing in place lets the
   caller say what actually happened. */
function clearStaleAuth() {
  authToken = null;
  authUser = null;
  try { localStorage.removeItem(AUTH_KEY); } catch (e) {}
  setAuthStatus("Session expired -- please sign in again.", "err");
}

async function initApiMode(meta) {
  apiMeta = meta;
  setApiMode(true);
  try {
    const res = await apiFetch("/api/players/ids");
    const d = await res.json();
    (d.players || []).forEach(pl => {
      const k = pl.name + "|" + pl.country;
      keyToId[k] = pl.id;
      idToKey[pl.id] = k;
    });
  } catch (e) { /* id map unavailable -- shortlist sync degrades gracefully */ }
  loadAuth();
  updateAuthUI();
  if (authToken) await mergeAndSyncShortlist();
  renderTable();
}

function initEvents() {
  ["f-position","f-country","f-tier"].forEach(id => {
    document.getElementById(id).addEventListener("input", () => { pageState.page = 1; renderTable(); });
  });
  // Debounced like the search box: typing "120000" would otherwise fire a
  // render (and an API round-trip) on each of the six digits.
  let _valueTimer;
  ["f-value-min","f-value-max"].forEach(id => {
    document.getElementById(id).addEventListener("input", () => {
      clearTimeout(_valueTimer);
      _valueTimer = setTimeout(() => { pageState.page = 1; renderTable(); }, 250);
    });
  });
  // Debounce the free-text search so we don't recompute on every keystroke.
  let _searchTimer;
  document.getElementById("f-search").addEventListener("input", () => {
    clearTimeout(_searchTimer);
    _searchTimer = setTimeout(() => { pageState.page = 1; renderTable(); }, 180);
  });
  document.getElementById("f-age").addEventListener("input", e => {
    document.getElementById("f-age-val").textContent = e.target.value;
    pageState.page = 1;
    renderTable();
  });
  document.querySelectorAll(".agent-cb").forEach(cb => cb.addEventListener("change", () => { pageState.page = 1; renderTable(); }));
  document.getElementById("f-shortlist-only").addEventListener("change", () => { pageState.page = 1; renderTable(); });

  // Pagination + CSV export toolbar
  document.getElementById("page-prev").addEventListener("click", () => {
    if (pageState.page > 1) { pageState.page--; renderTable(); }
  });
  document.getElementById("page-next").addEventListener("click", () => {
    pageState.page++;
    renderTable();
  });
  document.getElementById("page-size").addEventListener("change", e => {
    const v = e.target.value;
    pageState.size = v === "all" ? "all" : parseInt(v, 10);
    pageState.page = 1;
    renderTable();
  });
  document.getElementById("export-view-btn").addEventListener("click", exportViewCsv);
  document.getElementById("export-shortlist-btn").addEventListener("click", exportShortlistCsv);

  document.getElementById("insights-head").addEventListener("click", () => {
    document.getElementById("insights").classList.toggle("collapsed");
  });

  // Auth (only visible in API mode) -- header dropdown
  const acctToggle = document.getElementById("account-toggle");
  const acctPanel = document.getElementById("account-panel");
  acctToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    const open = acctPanel.classList.toggle("open");
    acctToggle.setAttribute("aria-expanded", open ? "true" : "false");
  });
  // close the dropdown when clicking outside it
  document.addEventListener("click", (e) => {
    if (acctPanel.classList.contains("open") && !e.target.closest("#auth-card")) {
      acctPanel.classList.remove("open");
      acctToggle.setAttribute("aria-expanded", "false");
    }
  });
  document.getElementById("auth-login-btn").addEventListener("click", () => doAuth("/api/auth/login", "Logging in"));
  document.getElementById("auth-register-btn").addEventListener("click", () => doAuth("/api/auth/register", "Registering"));
  document.getElementById("auth-logout-btn").addEventListener("click", logout);
  document.getElementById("auth-password").addEventListener("keydown", e => {
    if (e.key === "Enter") doAuth("/api/auth/login", "Logging in");
  });

  document.getElementById("reset-filters").addEventListener("click", () => {
    document.getElementById("f-search").value = "";
    document.getElementById("f-position").value = "";
    document.getElementById("f-country").value = "";
    document.getElementById("f-tier").value = "";
    document.getElementById("f-age").value = 26;
    document.getElementById("f-age-val").textContent = 26;
    document.getElementById("f-value-min").value = "";
    document.getElementById("f-value-max").value = "";
    document.querySelectorAll(".agent-cb").forEach(cb => cb.checked = true);
    document.getElementById("f-shortlist-only").checked = false;
    pageState.page = 1;
    renderTable();
  });

  [["w-ga","ga"],["w-prog","prog"],["w-def","def"],["w-age","age"]].forEach(([id,key]) => {
    document.getElementById(id).addEventListener("input", e => {
      weights[key] = parseInt(e.target.value, 10);
      syncWeightLabels();
      renderTable();
    });
  });
  document.getElementById("reset-weights").addEventListener("click", () => {
    weights = {...DEFAULT_WEIGHTS};
    document.getElementById("w-ga").value = weights.ga;
    document.getElementById("w-prog").value = weights.prog;
    document.getElementById("w-def").value = weights.def;
    document.getElementById("w-age").value = weights.age;
    syncWeightLabels();
    renderTable();
  });

  document.querySelectorAll("#player-table thead th").forEach(th => {
    th.addEventListener("click", () => {
      const key = th.dataset.key;
      if (sortState.key === key) {
        sortState.dir = sortState.dir === "asc" ? "desc" : "asc";
      } else {
        sortState.key = key;
        sortState.dir = "desc";
      }
      pageState.page = 1;
      renderTable();
    });
  });

  document.getElementById("modal-close").addEventListener("click", closeModal);
  document.getElementById("modal-overlay").addEventListener("click", e => {
    if (e.target.id === "modal-overlay") closeModal();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") { closeModal(); closeCompareModal(); }
  });

  document.getElementById("m-notes-text").addEventListener("input", e => {
    if (!activeModalPlayerKey) return;
    notesStore[activeModalPlayerKey] = e.target.value;
    saveNotes();
    if (apiMode && authToken && activeModalPlayer && activeModalPlayer.id !== undefined) {
      apiFetch("/api/me/notes/" + activeModalPlayer.id, {
        method: "PUT",
        body: JSON.stringify({ text: e.target.value }),
      }).then(r => {
        if (r.ok) document.getElementById("m-notes-hint").textContent = "Synced with your account on the server.";
      }).catch(() => {});
      document.getElementById("m-notes-hint").textContent = "Saved locally -- syncing to server...";
    } else {
      document.getElementById("m-notes-hint").textContent = "Saved locally in your browser.";
    }
  });

  document.getElementById("compare-view-btn").addEventListener("click", openCompareModal);
  document.getElementById("compare-clear-btn").addEventListener("click", () => {
    compareSet.clear();
    updateCompareBar();
    renderTable();
  });
  document.getElementById("compare-modal-close").addEventListener("click", closeCompareModal);
  document.getElementById("compare-modal-overlay").addEventListener("click", e => {
    if (e.target.id === "compare-modal-overlay") closeCompareModal();
  });

  /* Keyboard navigation: up/down move a focus highlight through the visible
     rows, Enter opens the focused player, "/" jumps to search. Skipped while
     typing in a form field or while a modal is open, so it never fights with
     normal text entry. */
  document.addEventListener("keydown", e => {
    const tag = document.activeElement ? document.activeElement.tagName : "";
    const typing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";

    if (e.key === "/" && !typing) {
      e.preventDefault();
      document.getElementById("f-search").focus();
      return;
    }
    if (typing) return;

    const modalOpen = document.getElementById("modal-overlay").classList.contains("open") ||
                       document.getElementById("compare-modal-overlay").classList.contains("open");
    if (modalOpen) return;

    if (e.key === "ArrowDown") {
      e.preventDefault();
      setKbFocus(kbIndex + 1);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setKbFocus(kbIndex - 1);
    } else if (e.key === "Enter") {
      if (kbIndex >= 0 && currentRows[kbIndex]) openModal(currentRows[kbIndex]);
    }
  });
}

let _appStarted = false;
async function startApp() {
  if (_appStarted) return;
  _appStarted = true;
  if (typeof featLoadPlayers === "function") await featLoadPlayers();  // load dataset from the authed API (data is not embedded)
  populateCountryFilter();
  renderTable();
  detectApi().then(meta => { if (meta) initApiMode(meta); });
  maybeStartTour();
  if (typeof featRefreshMe === "function") featRefreshMe();
}

function init() {
  syncWeightLabels();
  initEvents();
  loadAuth();
  initGate();
  if (authToken) { hideGate(); startApp(); }
  else { showGate(); }
}

/* ============================================================================
   Customizable dashboard -- add / remove / drag-reorder panels, saved per
   browser. Operates purely on layout (moving or hiding DOM nodes) so it never
   interferes with the app's data rendering or event listeners.
   ==========================================================================*/
const DASH_KEY = "scoutedge.dashboard.v1";
let dashCustomizing = false;
let dashDragEl = null;
const DASH_DEFAULT_ORDER = {};

function dashContainers() { return document.querySelectorAll("[data-container]"); }
function dashWidgets() { return document.querySelectorAll("[data-widget]"); }
function dashScopeOf(w) { return w.parentElement.closest("[data-container]") || w.parentElement; }

function dashLoadConfig() {
  try { return JSON.parse(localStorage.getItem(DASH_KEY)) || {}; }
  catch (e) { return {}; }
}
function dashSaveConfig() {
  const cfg = { hidden: [], order: {} };
  dashWidgets().forEach(w => { if (w.dataset.hidden === "1") cfg.hidden.push(w.dataset.widget); });
  dashContainers().forEach(c => {
    cfg.order[c.dataset.container] =
      Array.from(c.querySelectorAll(":scope > [data-widget]")).map(w => w.dataset.widget);
  });
  try { localStorage.setItem(DASH_KEY, JSON.stringify(cfg)); } catch (e) {}
  dashSetActive("custom");   // any edit builds/updates the user's own layout
}
function dashCaptureDefault() {
  dashContainers().forEach(c => {
    DASH_DEFAULT_ORDER[c.dataset.container] =
      Array.from(c.querySelectorAll(":scope > [data-widget]")).map(w => w.dataset.widget);
  });
}
function dashOrderContainer(cname, order) {
  const container = document.querySelector('[data-container="' + cname + '"]');
  if (!container || !order) return;
  order.forEach(wid => {
    const w = container.querySelector(':scope > [data-widget="' + CSS.escape(wid) + '"]');
    if (w) container.appendChild(w);   // move each into saved order (moves preserve listeners)
  });
}
function dashSetHidden(w, hide, save) {
  if (hide) { w.dataset.hidden = "1"; w.style.display = "none"; }
  else { delete w.dataset.hidden; w.style.display = ""; }
  if (save) { dashSaveConfig(); dashRefreshAddMenu(); }
}
const DASH_ACTIVE_KEY = "scoutedge.dashboard.active";
function dashGetActive() { try { return localStorage.getItem(DASH_ACTIVE_KEY) || "base"; } catch (e) { return "base"; } }
function dashSetActive(name) {
  try { localStorage.setItem(DASH_ACTIVE_KEY, name); } catch (e) {}
  const sel = document.getElementById("dash-layout");
  if (sel && sel.value !== name) sel.value = name;
}
function dashApplyBase() {
  // the shared default: every panel visible, default order
  Object.keys(DASH_DEFAULT_ORDER).forEach(c => dashOrderContainer(c, DASH_DEFAULT_ORDER[c]));
  dashWidgets().forEach(w => dashSetHidden(w, false, false));
}
function dashApplyCustom() {
  const cfg = dashLoadConfig();
  if (cfg.order) Object.keys(cfg.order).forEach(c => dashOrderContainer(c, cfg.order[c]));
  const hidden = new Set(cfg.hidden || []);
  dashWidgets().forEach(w => dashSetHidden(w, hidden.has(w.dataset.widget), false));
}
function dashApplyActive() {
  if (dashGetActive() === "custom") dashApplyCustom();
  else { dashSetActive("base"); dashApplyBase(); }
}

function dashAddTools(w) {
  if (w.querySelector(":scope > .wgt-tools")) return;
  const tools = document.createElement("div");
  tools.className = "wgt-tools";
  const drag = document.createElement("button");
  drag.type = "button"; drag.className = "wgt-drag"; drag.title = "Drag to reorder";
  drag.innerHTML = "&#8942;&#8942;";
  const rm = document.createElement("button");
  rm.type = "button"; rm.className = "wgt-remove"; rm.title = "Remove panel";
  rm.innerHTML = "&times;";
  tools.appendChild(drag); tools.appendChild(rm);
  w.appendChild(tools);
  rm.addEventListener("click", e => { e.stopPropagation(); dashSetHidden(w, true, true); });
  drag.addEventListener("mousedown", () => w.setAttribute("draggable", "true"));
  drag.addEventListener("mouseup", () => w.setAttribute("draggable", "false"));
}
function dashRemoveTools(w) {
  const t = w.querySelector(":scope > .wgt-tools");
  if (t) t.remove();
  w.setAttribute("draggable", "false");
}

function dashInitDnD() {
  document.addEventListener("dragstart", e => {
    if (!dashCustomizing) return;
    const w = e.target.closest("[data-widget]");
    if (!w || w.getAttribute("draggable") !== "true") return;
    dashDragEl = w; w.classList.add("dragging");
    e.dataTransfer.effectAllowed = "move";
    try { e.dataTransfer.setData("text/plain", w.dataset.widget); } catch (_) {}
  });
  document.addEventListener("dragover", e => {
    if (!dashCustomizing || !dashDragEl) return;
    const scope = dashScopeOf(dashDragEl);
    const target = e.target.closest("[data-widget]");
    if (!target || target === dashDragEl || dashScopeOf(target) !== scope) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
    document.querySelectorAll(".drag-over").forEach(x => x.classList.remove("drag-over"));
    target.classList.add("drag-over");
    const rect = target.getBoundingClientRect();
    const horizontal = scope.dataset.container === "summary";
    const before = horizontal ? (e.clientX < rect.left + rect.width / 2)
                              : (e.clientY < rect.top + rect.height / 2);
    scope.insertBefore(dashDragEl, before ? target : target.nextSibling);
  });
  document.addEventListener("drop", e => {
    if (!dashCustomizing || !dashDragEl) return;
    e.preventDefault();
    document.querySelectorAll(".drag-over").forEach(x => x.classList.remove("drag-over"));
    dashSaveConfig();
  });
  document.addEventListener("dragend", () => {
    if (dashDragEl) { dashDragEl.classList.remove("dragging"); dashDragEl.setAttribute("draggable", "false"); }
    document.querySelectorAll(".drag-over").forEach(x => x.classList.remove("drag-over"));
    dashDragEl = null;
  });
}

function dashRefreshAddMenu() {
  const menu = document.getElementById("dash-add-menu");
  menu.innerHTML = "";
  const hiddenW = Array.from(dashWidgets()).filter(w => w.dataset.hidden === "1");
  if (!hiddenW.length) {
    const em = document.createElement("div");
    em.className = "add-empty"; em.textContent = "All panels are visible.";
    menu.appendChild(em); return;
  }
  hiddenW.forEach(w => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "add-item";
    b.innerHTML = '<span class="plus">+</span> ' +
      (w.dataset.widgetName || w.dataset.widget);
    b.addEventListener("click", () => { dashSetHidden(w, false, true); menu.classList.remove("open"); });
    menu.appendChild(b);
  });
}

function dashSetCustomizing(on) {
  dashCustomizing = on;
  document.body.classList.toggle("customizing", on);
  document.getElementById("dash-add-wrap").style.display = on ? "" : "none";
  document.getElementById("dash-reset-btn").style.display = on ? "" : "none";
  document.getElementById("dash-customize-btn").innerHTML = on ? "&#10003; Done" : "&#9881; Customize";
  document.getElementById("dash-hint").innerHTML = on
    ? "Drag the &#8942;&#8942; handle to reorder, &times; to remove. Re-add panels from &ldquo;Add widget.&rdquo;"
    : "Customize your view &mdash; add, remove, or drag panels. Your layout is saved automatically.";
  dashWidgets().forEach(w => { if (on) dashAddTools(w); else dashRemoveTools(w); });
  if (!on) document.getElementById("dash-add-menu").classList.remove("open");
}

function initDashboard() {
  dashCaptureDefault();
  const sel = document.getElementById("dash-layout");
  if (sel) {
    sel.value = dashGetActive();
    sel.addEventListener("change", e => {
      const v = e.target.value;
      dashSetActive(v);
      if (v === "custom") dashApplyCustom(); else dashApplyBase();
    });
  }
  dashApplyActive();
  dashInitDnD();
  document.getElementById("dash-customize-btn")
    .addEventListener("click", () => dashSetCustomizing(!dashCustomizing));
  document.getElementById("dash-reset-btn").addEventListener("click", () => {
    // "Reset layout" returns to the shared Base layout (keeps the user's custom saved).
    dashApplyBase();
    dashSetActive("base");
    dashRefreshAddMenu();
  });
  const addBtn = document.getElementById("dash-add-btn");
  const addMenu = document.getElementById("dash-add-menu");
  addBtn.addEventListener("click", e => { e.stopPropagation(); dashRefreshAddMenu(); addMenu.classList.toggle("open"); });
  document.addEventListener("click", e => { if (!e.target.closest("#dash-add-wrap")) addMenu.classList.remove("open"); });
  dashRefreshAddMenu();
}

/* ============================================================================
   Demo scenario -- a reversible "bad import" the Data Health SCAN catches.
   Enabled only when the URL has ?demo=1 (or ?scenario=badimport). Adds a toggle
   to the dashboard bar that degrades a batch of records IN MEMORY so the scan
   visibly drops from A to C -- a live talking point for a SCAN -> ROADMAP
   walkthrough. Purely client-side and fully reversible; the database is never
   touched.
   ==========================================================================*/
let CLEAN_SNAPSHOT = null;
let demoActive = false;
const DEMO_BATCH = 1800;

function demoBadImport() {
  const players = CLEAN_SNAPSHOT.map(p => ({ ...p }));
  const latest = players.reduce((m, p) => (p.lastUpdated && p.lastUpdated > m) ? p.lastUpdated : m, "");
  const latestMs = latest ? Date.parse(latest) : Date.now();
  const staleDate = new Date(latestMs - 100 * 864e5).toISOString().slice(0, 10);
  const n = Math.min(DEMO_BATCH, players.length);
  for (let i = 0; i < n; i++) {
    const p = players[i];
    p.clubContactEmail = "";     // missing club contact
    p.hasAgent = "Unknown";      // unknown representation
    p.lastUpdated = staleDate;   // stale (>30d) record
    p.dateAdded = latest;        // looks like it arrived in this week's scrape
  }
  // duplicate-review candidates: make ~900 pairs share a name
  for (let k = 0; k + 1 < n; k += 2) players[k + 1].name = players[k].name;
  return players;
}

function setDemoScenario(on) {
  if (!CLEAN_SNAPSHOT) CLEAN_SNAPSHOT = PLAYERS.map(p => ({ ...p }));
  demoActive = on;
  PLAYERS = on ? demoBadImport() : CLEAN_SNAPSHOT.map(p => ({ ...p }));
  renderInsights();                                    // re-grades the SCAN + confidence chip
  if (!apiMode && typeof renderTable === "function") renderTable();
  const btn = document.getElementById("demo-toggle-btn");
  if (btn) {
    btn.innerHTML = on ? "&#10003; Restore clean data" : "&#9888; Simulate bad import";
    btn.classList.toggle("demo-on", on);
  }
}

function initDemo() {
  const q = new URLSearchParams(location.search);
  if (q.get("demo") !== "1" && q.get("scenario") !== "badimport") return;
  const right = document.querySelector(".dash-bar-right");
  if (!right) return;
  const btn = document.createElement("button");
  btn.id = "demo-toggle-btn";
  btn.className = "dash-btn demo-btn";
  btn.innerHTML = "&#9888; Simulate bad import";
  btn.title = "Demo: inject a dirty data batch the Data Health scan will catch";
  btn.addEventListener("click", () => setDemoScenario(!demoActive));
  right.insertBefore(btn, right.firstChild);
}

/* ============================================================================
   Sign-in gate + Terms of Service + first-run tutorial.
   The gate covers the whole app until the user signs in with a real account,
   so no player data is shown to anyone who is not logged in.
   ==========================================================================*/
let gateMode = "login";

function showGate() {
  const g = document.getElementById("auth-gate");
  if (g) g.classList.add("open");
  document.body.classList.add("gated");
  const u = document.getElementById("gate-username");
  if (u) setTimeout(() => u.focus(), 50);
}
function hideGate() {
  const g = document.getElementById("auth-gate");
  if (g) g.classList.remove("open");
  document.body.classList.remove("gated");
}
function setGateStatus(msg, cls) {
  const el = document.getElementById("gate-status");
  if (el) { el.textContent = msg || ""; el.className = "gate-status" + (cls ? " " + cls : ""); }
}
function setGateMode(mode) {
  gateMode = mode;
  const isSignup = mode === "signup";
  document.getElementById("gate-tab-login").classList.toggle("active", !isSignup);
  document.getElementById("gate-tab-signup").classList.toggle("active", isSignup);
  document.getElementById("gate-tos-wrap").style.display = isSignup ? "flex" : "none";
  document.getElementById("gate-submit").textContent = isSignup ? "Create account" : "Sign in";
  document.getElementById("gate-lede").textContent = isSignup
    ? "Create a free account to open your scouting workspace."
    : "Sign in to your scouting workspace.";
  document.getElementById("gate-switch").innerHTML = isSignup
    ? 'Already have an account? <a href="#" id="gate-switch-link">Sign in</a>'
    : 'New to ScoutEdge? <a href="#" id="gate-switch-link">Create an account</a>';
  document.getElementById("gate-switch-link").addEventListener("click", e => {
    e.preventDefault(); setGateMode(isSignup ? "login" : "signup");
  });
  document.getElementById("gate-password").setAttribute("autocomplete", isSignup ? "new-password" : "current-password");
  setGateStatus("");
}

async function gateSubmit() {
  const username = document.getElementById("gate-username").value.trim();
  const password = document.getElementById("gate-password").value;
  if (!username || !password) { setGateStatus("Enter a username and password.", "err"); return; }
  if (gateMode === "signup") {
    if (password.length < 6) { setGateStatus("Password must be at least 6 characters.", "err"); return; }
    if (!document.getElementById("gate-tos").checked) { setGateStatus("Please accept the Terms of Service to continue.", "err"); return; }
  }
  const path = gateMode === "signup" ? "/api/auth/register" : "/api/auth/login";
  setGateStatus(gateMode === "signup" ? "Creating your account..." : "Signing in...", "");
  let data = {};
  try {
    const res = await fetch(API_BASE + path, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    data = await res.json().catch(() => ({}));
    if (!res.ok) { setGateStatus(typeof data.detail === "string" ? data.detail : "That didn't work — try again.", "err"); return; }
  } catch (e) { setGateStatus("Could not reach the server. Try again.", "err"); return; }
  // Account has 2FA on: the password alone doesn't sign you in.
  if (data.mfaRequired) { showMfaStep(data.mfaToken); return; }
  gateFinish(data, gateMode === "signup");
}

/* Establish the session once credentials (and any 2FA) have cleared. */
function gateFinish(data, wasSignup) {
  authToken = data.token; authUser = data.username;
  try { localStorage.setItem(AUTH_KEY, JSON.stringify({ token: authToken, username: authUser })); } catch (e) {}
  document.getElementById("gate-password").value = "";
  const mfaInput = document.getElementById("gate-mfa-code");
  if (mfaInput) mfaInput.value = "";
  pendingMfaToken = null;
  hideGate();
  startApp();
  updateAuthUI();
  if (wasSignup) { try { localStorage.setItem("scoutedge.tour.pending", "1"); } catch (e) {} }
}

/* ---- 2FA challenge step ---- */
let pendingMfaToken = null;

function showMfaStep(mfaToken) {
  pendingMfaToken = mfaToken;
  document.getElementById("gate-login-card").style.display = "none";
  document.getElementById("gate-mfa-card").style.display = "";
  document.getElementById("gate-mfa-status").textContent = "";
  const input = document.getElementById("gate-mfa-code");
  input.value = "";
  input.focus();
}

function hideMfaStep() {
  pendingMfaToken = null;
  document.getElementById("gate-mfa-card").style.display = "none";
  document.getElementById("gate-login-card").style.display = "";
  setGateStatus("", "");
}

async function mfaSubmit() {
  const code = document.getElementById("gate-mfa-code").value.trim();
  const status = document.getElementById("gate-mfa-status");
  if (!code) { status.textContent = "Enter your 6-digit code."; status.className = "gate-status err"; return; }
  if (!pendingMfaToken) { hideMfaStep(); return; }
  status.textContent = "Verifying..."; status.className = "gate-status";
  try {
    const res = await fetch(API_BASE + "/api/auth/login/2fa", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mfaToken: pendingMfaToken, code }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      status.textContent = typeof data.detail === "string" ? data.detail : "Incorrect code.";
      status.className = "gate-status err";
      // An expired challenge means starting over from the password step.
      if (res.status === 401 && /expired/i.test(data.detail || "")) setTimeout(hideMfaStep, 1500);
      return;
    }
    gateFinish(data, false);
  } catch (e) { status.textContent = "Could not reach the server."; status.className = "gate-status err"; }
}

function initGate() {
  document.getElementById("gate-mfa-submit").addEventListener("click", mfaSubmit);
  document.getElementById("gate-mfa-back").addEventListener("click", e => { e.preventDefault(); hideMfaStep(); });
  document.getElementById("gate-mfa-code").addEventListener("keydown", e => { if (e.key === "Enter") mfaSubmit(); });
  document.getElementById("gate-tab-login").addEventListener("click", () => setGateMode("login"));
  document.getElementById("gate-tab-signup").addEventListener("click", () => setGateMode("signup"));
  document.getElementById("gate-switch-link").addEventListener("click", e => { e.preventDefault(); setGateMode(gateMode === "signup" ? "login" : "signup"); });
  document.getElementById("gate-submit").addEventListener("click", gateSubmit);
  ["gate-username", "gate-password"].forEach(id => {
    document.getElementById(id).addEventListener("keydown", e => { if (e.key === "Enter") gateSubmit(); });
  });
  // Terms / Privacy now link to real /terms and /privacy pages (no modal needed).
  setGateMode("login");
}

/* ---- First-run tutorial ---- */
const TOUR_STEPS = [
  { title: "Welcome to ScoutEdge", text: "This is your scouting workspace. It ranks undervalued, lower-tier players so you can find bargains before the market does. Here's a 20-second tour." },
  { title: "Filter & search", text: "Use the Filters panel on the left to narrow by position, country, league tier, age and representation — the whole board updates instantly." },
  { title: "Tune the scoring", text: "The Scoring Weights let you decide how much goals, progression, defence and youth matter. The Undervalued Score recomputes live, so the ranking is always yours." },
  { title: "RevOps Insights", text: "The Data Health scan grades your data before you act on it, the pipeline funnel shows your hottest targets, and the routing engine tells you who to contact." },
  { title: "Make it yours", text: "Hit “Customize” to add, remove and drag panels into the layout you like — it's saved to your account. That's it — happy scouting!" },
];
let tourIdx = 0;
function renderTour() {
  const s = TOUR_STEPS[tourIdx];
  document.getElementById("tour-step").textContent = (tourIdx + 1) + " / " + TOUR_STEPS.length;
  document.getElementById("tour-title").textContent = s.title;
  document.getElementById("tour-text").textContent = s.text;
  document.getElementById("tour-prev").style.visibility = tourIdx === 0 ? "hidden" : "visible";
  document.getElementById("tour-next").textContent = tourIdx === TOUR_STEPS.length - 1 ? "Get started" : "Next";
}
function endTour() {
  document.getElementById("tour-overlay").classList.remove("open");
  try { localStorage.setItem("scoutedge.tour.done", "1"); localStorage.removeItem("scoutedge.tour.pending"); } catch (e) {}
}
function startTour() {
  tourIdx = 0; renderTour();
  document.getElementById("tour-overlay").classList.add("open");
}
function maybeStartTour() {
  let done = "0", pending = "0";
  try { done = localStorage.getItem("scoutedge.tour.done"); pending = localStorage.getItem("scoutedge.tour.pending"); } catch (e) {}
  if (done === "1" && pending !== "1") return;
  setTimeout(startTour, 600);
}
function initTour() {
  document.getElementById("tour-next").addEventListener("click", () => {
    if (tourIdx >= TOUR_STEPS.length - 1) endTour();
    else { tourIdx++; renderTour(); }
  });
  document.getElementById("tour-prev").addEventListener("click", () => { if (tourIdx > 0) { tourIdx--; renderTour(); } });
  document.getElementById("tour-skip").addEventListener("click", endTour);
}

/* ============================================================================
   Growth features: wedge presets, Scout Ledger, Saved Views, Pro tier, Admin.
   Decoupled + null-guarded so it never interferes with the core app.
   ==========================================================================*/
let featMe = { isPro: false, isAdmin: false };
let _playersLoading = false;

async function featLoadPlayers() {
  if (typeof PLAYERS !== "undefined" && PLAYERS.length) return;  // offline build already has data
  const emptyEl = document.getElementById("empty-state");
  if (!authToken) {
    /* The roster is served by the authed API, not embedded, so a signed-out
       visitor has no data to show. Say that, instead of leaving the default
       "no players match the current filters" text up -- it blames the filters
       for what is really a sign-in state and sends you hunting in the wrong
       place. */
    if (emptyEl) {
      emptyEl.textContent = "Sign in to load the player database.";
      emptyEl.style.display = "";
    }
    return;
  }
  if (_playersLoading) return;
  _playersLoading = true;
  const empty = emptyEl;
  if (empty) { empty.textContent = "Loading players…"; empty.style.display = ""; }
  /* Whatever goes wrong below has to survive the finally, which used to
     overwrite the message unconditionally -- so even "couldn't load players"
     was replaced by the filters text before anyone saw it. */
  let msg = "No players match the current filters. Try widening the age range or clearing a filter.";
  try {
    const r = await apiFetch("/api/players/all");
    if (r.ok) {
      const d = await r.json();
      PLAYERS = d.players || [];
      if (typeof keyToId !== "undefined") {
        PLAYERS.forEach(p => {
          if (p.id != null) { const k = p.name + "|" + p.country; keyToId[k] = p.id; idToKey[p.id] = k; }
        });
      }
    } else if (r.status === 401) {
      clearStaleAuth();
      msg = "Your session expired. Please sign in again to load the player database.";
    } else {
      msg = "Couldn't load players (server said " + r.status + "). Please refresh.";
    }
  } catch (e) {
    msg = "Couldn't load players. Please refresh.";
  } finally {
    _playersLoading = false;
    if (empty) empty.textContent = msg;
  }
}

async function featRefreshMe() {
  if (!authToken) return;
  try {
    const r = await apiFetch("/api/me");
    if (r.ok) { featMe = await r.json(); featApplyRole(); }
  } catch (e) {}
}
function featApplyRole() {
  const g = id => document.getElementById(id);
  const name = featMe.username || authUser || "Account";
  const pw = g("profile-widget");
  if (pw) pw.style.display = authToken ? "" : "none";
  if (g("profile-name")) g("profile-name").textContent = name;
  if (g("profile-avatar")) g("profile-avatar").textContent = (name.charAt(0) || "S").toUpperCase();
  if (g("profile-plan")) { g("profile-plan").textContent = featMe.isPro ? "Pro plan" : "Free plan"; g("profile-plan").className = "profile-plan" + (featMe.isPro ? " pro" : ""); }
  if (g("pm-upgrade")) g("pm-upgrade").style.display = featMe.isPro ? "none" : "";
  if (g("set-username")) g("set-username").textContent = name;
  if (g("set-plan")) g("set-plan").textContent = featMe.isPro ? "Pro" : "Free";
  if (g("set-sub-free")) g("set-sub-free").style.display = featMe.isPro ? "none" : "";
  if (g("set-sub-pro")) g("set-sub-pro").style.display = featMe.isPro ? "" : "none";
  if (g("sn-admin")) g("sn-admin").style.display = featMe.isAdmin ? "" : "none";
  mfaRender();
  const ac = g("auth-card"); if (ac) ac.style.display = "none";   // account lives bottom-left now
}
function featSettingsPanel(name) {
  document.querySelectorAll("#settings-nav .sn-item").forEach(b => b.classList.toggle("active", b.dataset.panel === name));
  document.querySelectorAll(".settings-panel").forEach(p => p.style.display = p.dataset.panel === name ? "" : "none");
}
function featOpenSettings(panel) {
  const m = document.getElementById("profile-menu"); if (m) m.classList.remove("open");
  if (panel) featSettingsPanel(panel);
  mfaRender();
  featOpen("settings-modal-overlay");
}

/* ---- Two-factor authentication (Settings -> Security) ---- */
function mfaMsg(text, cls) {
  const el = document.getElementById("mfa-msg");
  if (el) { el.textContent = text || ""; el.className = "feat-status" + (cls ? " " + cls : ""); }
}
function mfaShow(section) {
  ["mfa-off", "mfa-setup", "mfa-codes", "mfa-on"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = id === section ? "" : "none";
  });
}
function mfaSetLabel() {
  const label = document.getElementById("mfa-status-label");
  if (label) label.textContent = featMe.mfaEnabled ? "On" : "Off";
}
function mfaRender() {
  const label = document.getElementById("mfa-status-label");
  if (!label) return;
  const on = !!featMe.mfaEnabled;
  mfaSetLabel();
  mfaShow(on ? "mfa-on" : "mfa-off");
  const df = document.getElementById("mfa-disable-form");
  if (df) df.style.display = "none";
  mfaMsg("");
}
async function mfaStart() {
  mfaMsg("Generating your setup code…");
  const r = await apiFetch("/api/me/2fa/setup", { method: "POST" });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { mfaMsg(d.detail || "Could not start setup.", "err"); return; }
  document.getElementById("mfa-qr").src = d.qrDataUri;
  document.getElementById("mfa-secret").textContent = d.secret;
  document.getElementById("mfa-verify-code").value = "";
  mfaShow("mfa-setup");
  mfaMsg("");
}
async function mfaConfirm() {
  const code = document.getElementById("mfa-verify-code").value.trim();
  if (!code) { mfaMsg("Enter the code from your app.", "err"); return; }
  mfaMsg("Verifying…");
  const r = await apiFetch("/api/me/2fa/enable", { method: "POST", body: JSON.stringify({ code }) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { mfaMsg(d.detail || "That code didn't match.", "err"); return; }
  featMe.mfaEnabled = true;
  mfaSetLabel();               // keep the codes on screen, but reflect the new state
  mfaShowCodes(d.backupCodes || []);
  mfaMsg("Two-factor is on.", "ok");
}
function mfaShowCodes(codes) {
  const list = document.getElementById("mfa-code-list");
  if (list) list.innerHTML = codes.map(c => `<span>${c}</span>`).join("");
  mfaShow("mfa-codes");
}
async function mfaRegen() {
  const code = prompt("Enter a current code from your authenticator app to generate new backup codes:");
  if (!code) return;
  const r = await apiFetch("/api/me/2fa/backup-codes", { method: "POST", body: JSON.stringify({ code: code.trim() }) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { mfaMsg(d.detail || "Could not regenerate codes.", "err"); return; }
  mfaShowCodes(d.backupCodes || []);
  mfaMsg("New backup codes generated — the old ones no longer work.", "ok");
}
async function mfaDisable() {
  const pw = document.getElementById("mfa-off-pw").value;
  const code = document.getElementById("mfa-off-code").value.trim();
  if (!pw || !code) { mfaMsg("Password and a current code are both required.", "err"); return; }
  mfaMsg("Turning off…");
  const r = await apiFetch("/api/me/2fa/disable", { method: "POST", body: JSON.stringify({ password: pw, code }) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { mfaMsg(d.detail || "Could not turn off two-factor.", "err"); return; }
  document.getElementById("mfa-off-pw").value = "";
  document.getElementById("mfa-off-code").value = "";
  featMe.mfaEnabled = false;
  mfaRender();
  mfaMsg("Two-factor is off.", "ok");
}
function initMfaUI() {
  const on = (id, fn, ev) => { const el = document.getElementById(id); if (el) el.addEventListener(ev || "click", fn); };
  on("mfa-start", mfaStart);
  on("mfa-confirm", mfaConfirm);
  on("mfa-cancel", () => mfaRender());
  on("mfa-codes-done", () => mfaRender());
  on("mfa-regen", mfaRegen);
  on("mfa-disable", () => {
    const df = document.getElementById("mfa-disable-form");
    if (df) df.style.display = df.style.display === "none" ? "" : "none";
  });
  on("mfa-off-confirm", mfaDisable);
  on("mfa-verify-code", e => { if (e.key === "Enter") mfaConfirm(); }, "keydown");
}
async function featCancelSub() {
  const st = document.getElementById("set-billing-status");
  try {
    const r = await apiFetch("/api/billing/cancel", { method: "POST" });
    if (r.ok) {
      // A real Stripe cancellation runs to the end of the period already paid
      // for, so Pro stays on until the webhook clears it. Trust the server's
      // isPro rather than assuming access ends the moment we click.
      const d = await r.json().catch(() => ({ isPro: false }));
      featMe.isPro = !!d.isPro;
      featApplyRole();
      if (st) {
        st.textContent = d.cancelAtPeriodEnd
          ? "Your subscription is cancelled and will not renew. Pro stays active until the end of the period you've paid for."
          : "Your subscription has been cancelled.";
        st.className = "feat-status ok";
      }
    }
  } catch (e) {}
}

function featReadFilters() {
  const v = id => (document.getElementById(id) || {}).value || "";
  return {
    q: v("f-search"), position: v("f-position"), country: v("f-country"),
    tier: v("f-tier"), maxAge: v("f-age"),
    minValue: v("f-value-min"), maxValue: v("f-value-max"),
    hasAgent: Array.from(document.querySelectorAll(".agent-cb")).filter(c => c.checked).map(c => c.value).join(","),
  };
}
function featApplyFilters(f) {
  const set = (id, val) => { const el = document.getElementById(id); if (el) el.value = val; };
  set("f-search", f.q || ""); set("f-position", f.position || "");
  set("f-country", f.country || ""); set("f-tier", f.tier || "");
  // "" clears the bound; a saved view without these keys resets rather than
  // inheriting whatever was in the boxes before.
  set("f-value-min", f.minValue || ""); set("f-value-max", f.maxValue || "");
  if (f.maxAge) { set("f-age", f.maxAge); const l = document.getElementById("f-age-val"); if (l) l.textContent = f.maxAge; }
  const agents = (f.hasAgent || "No,Unknown,Yes").split(",");
  document.querySelectorAll(".agent-cb").forEach(c => c.checked = agents.includes(c.value));
  if (typeof pageState !== "undefined") pageState.page = 1;
  if (typeof renderTable === "function") renderTable();
}
function featInitPresets() {
  const on = (id, fn) => { const el = document.getElementById(id); if (el) el.addEventListener("click", fn); };
  on("preset-gems", () => featApplyFilters({ hasAgent: "No", maxAge: 26 }));
  on("preset-u20", () => featApplyFilters({ maxAge: 20 }));
  on("preset-gk", () => featApplyFilters({ position: "GK" }));
  on("preset-reset", () => featApplyFilters({ hasAgent: "No,Unknown,Yes", maxAge: 26 }));
}

function featOpen(id) { const el = document.getElementById(id); if (el) el.classList.add("open"); }
function featClose(id) { const el = document.getElementById(id); if (el) el.classList.remove("open"); }
function featNeedsPro() { featOpen("pricing-modal-overlay"); }

async function featGoPro() {
  const st = document.getElementById("pricing-status");
  if (st) { st.textContent = "Starting checkout..."; st.className = "feat-status"; }
  try {
    const r = await apiFetch("/api/billing/checkout", { method: "POST" });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { if (st) { st.textContent = d.detail || "Checkout failed."; st.className = "feat-status err"; } return; }
    if (d.mode === "stripe" && d.url) { window.location.href = d.url; return; }
    featMe.isPro = true; featApplyRole();
    if (st) { st.textContent = "You're Pro! (demo mode — no charge). Everything's unlocked."; st.className = "feat-status ok"; }
    setTimeout(() => featClose("pricing-modal-overlay"), 1500);
  } catch (e) { if (st) { st.textContent = "Could not reach billing."; st.className = "feat-status err"; } }
}

async function featLedgerRefresh() {
  const listEl = document.getElementById("ledger-list"), statsEl = document.getElementById("ledger-stats");
  try {
    const [le, ls] = await Promise.all([
      apiFetch("/api/me/ledger").then(r => r.json()),
      apiFetch("/api/me/ledger/stats").then(r => r.json()),
    ]);
    if (statsEl) statsEl.innerHTML =
      `<div class="s"><b>${ls.total}</b><span>tracked</span></div>` +
      `<div class="s"><b>${ls.resolved}</b><span>resolved</span></div>` +
      `<div class="s"><b>${ls.hitRate}%</b><span>hit rate</span></div>`;
    const outs = ["pending", "signed", "rose", "available", "missed"];
    if (listEl) {
      listEl.innerHTML = (le.entries || []).map(e => `
        <div class="ledger-row">
          <span class="lp">${e.player_name}</span>
          <span class="luv">${e.undervalued_score != null ? e.undervalued_score.toFixed(1) : "--"}</span>
          <select class="ledger-outcome" data-eid="${e.id}">
            ${outs.map(o => `<option value="${o}"${o === e.outcome ? " selected" : ""}>${o}</option>`).join("")}
          </select>
          <button class="icon-btn" data-del="${e.id}" title="Remove">&times;</button>
        </div>`).join("") || `<div class="sub">No predictions yet — snapshot today's top picks above.</div>`;
      listEl.querySelectorAll(".ledger-outcome").forEach(sel => sel.addEventListener("change", async ev => {
        await apiFetch("/api/me/ledger/" + ev.target.dataset.eid + "/outcome", { method: "PUT", body: JSON.stringify({ outcome: ev.target.value }) });
        featLedgerRefresh();
      }));
      listEl.querySelectorAll("[data-del]").forEach(b => b.addEventListener("click", async ev => {
        await apiFetch("/api/me/ledger/" + ev.currentTarget.dataset.del, { method: "DELETE" });
        featLedgerRefresh();
      }));
    }
  } catch (e) {}
}
async function featLedgerSnapshot() {
  const st = document.getElementById("ledger-status");
  if (!featMe.isPro) { featClose("ledger-modal-overlay"); featNeedsPro(); return; }
  let ids = [];
  try {
    const scored = computeScores(PLAYERS, weights).slice();
    scored.sort((a, b) => b.undervaluedScore - a.undervaluedScore);
    ids = scored.slice(0, 10).map(p => {
      if (p.id != null) return p.id;
      return (typeof keyToId !== "undefined") ? keyToId[p.name + "|" + p.country] : null;
    }).filter(x => x != null);
  } catch (e) {}
  if (!ids.length) { if (st) { st.textContent = "No players to snapshot."; st.className = "feat-status err"; } return; }
  const r = await apiFetch("/api/me/ledger", { method: "POST", body: JSON.stringify({ playerIds: ids }) });
  if (r.status === 402) { featClose("ledger-modal-overlay"); featNeedsPro(); return; }
  const d = await r.json().catch(() => ({}));
  if (st) { st.textContent = `Snapshotted ${(d.added || []).length} picks for ${new Date().toISOString().slice(0, 10)}.`; st.className = "feat-status ok"; }
  featLedgerRefresh();
}

async function featViewsRefresh() {
  const listEl = document.getElementById("views-list");
  try {
    const d = await apiFetch("/api/me/watchlists").then(r => r.json());
    if (listEl) {
      listEl.innerHTML = (d.watchlists || []).map(w => `
        <div class="view-row">
          <span class="vn" data-load='${JSON.stringify(w.filters).replace(/'/g, "&#39;")}'>${w.name}</span>
          ${w.shareToken ? `<span class="vlink" data-share="${w.shareToken}">copy link</span>` : ""}
          <button class="icon-btn" data-delview="${w.id}" title="Delete">&times;</button>
        </div>`).join("") || `<div class="sub">No saved views yet.</div>`;
      listEl.querySelectorAll(".vn").forEach(el => el.addEventListener("click", () => {
        try { featApplyFilters(JSON.parse(el.dataset.load)); featClose("views-modal-overlay"); } catch (e) {}
      }));
      listEl.querySelectorAll("[data-share]").forEach(el => el.addEventListener("click", () => {
        const url = location.origin + "/shared/" + el.dataset.share;
        if (navigator.clipboard) navigator.clipboard.writeText(url);
        el.textContent = "copied!"; setTimeout(() => el.textContent = "copy link", 1500);
      }));
      listEl.querySelectorAll("[data-delview]").forEach(b => b.addEventListener("click", async ev => {
        await apiFetch("/api/me/watchlists/" + ev.currentTarget.dataset.delview, { method: "DELETE" });
        featViewsRefresh();
      }));
    }
  } catch (e) {}
}
async function featViewSave() {
  const st = document.getElementById("views-status");
  const name = (document.getElementById("view-name") || {}).value || "";
  if (!name.trim()) { if (st) { st.textContent = "Name the view first."; st.className = "feat-status err"; } return; }
  const share = (document.getElementById("view-share") || {}).checked;
  const r = await apiFetch("/api/me/watchlists", { method: "POST", body: JSON.stringify({ name, filters: featReadFilters(), share }) });
  if (r.status === 402) { featClose("views-modal-overlay"); featNeedsPro(); return; }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { if (st) { st.textContent = d.detail || "Save failed."; st.className = "feat-status err"; } return; }
  document.getElementById("view-name").value = "";
  if (st) { st.textContent = "Saved" + (d.shareToken ? " with a shareable link." : "."); st.className = "feat-status ok"; }
  featViewsRefresh();
}

async function featAdminSave() {
  const st = document.getElementById("admin-status"), g = id => document.getElementById(id);
  const n = id => parseInt(g(id).value, 10);
  const body = {
    name: g("ad-name").value, country: g("ad-country").value, position: g("ad-position").value,
    tier: n("ad-tier"), club: g("ad-club").value, age: n("ad-age"),
    minutes: n("ad-minutes") || 0, goals: n("ad-goals") || 0, assists: n("ad-assists") || 0,
    progPasses: n("ad-progPasses") || 0, progCarries: n("ad-progCarries") || 0, tklInt: n("ad-tklInt") || 0,
    marketValue: n("ad-marketValue") || 0, hasAgent: g("ad-hasAgent").value,
    contractExpires: n("ad-contractExpires") || 2027, clubContactEmail: g("ad-clubContactEmail").value,
  };
  if (!body.name.trim() || !body.country.trim()) { if (st) { st.textContent = "Name and country are required."; st.className = "feat-status err"; } return; }
  const r = await apiFetch("/api/admin/players", { method: "POST", body: JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { if (st) { st.textContent = d.detail || "Add failed."; st.className = "feat-status err"; } return; }
  if (st) { st.textContent = `Added ${d.name} (#${d.id}).`; st.className = "feat-status ok"; }
  g("ad-name").value = ""; g("ad-clubContactEmail").value = "";
  if (typeof renderTable === "function") renderTable();
}

function initFeatures() {
  featInitPresets();
  const on = (id, fn) => { const el = document.getElementById(id); if (el) el.addEventListener("click", fn); };
  on("pricing-go-btn", featGoPro);
  on("feat-ledger-btn", () => { featOpen("ledger-modal-overlay"); featLedgerRefresh(); });
  on("ledger-snapshot-btn", featLedgerSnapshot);
  on("dash-views-btn", () => { featOpen("views-modal-overlay"); featViewsRefresh(); });   // Saved Views, now by the Customize cog
  on("view-save-btn", featViewSave);
  on("admin-save-btn", featAdminSave);

  // Bottom-left profile widget + menu
  const profMenu = document.getElementById("profile-menu");
  on("profile-btn", (ev) => { ev.stopPropagation(); if (profMenu) profMenu.classList.toggle("open"); });
  document.addEventListener("click", ev => { if (profMenu && !ev.target.closest("#profile-widget")) profMenu.classList.remove("open"); });
  on("pm-settings", () => featOpenSettings("account"));
  on("pm-upgrade", () => { if (profMenu) profMenu.classList.remove("open"); featOpen("pricing-modal-overlay"); });
  on("pm-logout", () => logout());

  // Settings UI
  document.querySelectorAll("#settings-nav .sn-item").forEach(b => b.addEventListener("click", () => featSettingsPanel(b.dataset.panel)));
  on("set-logout", () => logout());
  on("set-upgrade", () => featOpen("pricing-modal-overlay"));
  on("set-cancel", featCancelSub);
  on("set-reset-layout", () => { if (typeof dashApplyBase === "function") { dashApplyBase(); if (typeof dashSetActive === "function") dashSetActive("base"); } });
  on("set-add-player", () => { featClose("settings-modal-overlay"); featOpen("admin-modal-overlay"); });

  document.querySelectorAll(".feat-close").forEach(b => b.addEventListener("click", ev => featClose(ev.target.dataset.close + "-modal-overlay")));
  document.querySelectorAll(".feat-modal-overlay").forEach(o => o.addEventListener("click", ev => { if (ev.target === o) o.classList.remove("open"); }));

  // Returning from a real Stripe checkout: poll for the webhook to flip us to Pro.
  if (new URLSearchParams(location.search).get("upgraded") === "1") {
    let tries = 0;
    const poll = () => featRefreshMe().then(() => {
      if (featMe.isPro) { featOpenSettings("subscription"); }
      else if (tries++ < 6) setTimeout(poll, 1500);
    });
    setTimeout(poll, 800);
  }

  featRefreshMe();
}

init();
initDashboard();
initDemo();
initTour();
initFeatures();
initMfaUI();
</script>
</body>
</html>
"""

player_count = len(players)
country_count = len(set(p["country"] for p in players))
html = (html.replace("__RAW_PLAYERS__", raw_players_js)
            .replace("__FIELDS__", fields_js)
            .replace("__PLAYER_COUNT__", str(player_count))
            .replace("__COUNTRY_COUNT__", str(country_count))
            .replace("__SOURCE_CITIES__", source_cities_js)
            .replace("__PATHWAYS__", pathways_js)
            .replace("__DEST_CITIES__", dest_cities_js)
            .replace("__CLUB_SUFFIX__", club_suffix_js)
            .replace("__COUNTRY_TLD__", country_tld_js)
            .replace("__COUNTRY_FEDERATION__", country_federation_js))

# index.html is the file that actually gets served (see Dockerfile / DEPLOY.md);
# Scouting_App_Prototype.html is the double-clickable offline copy. They were
# previously kept byte-identical by hand, which meant a rebuild could silently
# ship a stale index.html. Write both from the same string instead.
for _out in ("Scouting_App_Prototype.html", "index.html"):
    with open(_out, "w", encoding="utf-8") as f:
        f.write(html)

print("wrote html, length", len(html), "->", "Scouting_App_Prototype.html, index.html")
