<?php
/**
 * SASA Properties: shared server code for send.php, track.php and /status/.
 * Not a page: .htaccess refuses direct requests for it.
 *
 *   sasa_settings()      the settings from sasa-mail.php (next to public_html, never in the repository), over defaults
 *   sasa_store()         the private folder for counts (next to public_html, so no browser can reach it)
 *   sasa_today()         today's date in the UK, the day every count belongs to
 *   sasa_visitor_ip()    the visitor's network address, used only to make a key and never stored
 *   sasa_update_json()   locked read, change, write of one counts file
 *   sasa_close_day()     replaces a past day's visitor codes with their count
 *   sasa_read_day()      one day's totals, without the visitor codes
 *
 * Works on PHP 7.4 and later.
 */
declare(strict_types=1);

function sasa_settings(): array
{
    static $settings = null;
    if ($settings !== null) {
        return $settings;
    }
    $defaults = [
        'to' => 'admin@bosasaglobal.com',
        'from' => 'website@bosasaglobal.com',
        'from_name' => 'SASA Properties website',
        'smtp_host' => '',          // empty uses PHP mail()
        'smtp_port' => 465,
        'smtp_secure' => 'ssl',     // ssl (port 465), tls (STARTTLS, port 587) or none (testing only)
        'smtp_user' => '',
        'smtp_pass' => '',
        'smtp_verify' => true,      // check the mail server's certificate
        'rate_dir' => '',           // where send counts are kept; empty uses the system temp folder
        'salt' => 'sasa',           // mixed into stored keys, so they are never plain addresses
        'stats_dir' => '',          // where visit counts are kept; empty uses sasa-stats next to public_html
        'status_hash' => '',        // password_hash() of the /status password; empty keeps /status closed
    ];
    $root = isset($_SERVER['DOCUMENT_ROOT']) ? rtrim((string) $_SERVER['DOCUMENT_ROOT'], '/') : __DIR__;
    foreach ([getenv('SASA_MAIL_CONFIG') ?: '', dirname($root) . '/sasa-mail.php', dirname(__DIR__) . '/sasa-mail.php'] as $file) {
        if ($file !== '' && is_file($file)) {
            $custom = include $file;
            if (is_array($custom)) {
                return $settings = array_merge($defaults, $custom);
            }
        }
    }
    return $settings = $defaults;
}

/** The private counts folder, created on first use. Returns '' if it cannot be written. */
function sasa_store(): string
{
    $dir = (string) sasa_settings()['stats_dir'];
    if ($dir === '') {
        $root = isset($_SERVER['DOCUMENT_ROOT']) ? rtrim((string) $_SERVER['DOCUMENT_ROOT'], '/') : __DIR__;
        $dir = dirname($root) . '/sasa-stats';
    }
    $dir = rtrim($dir, '/');
    if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) {
        return '';
    }
    return is_writable($dir) ? $dir : '';
}

function sasa_today(): string
{
    return (new DateTimeImmutable('now', new DateTimeZone('Europe/London')))->format('Y-m-d');
}

function sasa_visitor_ip(): string
{
    return (string) ($_SERVER['REMOTE_ADDR'] ?? '');
}

/** Reads a JSON file under an exclusive lock, lets $change edit it, writes it back. */
function sasa_update_json(string $file, callable $change): void
{
    $fh = @fopen($file, 'c+');
    if ($fh === false) {
        return;
    }
    if (flock($fh, LOCK_EX)) {
        $raw = stream_get_contents($fh);
        $data = $raw ? json_decode($raw, true) : [];
        $data = $change(is_array($data) ? $data : []);
        ftruncate($fh, 0);
        rewind($fh);
        fwrite($fh, json_encode($data, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE));
        fflush($fh);
        flock($fh, LOCK_UN);
    }
    fclose($fh);
}

/** Closes a past day: the mixed visitor codes are replaced by their count, so they cannot be linked to anyone. */
function sasa_close_day(array $d): array
{
    if (isset($d['ids'])) {
        $d['visitors'] = count($d['ids']);
        unset($d['ids']);
    }
    return $d;
}

/** The totals for one day, or null if nothing was counted that day. Never returns the visitor codes. */
function sasa_read_day(string $store, string $day): ?array
{
    $file = "$store/day-$day.json";
    if (!is_file($file)) {
        return null;
    }
    $d = json_decode((string) @file_get_contents($file), true);
    if (!is_array($d)) {
        return null;
    }
    $d['visitors'] = $d['visitors'] ?? count($d['ids'] ?? []);
    unset($d['ids']);
    return $d;
}
