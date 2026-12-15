<?php
/**
 * SASA Properties: the website's form sender. One file for every form on the site.
 *
 * What it does
 *   1. Accepts a POST from a form on this site: JSON from the page script, or a normal form post without script.
 *   2. Checks every answer against send-forms.json, the same definition the page was built from
 *      (data/forms.json in the source). Unknown forms and unknown fields are ignored.
 *   3. Stops spam quietly: a hidden trap field, a minimum time on the page, and at most 5 sends an hour per visitor.
 *   4. Emails the request to the SASA inbox as plain text, with Reply-To set to the visitor, over SMTP when
 *      configured (recommended) or PHP mail() otherwise.
 *
 * Settings live outside the website folder, in sasa-mail.php next to public_html (never in the repository).
 * See deploy/sasa-mail.example.php and DEPLOY.md. Works on PHP 7.4 and later.
 *
 * Replies
 *   JSON  {"ok":true}  |  {"ok":false,"error":"invalid","field":"email","message":"..."}  (422)
 *         {"ok":false,"error":"limit"} (429)  |  {"ok":false,"error":"send"} (502)  |  other errors (400, 403, 405, 413)
 *   A normal form post gets a short page instead, with a link back.
 */
declare(strict_types=1);

const FORMS_FILE = __DIR__ . '/send-forms.json';
const MAX_BODY = 32768;        // bytes; the longest real request is well under this
const LIMIT = 5;               // sends per visitor
const WINDOW = 3600;           // seconds
const MIN_MS = 3000;           // a person cannot fill the form faster than this

// ---------------------------------------------------------------------------------------------------------------
// Settings

function settings(): array
{
    $defaults = [
        'to' => 'admin@bosasaglobal.com',
        'from' => 'website@bosasaglobal.com',
        'from_name' => 'SASA Properties website',
        'smtp_host' => '',          // e.g. mail.bosasaglobal.com; empty uses PHP mail()
        'smtp_port' => 465,
        'smtp_secure' => 'ssl',     // ssl (port 465), tls (STARTTLS, port 587) or none (testing only)
        'smtp_user' => '',
        'smtp_pass' => '',
        'smtp_verify' => true,      // check the mail server's certificate
        'rate_dir' => '',           // where send counts are kept; empty uses the system temp folder
        'salt' => 'sasa',           // mixed into the stored visitor key, so stored keys are not plain addresses
    ];
    $root = isset($_SERVER['DOCUMENT_ROOT']) ? rtrim((string) $_SERVER['DOCUMENT_ROOT'], '/') : __DIR__;
    foreach ([getenv('SASA_MAIL_CONFIG') ?: '', dirname($root) . '/sasa-mail.php', dirname(__DIR__) . '/sasa-mail.php'] as $file) {
        if ($file !== '' && is_file($file)) {
            $custom = include $file;
            if (is_array($custom)) {
                return array_merge($defaults, $custom);
            }
        }
    }
    return $defaults;
}

// ---------------------------------------------------------------------------------------------------------------
// Replies

function wants_json(): bool
{
    $type = $_SERVER['CONTENT_TYPE'] ?? '';
    $accept = $_SERVER['HTTP_ACCEPT'] ?? '';
    return stripos($type, 'application/json') !== false || stripos($accept, 'application/json') !== false;
}

function reply(int $status, array $payload, string $back = '/'): void
{
    http_response_code($status);
    header('Cache-Control: no-store');
    header('X-Content-Type-Options: nosniff');
    if (wants_json()) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
        exit;
    }
    // A normal form post (no script): a short page in the site's colours.
    $ok = !empty($payload['ok']);
    $title = $ok ? 'Request sent' : 'Your request was not sent';
    $text = $ok
        ? 'Thank you. We have your request and will be in touch.'
        : ($payload['message'] ?? 'Something went wrong. Please go back and try again, or message us on WhatsApp on +44 7523 624880.');
    header('Content-Type: text/html; charset=utf-8');
    $h = static function (string $s): string { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); };
    echo '<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        . '<meta name="robots" content="noindex"><title>' . $h($title) . ' | SASA Properties</title>'
        . '<style>body{margin:0;font:17px/1.6 system-ui,sans-serif;background:#F6F5F0;color:#14432E}'
        . 'main{max-width:560px;margin:12vh auto;padding:0 24px}h1{font-size:34px;line-height:1.1;margin:0 0 12px}'
        . 'a{color:#2C7A38}</style></head><body><main><h1>' . $h($title) . '</h1><p>' . $h($text) . '</p>'
        . '<p><a href="' . $h($back) . '">Back to the website</a></p></main></body></html>';
    exit;
}

