<?php
/**
 * SASA Properties: the visit counter behind /status/. No cookies, nothing sent to anyone else.
 *
 * The page script (src/js/23-count.js) sends one small message per page view, and one per tap on an enquiry
 * button (WhatsApp, call, email, consultation, Investors Hub, Instagram) or sent request. This file adds it
 * to the day's totals in the private counts folder (sasa_store(), next to public_html).
 *
 * Counting each visitor once a day without storing who they are: the network address and browser are mixed
 * with a random key that exists for one day only. The key file is deleted the next day, and at the same time
 * the day's list of mixed codes is replaced by its count, so nothing left can be linked back to a person.
 *
 * Accepts POST, text/plain JSON: {"k":"v"|"e", "p":"/path/", "r":"referrer", "s":"utm_source", "tz":"Europe/London",
 * "w":390, "e":"wa_uk"}. Always answers 204, so a page never waits on it.
 */
declare(strict_types=1);

require __DIR__ . '/sasa-lib.php';

const EVENTS = ['wa_uk', 'wa_ng', 'call_uk', 'call_ng', 'email', 'consult', 'request', 'hub', 'instagram'];
const MAX_KEYS = 200;           // distinct pages or sources a day; the rest count as "other"

function done(): void
{
    http_response_code(204);
    header('Cache-Control: no-store');
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    done();
}
$ua = (string) ($_SERVER['HTTP_USER_AGENT'] ?? '');
if ($ua === '' || preg_match('/bot|crawl|spider|slurp|preview|headless|lighthouse|pingdom|monitor|curl|wget|python|java\//i', $ua)) {
    done();
}
// Only this website's own pages may count.
$host = strtolower((string) ($_SERVER['HTTP_HOST'] ?? ''));
$from = (string) ($_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? ''));
$fromHost = strtolower((string) parse_url($from, PHP_URL_HOST));
$stripPort = static function (string $h): string { return (string) preg_replace('/:\d+$/', '', $h); };
if ($fromHost === '' || $stripPort($fromHost) !== $stripPort($host)) {
    done();
}
$body = file_get_contents('php://input', false, null, 0, 2048);
$in = json_decode((string) $body, true);
if (!is_array($in)) {
    done();
}
$path = strtolower((string) ($in['p'] ?? ''));
if (!preg_match('#^/[a-z0-9/_-]{0,120}$#', $path) || strpos($path, '/status') === 0) {
    done();
}
$kind = $in['k'] ?? '';
$event = (string) ($in['e'] ?? '');
if ($kind !== 'v' && !($kind === 'e' && in_array($event, EVENTS, true))) {
    done();
}
$store = sasa_store();
if ($store === '') {
    done();
}
$day = sasa_today();

// The day's key: made on the first visit of the day. Older keys are deleted and older days closed.
$keyFile = "$store/key-$day";
if (!is_file($keyFile)) {
    @file_put_contents($keyFile, bin2hex(random_bytes(32)), LOCK_EX);
    @chmod($keyFile, 0600);
    foreach (glob("$store/key-*") ?: [] as $old) {
        if ($old !== $keyFile) {
            @unlink($old);
        }
    }
    // Only days changed in the last week can still hold visitor codes; older ones were closed already.
    foreach (glob("$store/day-*.json") ?: [] as $old) {
        if ($old !== "$store/day-$day.json" && (int) @filemtime($old) > time() - 7 * 86400) {
            sasa_update_json($old, 'sasa_close_day');
        }
    }
}
$key = (string) @file_get_contents($keyFile);
if ($key === '') {
    done();
}
$visitor = substr(hash_hmac('sha256', sasa_visitor_ip() . '|' . $ua, $key), 0, 16);

function bump(array &$map, string $name, int $by = 1): void
{
    if (!isset($map[$name]) && count($map) >= MAX_KEYS) {
        $name = 'other';
    }
    $map[$name] = ($map[$name] ?? 0) + $by;
}

function source(array $in, string $host): string
{
    $utm = strtolower(trim((string) ($in['s'] ?? '')));
    if ($utm !== '' && preg_match('/^[a-z0-9._-]{1,40}$/', $utm)) {
        return $utm;
    }
    $refHost = strtolower((string) parse_url((string) ($in['r'] ?? ''), PHP_URL_HOST));
    $refHost = (string) preg_replace('/^(www|m|l|lm)\./', '', $refHost);
    if ($refHost === '' || $refHost === preg_replace('/^www\./', '', preg_replace('/:\d+$/', '', $host))) {
        return 'direct';
    }
    $known = ['google' => 'google', 'bing.' => 'bing', 'duckduckgo' => 'duckduckgo', 'yahoo' => 'yahoo',
              'instagram' => 'instagram', 'facebook' => 'facebook', 'fb.' => 'facebook', 'whatsapp' => 'whatsapp',
              't.me' => 'telegram', 'telegram' => 'telegram', 'linkedin' => 'linkedin', 'lnkd.in' => 'linkedin',
              't.co' => 'x', 'x.com' => 'x', 'twitter' => 'x', 'tiktok' => 'tiktok', 'youtube' => 'youtube',
              'chatgpt' => 'chatgpt', 'openai' => 'chatgpt', 'perplexity' => 'perplexity', 'claude.ai' => 'claude'];
    foreach ($known as $needle => $name) {
        if (strpos($refHost, $needle) !== false) {
            return $name;
        }
    }
    return preg_match('/^[a-z0-9.-]{1,60}$/', $refHost) ? $refHost : 'other';
}

$w = (int) ($in['w'] ?? 0);
$device = $w > 0 && $w < 640 ? 'phone' : ($w > 0 && $w < 1024 ? 'tablet' : 'desktop');
$tz = (string) ($in['tz'] ?? '');
$region = $tz === 'Europe/London' ? 'uk' : ($tz === 'Africa/Lagos' ? 'ng' : 'other');
$source = source($in, $host);

sasa_update_json("$store/day-$day.json", static function (array $d) use ($kind, $event, $path, $visitor, $device, $region, $source): array {
    foreach (['pages', 'sources', 'devices', 'regions', 'events', 'page_enquiries', 'ids'] as $k) {
        $d[$k] = $d[$k] ?? [];
    }
    if ($kind === 'v') {
        $d['views'] = ($d['views'] ?? 0) + 1;
        bump($d['pages'], $path);
        if (!isset($d['ids'][$visitor])) {
            // First page of this visitor today: where they came from, and on what.
            $d['ids'][$visitor] = 1;
            bump($d['sources'], $source);
            bump($d['devices'], $device);
            bump($d['regions'], $region);
        }
    } else {
        bump($d['events'], $event);
        if (!in_array($event, ['hub', 'instagram'], true)) {
            bump($d['page_enquiries'], $path);
        }
    }
    return $d;
});
done();

