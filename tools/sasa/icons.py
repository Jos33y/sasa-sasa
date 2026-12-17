"""Icon set. Line icons on a 24px grid, plus a hexagon-framed variant for feature icons.

Use in pages as {{icon:name}} or {{icon:name:hex}}.
"""

I = lambda d, extra="": f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{extra}>{d}</svg>'
ICONS = {
    "arrow": I('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    "check": I('<path d="M20 6 9 17l-5-5"/>'),
    "check-circle": I('<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.5 2.5L16 9.5"/>'),
    "home": I('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>'),
    "key": I('<circle cx="8" cy="15" r="4"/><path d="m10.8 12.2 8.2-8.2M16 7l3 3M14 9l2 2"/>'),
    "key-flat": I('<circle cx="7.5" cy="12" r="4"/><path d="M11.5 12H21M17.5 12v3.5M20.5 12v2.5"/>'),
    "bed": I('<path d="M3 18V7M3 13h18v5M21 18v-3a4 4 0 0 0-4-4h-7v2"/><circle cx="7" cy="10.5" r="1.8"/>'),
    "chart": I('<path d="M4 20V4M4 20h16"/><path d="m7 15 4-4 3 3 5-6"/><path d="M15 8h4v4"/>'),
    "globe": I('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>'),
    "licence": I('<rect x="3.5" y="5" width="17" height="14" rx="2"/><path d="M7 10h6M7 13.5h4"/><circle cx="16.5" cy="12" r="2"/>'),
    "scales": I('<path d="M12 4v16M8 20h8M5 7h14"/><path d="M5 7 2.5 13a2.5 2.5 0 0 0 5 0zM19 7l-2.5 6a2.5 2.5 0 0 0 5 0z"/>'),
    "lock": I('<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5M12 14.5v2.5"/>'),
    "shield": I('<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8.2 7.5 9.5 4.4-1.3 7.5-4.9 7.5-9.5V6L12 3z"/><path d="m9 12 2 2 4-4"/>'),
    "wrench": I('<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L3.5 17.3a1.8 1.8 0 0 0 2.5 2.5l5.8-5.8a4 4 0 0 0 5.2-5.4l-2.5 2.5-2.3-.6-.6-2.3 2.5-2.5z"/>'),
    "clipboard": I('<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4.5V3h6v1.5M9 10h6M9 14h6M9 18h3"/>'),
    "sofa": I('<path d="M4 11V8a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3"/><path d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2z"/><path d="M5 18v2M19 18v2"/>'),
    "search": I('<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>'),
    "camera": I('<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>'),
    "hammer": I('<path d="m14 7 3-3 3 3-3 3"/><path d="M15.5 8.5 5 19a1.4 1.4 0 0 1-2-2L13.5 6.5"/><path d="M11 4h5"/>'),
    "tag": I('<path d="M3 12V4h8l9 9-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>'),
    "message": I('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-5.1A8 8 0 1 1 21 12z"/>'),
    "phone": I('<path d="M5 4h3.5l1.5 4.5-2.2 1.4a11 11 0 0 0 6.3 6.3l1.4-2.2L20 15.5V19a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
    "mail": I('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>'),
    "calendar": I('<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'),
    "users": I('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 4.6a3.2 3.2 0 0 1 0 6.2M18 14.5a6 6 0 0 1 3 5.5"/>'),
    "pin": I('<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'),
    "heart": I('<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20z"/>'),
    "eye": I('<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>'),
    "instagram": I('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="0.6" fill="currentColor"/>'),
    "telegram": I('<path d="m21 4-18 7 6 2.2L19 7l-8 7.3.3 5.7 3.2-3.8 4 3z"/>'),
    "tiktok": I('<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.2 4.3 5 4.5"/>'),
    "whatsapp": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.14 6.42 2.14 11.87c0 1.74.46 3.45 1.33 4.95L2 22l5.3-1.39a9.9 9.9 0 0 0 4.74 1.2h.01c5.46 0 9.9-4.42 9.9-9.87C21.95 6.42 17.5 2 12.04 2zm0 18.08a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.14.82.84-3.06-.2-.31a8.15 8.15 0 0 1-1.26-4.33c0-4.53 3.7-8.21 8.25-8.21 4.55 0 8.25 3.68 8.25 8.21 0 4.53-3.7 8.21-8.25 8.21zm4.52-6.15c-.25-.12-1.47-.72-1.7-.8-.23-.09-.39-.13-.56.12-.16.25-.64.8-.79.97-.14.16-.29.18-.54.06a6.76 6.76 0 0 1-3.38-2.94c-.26-.44.26-.41.73-1.36.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.83-.2-.48-.4-.41-.56-.42h-.48c-.16 0-.43.06-.66.31-.23.25-.86.84-.86 2.06 0 1.21.88 2.38 1 2.55.13.16 1.73 2.64 4.2 3.7 1.56.67 2.17.73 2.95.61.47-.07 1.47-.6 1.68-1.18.21-.58.21-1.08.14-1.18-.06-.11-.22-.17-.47-.29z"/></svg>',
}



HEX_POINTS = "24,2 44,13.5 44,38.5 24,50 4,38.5 4,13.5"


def icon(name, variant=""):
    """Returns inline SVG for an icon. variant="hex" wraps it in the brand hexagon."""
    svg = ICONS[name]
    if variant != "hex":
        return svg
    inner = svg.replace('<svg viewBox="0 0 24 24"', '<svg x="12" y="14" width="24" height="24" viewBox="0 0 24 24"', 1)
    return (f'<span class="hex-icon" aria-hidden="true"><svg viewBox="0 0 48 52">'
            f'<polygon points="{HEX_POINTS}" class="hex-icon__frame"/>{inner}</svg></span>')