// ---------------------------------------------------------------------------------------------------------------
// Checking answers

function clean(string $v, bool $multiline): string
{
    $v = str_replace(["\r\n", "\r"], "\n", $v);
    // Drop control characters (keeping new lines in long answers) and invisible formatting characters.
    $v = (string) preg_replace($multiline ? '/[^\P{C}\n]/u' : '/\p{C}/u', '', $v);
    return trim($multiline ? (string) preg_replace("/\n{3,}/", "\n\n", $v) : (string) preg_replace('/\s+/u', ' ', $v));
}

function length(string $v): int
{
    return function_exists('mb_strlen') ? mb_strlen($v, 'UTF-8') : strlen($v);
}

/** Returns [answers, null] or [null, [field, message]]. */
function check(array $spec, array $in): array
{
    $out = [];
    foreach ($spec['steps'] as $step) {
        foreach ($step['fields'] as $f) {
            $name = $f['name'];
            $raw = $in[$name] ?? '';
            if (!is_string($raw) && !is_int($raw) && !is_float($raw)) {
                return [null, [$name, $f['error'] ?? 'Please check this answer.']];
            }
            $v = clean((string) $raw, $f['type'] === 'textarea');
            $bad = false;
            if ($v === '') {
                $bad = !empty($f['required']);
            } elseif (isset($f['max']) && $f['type'] !== 'number' && length($v) > (int) $f['max']) {
                $bad = true;
            } else {
                switch ($f['type']) {
                    case 'email':
                        $bad = filter_var($v, FILTER_VALIDATE_EMAIL) === false;
                        break;
                    case 'tel':
                        $bad = !preg_match('/^[0-9+()\s.-]{6,40}$/', $v);
                        break;
                    case 'number':
                        $bad = !preg_match('/^\d{1,7}$/', $v) || (int) $v < (int) $f['min'] || (int) $v > (int) $f['max'];
                        break;
                    case 'choice':
                    case 'select':
                        $bad = !in_array($v, $f['options'], true);
                        break;
                }
            }
            if ($bad) {
                return [null, [$name, $f['error'] ?? 'Please check this answer.']];
            }
            $out[$name] = $v;
        }
    }
    foreach ($spec['confirm'] as $c) {
        $v = $in[$c['name']] ?? '';
        if ($v !== 'Yes' && $v !== true && $v !== 'on') {
            return [null, [$c['name'], $c['error']]];
        }
    }
    return [$out, null];
}

// ---------------------------------------------------------------------------------------------------------------
// Spam limits

function over_limit(array $cfg): bool
{
    $dir = $cfg['rate_dir'] !== '' ? $cfg['rate_dir'] : sys_get_temp_dir() . '/sasa-forms';
    if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) {
        return false;   // cannot count: let the request through rather than lose a real tenant
    }
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? 'unknown');
    $file = $dir . '/' . hash('sha256', $cfg['salt'] . '|' . $ip) . '.json';
    $fh = @fopen($file, 'c+');
    if (!$fh) {
        return false;
    }
    flock($fh, LOCK_EX);
    $now = time();
    $times = json_decode((string) stream_get_contents($fh), true);
    $times = array_values(array_filter(is_array($times) ? $times : [], static function ($t) use ($now) {
        return is_int($t) && $t > $now - WINDOW;
    }));
    $over = count($times) >= LIMIT;
    if (!$over) {
        $times[] = $now;
    }
    ftruncate($fh, 0);
    rewind($fh);
    fwrite($fh, json_encode($times));
    flock($fh, LOCK_UN);
    fclose($fh);
    return $over;
}

// ---------------------------------------------------------------------------------------------------------------
// Email

function header_safe(string $v): string
{
    return trim((string) preg_replace('/[\r\n\t]+/', ' ', $v));
}

function encode_header(string $v): string
{
    return preg_match('/[^\x20-\x7E]/', $v) ? '=?UTF-8?B?' . base64_encode($v) . '?=' : $v;
}

/** A display name for From or Reply-To: encoded when it is not plain ASCII, quoted otherwise. */
function display_name(string $v): string
{
    $v = header_safe($v);
    return preg_match('/[^\x20-\x7E]/', $v) ? encode_header($v) : '"' . addcslashes($v, '"\\') . '"';
}

