<?php
/**
 * SASA Properties: /status/, the website's own visit and enquiry counts, behind a password.
 *
 * The password is never stored: sasa-mail.php holds only its hash ('status_hash', made with password_hash()).
 * Signing in sets one cookie on /status/ only, signed with a key made from that hash, so changing the password
 * signs everyone out. Five wrong passwords in 15 minutes lock that visitor out for 15 minutes.
 * Counts come from track.php (see there for how visitors are counted without being identified).
 */
declare(strict_types=1);

require dirname(__DIR__) . '/sasa-lib.php';

const COOKIE = 'sasa_status';
const STAY_SIGNED_IN = 30 * 86400;
const MAX_TRIES = 5;
const LOCK_SECONDS = 900;
const RANGES = [7, 30, 90];
const ENQUIRIES = [
    'wa_uk' => 'WhatsApp, UK team', 'wa_ng' => 'WhatsApp, Lagos team', 'call_uk' => 'Calls, UK team',
    'call_ng' => 'Calls, Lagos team', 'request' => 'Requests sent from Find a home', 'consult' => 'Consultation booking opened',
    'email' => 'Emails started',
];
const OTHER_TAPS = ['hub' => 'Investors Hub opened', 'instagram' => 'Instagram opened'];
const SOURCES = ['direct' => 'Direct or unknown', 'google' => 'Google', 'bing' => 'Bing', 'duckduckgo' => 'DuckDuckGo',
    'yahoo' => 'Yahoo', 'instagram' => 'Instagram', 'facebook' => 'Facebook', 'whatsapp' => 'WhatsApp', 'telegram' => 'Telegram',
    'linkedin' => 'LinkedIn', 'x' => 'X', 'tiktok' => 'TikTok', 'youtube' => 'YouTube', 'chatgpt' => 'ChatGPT',
    'perplexity' => 'Perplexity', 'claude' => 'Claude', 'other' => 'Other'];
const DEVICES = ['phone' => 'Phone', 'tablet' => 'Tablet', 'desktop' => 'Computer'];
const REGIONS = ['uk' => 'United Kingdom', 'ng' => 'Nigeria', 'other' => 'Elsewhere'];

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Frame-Options: DENY');
header('Referrer-Policy: no-referrer');

$cfg = sasa_settings();
$secret = $cfg['status_hash'] !== '' ? hash('sha256', $cfg['status_hash'] . '|' . $cfg['salt']) : '';
$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https');

function h($s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
}

function n(int $v): string
{
    return number_format($v);
}

function form_token(string $secret): string
{
    return hash_hmac('sha256', 'form|' . sasa_today(), $secret);
}

function signed_in(string $secret): bool
{
    $c = (string) ($_COOKIE[COOKIE] ?? '');
    if ($secret === '' || !preg_match('/^(\d+)\.([a-f0-9]{64})$/', $c, $m)) {
        return false;
    }
    return (int) $m[1] > time() && hash_equals(hash_hmac('sha256', 'status|' . $m[1], $secret), $m[2]);
}

function set_cookie(string $value, int $expires, bool $https): void
{
    setcookie(COOKIE, $value, ['expires' => $expires, 'path' => '/status/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Strict']);
}

/** Wrong-password counts per visitor, kept as mixed codes for 15 minutes. Returns seconds locked, or 0. */
function tries(string $secret, bool $failed = false): int
{
    $store = sasa_store() ?: sys_get_temp_dir();
    $who = substr(hash_hmac('sha256', sasa_visitor_ip(), $secret . 'login'), 0, 16);
    $now = time();
    $locked = 0;
    sasa_update_json("$store/login.json", static function (array $d) use ($who, $now, $failed, &$locked): array {
        foreach ($d as $k => $times) {
            $d[$k] = array_values(array_filter((array) $times, static function ($t) use ($now) { return $t > $now - LOCK_SECONDS; }));
            if (!$d[$k]) {
                unset($d[$k]);
            }
        }
        if ($failed) {
            $d[$who][] = $now;
        }
        $mine = $d[$who] ?? [];
        if (count($mine) >= MAX_TRIES) {
            $locked = max(1, min($mine) + LOCK_SECONDS - $now);
        }
        return $d;
    });
    return $locked;
}

