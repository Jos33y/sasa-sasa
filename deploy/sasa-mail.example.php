<?php
/*
 * SASA Properties: mail settings for send.php.
 *
 * Copy this file to sasa-mail.php in the hosting account's home folder, NEXT TO public_html (not inside it),
 * then fill in the password. On Namecheap that is /home/<cpanel user>/sasa-mail.php.
 * Never commit the filled-in copy: it holds a password.
 *
 * The mailbox: in cPanel, Email Accounts, create website@bosasaglobal.com (or use an existing one) and use its
 * password here. Requests are sent from that address to "to", with Reply-To set to the person who filled the form.
 */
return [
    'to' => 'admin@bosasaglobal.com',
    'from' => 'website@bosasaglobal.com',
    'from_name' => 'SASA Properties website',

    // cPanel, Email Accounts, Connect Devices shows these. Port 465 with ssl is the usual Namecheap setting.
    'smtp_host' => 'mail.bosasaglobal.com',
    'smtp_port' => 465,
    'smtp_secure' => 'ssl',
    'smtp_user' => 'website@bosasaglobal.com',
    'smtp_pass' => 'PASTE THE MAILBOX PASSWORD HERE',

    // Leave true. Set false only if Namecheap's certificate does not match mail.bosasaglobal.com
    // (then use the server name cPanel shows, such as server123.web-hosting.com, as smtp_host instead).
    'smtp_verify' => true,

    // Any long random text. Keeps the stored spam counters from being plain visitor addresses.
    'salt' => 'CHANGE THIS TO ANY LONG RANDOM TEXT',
];