function compose(array $spec, array $answers, string $page): array
{
    $subject = preg_replace_callback('/\{(\w+)\}/', static function ($m) use ($answers) {
        return $answers[$m[1]] ?? '';
    }, $spec['subject']);
    $subject = header_safe(function_exists('mb_substr') ? mb_substr((string) $subject, 0, 150, 'UTF-8') : substr((string) $subject, 0, 150));

    $student = ($answers['work'] ?? '') === 'Student';
    $when = new DateTime('now', new DateTimeZone('Europe/London'));
    $lines = [$spec['heading'], 'Sent from ' . $page . ' on ' . $when->format('j F Y \a\t H:i'), ''];
    foreach ($spec['steps'] as $step) {
        $lines[] = strtoupper($step['title']);
        foreach ($step['fields'] as $f) {
            $v = $answers[$f['name']] ?? '';
            if ($v === '') {
                continue;
            }
            $label = $student && !empty($f['student_label']) ? $f['student_label'] : $f['label'];
            $shown = isset($f['summary']) ? str_replace('{value}', $v, $f['summary']) : $v;
            $lines[] = $label . ': ' . str_replace("\n", "\n    ", $shown);
        }
        $lines[] = '';
    }
    foreach ($spec['confirm'] as $c) {
        $lines[] = 'Confirmed: ' . $c['label'];
    }
    $lines[] = '';
    $lines[] = 'Reply to this email to answer ' . ($answers['name'] ?? 'the sender') . ' directly.';
    return [$subject, implode("\r\n", $lines)];
}

function message(array $cfg, string $subject, string $body, string $reply_to, string $reply_name): string
{
    $domain = substr(strrchr($cfg['from'], '@') ?: '@localhost', 1);
    $headers = [
        'Date: ' . date('r'),
        'From: ' . display_name($cfg['from_name']) . ' <' . $cfg['from'] . '>',
        'To: <' . $cfg['to'] . '>',
        'Subject: ' . encode_header($subject),
        'Message-ID: <' . bin2hex(random_bytes(12)) . '@' . $domain . '>',
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: base64',
        'X-Mailer: SASA website',
    ];
    if ($reply_to !== '') {
        array_splice($headers, 3, 0, 'Reply-To: ' . display_name($reply_name) . ' <' . $reply_to . '>');
    }
    return implode("\r\n", $headers) . "\r\n\r\n" . rtrim(chunk_split(base64_encode($body), 76, "\r\n"));
}

function smtp_send(array $cfg, string $data): bool
{
    $secure = $cfg['smtp_secure'];
    $remote = ($secure === 'ssl' ? 'ssl://' : 'tcp://') . $cfg['smtp_host'] . ':' . (int) $cfg['smtp_port'];
    $ctx = stream_context_create(['ssl' => [
        'verify_peer' => (bool) $cfg['smtp_verify'],
        'verify_peer_name' => (bool) $cfg['smtp_verify'],
        'allow_self_signed' => !$cfg['smtp_verify'],
    ]]);
    $fp = @stream_socket_client($remote, $errno, $errstr, 15, STREAM_CLIENT_CONNECT, $ctx);
    if (!$fp) {
        error_log("SASA send.php: cannot reach {$cfg['smtp_host']} ($errno $errstr)");
        return false;
    }
    stream_set_timeout($fp, 20);

    $read = static function () use ($fp): string {
        $all = '';
        while (($line = fgets($fp, 1024)) !== false) {
            $all .= $line;
            if (strlen($line) < 4 || $line[3] === ' ') {
                break;
            }
        }
        return $all;
    };
    $say = static function (string $cmd, array $ok, string $log = '') use ($fp, $read): bool {
        if ($cmd !== '') {
            fwrite($fp, $cmd . "\r\n");
        }
        $answer = $read();
        if (!in_array((int) substr($answer, 0, 3), $ok, true)) {
            error_log('SASA send.php: SMTP ' . ($log !== '' ? $log : $cmd) . ' failed: ' . trim($answer));
            return false;
        }
        return true;
    };

    $host = header_safe((string) ($_SERVER['SERVER_NAME'] ?? 'localhost'));
    $ok = $say('', [220], 'greeting') && $say('EHLO ' . $host, [250]);
    if ($ok && $secure === 'tls') {
        $ok = $say('STARTTLS', [220])
            && stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLSv1_2_CLIENT | STREAM_CRYPTO_METHOD_TLSv1_3_CLIENT)
            && $say('EHLO ' . $host, [250]);
    }
    if ($ok && $cfg['smtp_user'] !== '') {
        $ok = $say('AUTH LOGIN', [334])
            && $say(base64_encode($cfg['smtp_user']), [334], 'user')
            && $say(base64_encode($cfg['smtp_pass']), [235], 'password');
    }
    // Lines starting with a dot are doubled, as SMTP requires.
    $ok = $ok && $say('MAIL FROM:<' . $cfg['from'] . '>', [250])
        && $say('RCPT TO:<' . $cfg['to'] . '>', [250, 251])
        && $say('DATA', [354])
        && $say(preg_replace('/^\./m', '..', $data) . "\r\n.", [250], 'message');
    fwrite($fp, "QUIT\r\n");
    fclose($fp);
    return $ok;
}