function asset(string $file): string
{
    return $file . '?v=' . (@filemtime(__DIR__ . '/' . $file) ?: '1');
}

function page_start(string $title, string $bodyClass): void
{
    echo '<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        . '<meta name="robots" content="noindex, nofollow"><title>' . h($title) . ' | SASA Properties</title>'
        . '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
        . '<link rel="stylesheet" href="/assets/css/site.css?v=' . (@filemtime(dirname(__DIR__) . '/assets/css/site.css') ?: '1') . '">'
        . '<link rel="stylesheet" href="' . asset('status.css') . '"></head><body class="st ' . $bodyClass . '">';
}

// ---------------------------------------------------------------------------------------------------------------
// Sign in and out

$error = '';
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && $secret !== '') {
    $tokenOk = hash_equals(form_token($secret), (string) ($_POST['token'] ?? ''));
    if (isset($_POST['signout'])) {
        if ($tokenOk) {
            set_cookie('', time() - 3600, $https);
        }
        header('Location: /status/', true, 303);
        exit;
    }
    $wait = tries($secret);
    if ($wait > 0) {
        $error = 'Too many wrong passwords. Try again in ' . (int) ceil($wait / 60) . ' minutes.';
    } elseif (!$tokenOk) {
        $error = 'The page had expired. Enter the password again.';
    } elseif (password_verify((string) ($_POST['password'] ?? ''), (string) $cfg['status_hash'])) {
        $exp = time() + STAY_SIGNED_IN;
        set_cookie($exp . '.' . hash_hmac('sha256', 'status|' . $exp, $secret), $exp, $https);
        header('Location: /status/', true, 303);
        exit;
    } else {
        $wait = tries($secret, true);
        $error = $wait > 0 ? 'Too many wrong passwords. Try again in ' . (int) ceil($wait / 60) . ' minutes.' : 'That password is not right.';
    }
}

if (!signed_in($secret)) {
    http_response_code($secret === '' ? 503 : 200);
    page_start('Website status', 'st--signin');
    // A sheet from the same drawing set: the frame and grid references round the page, the sign-in in a glass panel.
    $cols = '<span>A</span><span>B</span><span>C</span><span>D</span><span>E</span><span>F</span>';
    echo '<div class="frame" aria-hidden="true"></div>'
        . '<div class="sheet-edge sheet-edge--top" aria-hidden="true">' . $cols . '</div>'
        . '<div class="sheet-edge sheet-edge--bottom" aria-hidden="true">' . $cols . '</div>'
        . '<main class="st-signin"><div class="st-signin__panel">'
        . '<img class="st-signin__logo logo-edge" src="/assets/img/sasa-horizontal-colour.svg" alt="SASA Properties" width="148" height="60">'
        . '<h1 class="st-signin__title">Website status.</h1>';
    if ($secret === '') {
        echo '<p class="st-signin__lead">This page is not set up yet. Add the status password to the website settings file (DEPLOY.md, Status page).</p>';
    } else {
        echo '<p class="st-signin__lead">Visits and enquiries from the SASA Properties website. Enter the password to see them.</p>'
            . '<form class="form st-signin__form" method="post" action="/status/">'
            . '<input type="hidden" name="token" value="' . h(form_token($secret)) . '">'
            . '<div class="field' . ($error ? ' is-invalid' : '') . '"><label class="field__label" for="password">Password</label>'
            . '<input id="password" name="password" type="password" autocomplete="current-password" required'
            . ($error ? ' aria-invalid="true" aria-describedby="password-error"' : '') . ' autofocus>'
            . ($error ? '<p class="field__error" id="password-error" role="alert">' . h($error) . '</p>' : '')
            . '</div><button class="btn btn--solid" type="submit">Sign in</button></form>';
    }
    echo '</div><p class="st-signin__back"><a href="/">Back to the website</a></p></main></body></html>';
    exit;
}

// ---------------------------------------------------------------------------------------------------------------
// The counts

$days = (int) ($_GET['days'] ?? 30);
$days = in_array($days, RANGES, true) ? $days : 30;
$store = sasa_store();
$tz = new DateTimeZone('Europe/London');
$today = new DateTimeImmutable(sasa_today(), $tz);
$from = $today->modify('-' . ($days - 1) . ' days');

function add_map(array &$into, array $from): void
{
    foreach ($from as $k => $v) {
        $into[$k] = ($into[$k] ?? 0) + (int) $v;
    }
}

function enquiries_in(array $events): int
{
    return array_sum(array_intersect_key($events, ENQUIRIES));
}

$series = [];
$sum = ['pages' => [], 'sources' => [], 'devices' => [], 'regions' => [], 'events' => [], 'page_enquiries' => []];
$visitors = $views = 0;
for ($i = 0; $i < $days; $i++) {
    $date = $from->modify("+$i days");
    $d = $store ? sasa_read_day($store, $date->format('Y-m-d')) : null;
    $dv = (int) ($d['visitors'] ?? 0);
    $dp = (int) ($d['views'] ?? 0);
    $visitors += $dv;
    $views += $dp;
    foreach ($sum as $k => $_) {
        add_map($sum[$k], (array) ($d[$k] ?? []));
    }
    $series[] = ['d' => $date->format('Y-m-d'), 'label' => $date->format('D j M'), 'v' => $dv, 'p' => $dp,
                 'q' => enquiries_in((array) ($d['events'] ?? []))];
}
$prev = ['visitors' => 0, 'views' => 0, 'events' => []];
for ($i = 1; $i <= $days; $i++) {
    $d = $store ? sasa_read_day($store, $from->modify("-$i days")->format('Y-m-d')) : null;
    $prev['visitors'] += (int) ($d['visitors'] ?? 0);
    $prev['views'] += (int) ($d['views'] ?? 0);
    add_map($prev['events'], (array) ($d['events'] ?? []));
}
$enquiries = enquiries_in($sum['events']);
$prevEnquiries = enquiries_in($prev['events']);
$labels = json_decode((string) @file_get_contents(__DIR__ . '/pages.json'), true) ?: [];
$empty = $views === 0 && !$sum['events'];

function change(int $now, int $before, int $days): string
{
    if ($before === 0) {
        return '';
    }
    $diff = $now - $before;
    $pct = (int) round(abs($diff) / $before * 100);
    $word = $diff > 0 ? 'up' : ($diff < 0 ? 'down' : 'level');
    $text = $diff === 0 ? "Same as the $days days before" : ($diff > 0 ? 'Up ' : 'Down ') . "$pct% on the $days days before";
    return '<span class="st-change st-change--' . $word . '">' . h($text) . '</span>';
}

/** A ranked list with a bar each. $rows: [label, value]. */
function bars(array $rows, int $total, string $label, string $unit = ''): string
{
    if (!$rows) {
        return '<p class="st-none">Nothing counted yet.</p>';
    }
    $max = max(1, max(array_column($rows, 1)));
    $out = '<ol class="st-bars" aria-label="' . h($label) . '">';
    foreach ($rows as [$name, $v]) {
        $share = $total > 0 ? (int) round($v / $total * 100) : 0;
        $out .= '<li><span class="st-bars__name">' . h($name) . '</span><span class="st-bars__value">' . n($v)
            . ($unit !== '' ? '<span class="visually-hidden"> ' . h($unit) . '</span>' : '')
            . ($total > 0 ? '<span class="st-bars__share">' . $share . '%</span>' : '') . '</span>'
            . '<span class="st-bars__track" aria-hidden="true"><span class="st-bars__fill" style="width:' . max(1, (int) round($v / $max * 100)) . '%"></span></span></li>';
    }
    return $out . '</ol>';
}