function deliver(array $cfg, string $subject, string $body, string $reply_to, string $reply_name): bool
{
    $data = message($cfg, $subject, $body, $reply_to, $reply_name);
    if ($cfg['smtp_host'] !== '') {
        return smtp_send($cfg, $data);
    }
    // PHP mail(): To and Subject go as arguments, so take them out of the header block.
    [$head, $text] = explode("\r\n\r\n", $data, 2);
    $head = implode("\r\n", array_filter(explode("\r\n", $head), static function ($h) {
        return stripos($h, 'To:') !== 0 && stripos($h, 'Subject:') !== 0;
    }));
    return @mail($cfg['to'], encode_header($subject), $text, $head, '-f' . $cfg['from']);
}

// ---------------------------------------------------------------------------------------------------------------
// The request

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reply(405, ['ok' => false, 'error' => 'method']);
}

// Only this site's own pages may post here (the browser sends Origin, or at least Referer).
$host = strtolower((string) ($_SERVER['HTTP_HOST'] ?? ''));
$site = (string) preg_replace('/:\d+$/', '', $host);
$source = (string) ($_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? ''));
if ($source !== '' && $source !== 'null' && strtolower((string) parse_url($source, PHP_URL_HOST)) !== $site) {
    reply(403, ['ok' => false, 'error' => 'origin']);
}

if ((int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > MAX_BODY) {
    reply(413, ['ok' => false, 'error' => 'size']);
}

if (wants_json() && stripos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== false) {
    $in = json_decode((string) file_get_contents('php://input', false, null, 0, MAX_BODY), true);
} else {
    $in = $_POST;
}
if (!is_array($in)) {
    reply(400, ['ok' => false, 'error' => 'format']);
}

$forms = json_decode((string) @file_get_contents(FORMS_FILE), true);
$key = is_string($in['form'] ?? null) ? $in['form'] : '';
if (!is_array($forms) || $key === '' || $key[0] === '_' || !isset($forms[$key]['steps'])) {
    reply(400, ['ok' => false, 'error' => 'form']);
}
$spec = $forms[$key];
$page = 'https://' . preg_replace('/[^a-z0-9.:-]/', '', $host) . ($spec['page'] ?? '/');

// Spam: the trap field is filled, or the form was sent faster than a person could. Answer as if it worked,
// so the sender learns nothing, and send nothing.
$elapsed = $in['elapsed'] ?? '';
if (trim((string) ($in['website'] ?? '')) !== '' || (is_numeric($elapsed) && (int) $elapsed < MIN_MS)) {
    reply(200, ['ok' => true], $spec['page'] ?? '/');
}

[$answers, $problem] = check($spec, $in);
if ($problem !== null) {
    reply(422, ['ok' => false, 'error' => 'invalid', 'field' => $problem[0], 'message' => $problem[1]], $spec['page'] ?? '/');
}

$cfg = settings();
if (over_limit($cfg)) {
    reply(429, ['ok' => false, 'error' => 'limit',
        'message' => 'We have had several requests from you in the last hour. Please message us on WhatsApp instead.'], $spec['page'] ?? '/');
}

[$subject, $body] = compose($spec, $answers, $page);
$field = $spec['reply_to'] ?? '';
$reply_to = $field !== '' ? (string) ($answers[$field] ?? '') : '';
if (!deliver($cfg, $subject, $body, $reply_to, (string) ($answers['name'] ?? ''))) {
    reply(502, ['ok' => false, 'error' => 'send'], $spec['page'] ?? '/');
}
reply(200, ['ok' => true], $spec['page'] ?? '/');