function ranked(array $map, array $names = [], int $limit = 8): array
{
    arsort($map);
    $rows = [];
    $rest = 0;
    foreach ($map as $k => $v) {
        if (count($rows) < $limit) {
            $rows[] = [$names[$k] ?? ucfirst((string) $k), (int) $v];
        } else {
            $rest += (int) $v;
        }
    }
    if ($rest > 0) {
        $rows[] = ['Everything else', $rest];
    }
    return $rows;
}

$rangeText = $from->format('j F') . ' to ' . $today->format('j F Y');
page_start('Website status', 'st--board');
echo '<header class="st-bar"><a class="st-bar__brand" href="/"><img src="/assets/img/sasa-horizontal-colour.svg" alt="SASA Properties" width="144" height="32"></a>'
    . '<nav class="st-range" aria-label="Period">';
foreach (RANGES as $r) {
    echo '<a class="st-range__item" href="?days=' . $r . '"' . ($r === $days ? ' aria-current="page"' : '') . '>' . $r . ' days</a>';
}
echo '</nav><form method="post" action="/status/" class="st-bar__out"><input type="hidden" name="token" value="' . h(form_token($secret)) . '">'
    . '<button class="st-bar__signout" type="submit" name="signout" value="1">Sign out</button></form></header>';

echo '<main class="st-main"><div class="st-head"><h1 class="st-title">Website status.</h1>'
    . '<p class="st-lead">The last ' . $days . ' days, ' . h($rangeText) . '. Counted without cookies; nobody is identified.</p></div>';

if (!$store) {
    echo '<p class="st-warn" role="alert">The counts folder cannot be written, so nothing is being counted. See DEPLOY.md, Status page.</p>';
}

// A. Enquiries: what the website is for.
echo '<section class="st-sec st-enq" aria-labelledby="st-enq-title"><div class="st-sec__head"><span class="callout" aria-hidden="true">A</span>'
    . '<h2 id="st-enq-title">Enquiries</h2></div><div class="st-enq__grid"><div class="st-hero">'
    . '<p class="st-hero__value">' . n($enquiries) . '</p><p class="st-hero__label">taps on WhatsApp, call, email and booking, and requests sent</p>'
    . change($enquiries, $prevEnquiries, $days) . '</div>';
$rows = [];
foreach (ENQUIRIES as $k => $name) {
    $rows[] = [$name, (int) ($sum['events'][$k] ?? 0)];
}
echo '<div>' . bars($rows, 0, 'Enquiries by kind');
$others = [];
foreach (OTHER_TAPS as $k => $name) {
    $others[] = h($name) . ' <b>' . n((int) ($sum['events'][$k] ?? 0)) . '</b>';
}
echo '<p class="st-also">Also counted: ' . implode(', ', $others) . '</p></div></div>'
    . '<p class="st-note">A tap opens WhatsApp, the phone or email; we cannot see whether the message was then sent. Requests sent from Find a home are confirmed.</p></section>';

// B. Visitors over time.
$perVisitor = $visitors > 0 ? number_format($views / $visitors, 1) : '0';
echo '<section class="st-sec st-visits" aria-labelledby="st-vis-title"><div class="st-sec__head"><span class="callout" aria-hidden="true">B</span>'
    . '<h2 id="st-vis-title">Visitors</h2></div>'
    . '<dl class="st-figures"><div><dt>Visitors</dt><dd>' . n($visitors) . change($visitors, $prev['visitors'], $days) . '</dd></div>'
    . '<div><dt>Page views</dt><dd>' . n($views) . change($views, $prev['views'], $days) . '</dd></div>'
    . '<div><dt>Pages per visitor</dt><dd>' . h($perVisitor) . '</dd></div></dl>'
    . '<figure class="st-chart"><figcaption class="st-chart__cap">Visitors each day</figcaption>'
    . '<div class="st-chart__plot" data-chart aria-hidden="true"></div>'
    . '<div class="visually-hidden"><table><caption>Visitors, page views and enquiries each day</caption><thead><tr><th scope="col">Day</th><th scope="col">Visitors</th><th scope="col">Page views</th><th scope="col">Enquiries</th></tr></thead><tbody>';
foreach ($series as $s) {
    echo '<tr><th scope="row">' . h($s['label']) . '</th><td>' . $s['v'] . '</td><td>' . $s['p'] . '</td><td>' . $s['q'] . '</td></tr>';
}
echo '</tbody></table></div></figure>'
    . '<p class="st-note">A visitor is counted once a day. The same person on another day, or on another device, counts again.</p></section>';

// C. Pages.
arsort($sum['pages']);
echo '<section class="st-sec st-pages" aria-labelledby="st-pages-title"><div class="st-sec__head"><span class="callout" aria-hidden="true">C</span>'
    . '<h2 id="st-pages-title">Pages</h2></div>';
if (!$sum['pages']) {
    echo '<p class="st-none">Nothing counted yet.</p>';
} else {
    $max = max(1, max($sum['pages']));
    echo '<div class="st-table-wrap"><table class="st-table"><thead><tr><th scope="col">Page</th><th scope="col">Views</th><th scope="col">Enquiries</th></tr></thead><tbody>';
    foreach (array_slice($sum['pages'], 0, 25, true) as $path => $v) {
        $name = $labels[$path] ?? ($path === '/404' ? 'Page not found' : $path);
        echo '<tr><th scope="row"><span class="st-table__name">' . h($name) . '</span><span class="st-table__path">' . h($path) . '</span>'
            . '<span class="st-bars__track" aria-hidden="true"><span class="st-bars__fill" style="width:' . max(1, (int) round($v / $max * 100)) . '%"></span></span></th>'
            . '<td>' . n((int) $v) . '</td><td>' . n((int) ($sum['page_enquiries'][$path] ?? 0)) . '</td></tr>';
    }
    echo '</tbody></table></div>';
}
echo '</section>';

// D. Where visitors come from.
echo '<section class="st-sec st-from" aria-labelledby="st-from-title"><div class="st-sec__head"><span class="callout" aria-hidden="true">D</span>'
    . '<h2 id="st-from-title">Where visitors come from</h2></div><div class="st-from__grid">'
    . '<div><h3 class="st-sub">Arrived from</h3>' . bars(ranked($sum['sources'], SOURCES), $visitors, 'Arrived from', 'visitors') . '</div>'
    . '<div><h3 class="st-sub">Country</h3>' . bars(ranked($sum['regions'], REGIONS), $visitors, 'Country', 'visitors') . '</div>'
    . '<div><h3 class="st-sub">Device</h3>' . bars(ranked($sum['devices'], DEVICES), $visitors, 'Device', 'visitors') . '</div>'
    . '</div><p class="st-note">Country is worked out from the time zone on the visitor\'s device, so it is a good guide rather than exact. "Direct or unknown" includes links opened from WhatsApp, email and typed addresses.</p></section>';

if ($empty) {
    echo '<p class="st-empty">Nothing has been counted in this period yet. Counting starts with the first visit after the website goes live.</p>';
}

echo '<footer class="st-foot"><table class="title-block st-foot__block"><tr><td colspan="2"><small>Project</small><b>SASA Properties</b></td><td><small>Sheet</small><b>Status</b></td></tr>'
    . '<tr><td><small>Drawing</small><b>Record of visits</b></td><td><small>Period</small><b>' . $days . ' days</b></td><td><small>Issued</small><b>' . h($today->format('j M Y')) . '</b></td></tr></table></footer></main>';
echo '<script type="application/json" id="st-data">' . json_encode($series, JSON_HEX_TAG | JSON_HEX_AMP) . '</script>'
    . '<script src="' . asset('status.js') . '" defer></script></body></html>';
