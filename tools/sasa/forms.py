"""Forms rendered from data/forms.json. The same file is copied into the built site for send.php, which checks
every answer against it again on the server, so the browser and the server can never disagree about a field.

  form(key, texts)   a multi-step form: one fieldset per step, then "check and send" with the confirmations.
                     texts carries the page's own copy for the sent and fallback states (data/rent.json "request").

Behaviour lives in src/js/20-form.js; styles in src/css/42-form.css. Without JavaScript every step shows at once
and the form posts to send.php as a normal form, so it still works.
"""
import json
from html import escape

from .config import DATA, SITE
from .icons import icon

FORMS = json.loads((DATA / "forms.json").read_text(encoding="utf-8"))
ENDPOINT = "/send.php"


def _hint_error(fid, f):
    hint = f'<p class="field__hint" id="{fid}-hint">{escape(f["hint"])}</p>' if f.get("hint") else ""
    error = f'<p class="field__error" id="{fid}-error" hidden>{escape(f.get("error", ""))}</p>'
    described = " ".join(x for x in (f"{fid}-hint" if f.get("hint") else "", f"{fid}-error") if x)
    return hint, error, described


def _label_text(f):
    """The visible label, plus the student wording for fields that change with the work status."""
    optional = "" if f.get("required") else ' <span class="field__optional">(optional)</span>'
    if f.get("required") and f.get("optional_when"):
        # Required unless another answer says otherwise (optional_when); 20-form.js shows this note then.
        optional = ' <span class="field__optional" data-optional-note hidden>(optional)</span>'
    if f.get("student_label"):
        return (f'<span data-label="{escape(f["label"])}" data-label-student="{escape(f["student_label"])}">'
                f'{escape(f["label"])}</span>{optional}')
    return f"{escape(f['label'])}{optional}"


def _field(form_key, f):
    fid = f"{form_key}-{f['name']}"
    hint, error, described = _hint_error(fid, f)
    req = " required" if f.get("required") else ""
    name = escape(f["name"])
    t = f["type"]

    if t == "choice":
        opts = "".join(
            f'<label class="choice"><input type="radio" name="{name}" value="{escape(o)}"{req}><span>{escape(o)}</span></label>'
            for o in f["options"])
        return (f'<fieldset class="field field--choice" data-field="{name}" aria-describedby="{described}">'
                f'<legend class="field__label">{_label_text(f)}</legend>{hint}<div class="choices">{opts}</div>{error}</fieldset>')

    common = f'id="{fid}" name="{name}" aria-describedby="{described}"{req}'
    if f.get("max") and t != "number":
        common += f' maxlength="{f["max"]}"'
    if f.get("autocomplete"):
        common += f' autocomplete="{f["autocomplete"]}"'
    if t == "select":
        opts = '<option value="">Choose one</option>' + "".join(f"<option>{escape(o)}</option>" for o in f["options"])
        control = f'<select {common}>{opts}</select>'
    elif t == "textarea":
        control = f'<textarea {common} rows="3"></textarea>'
    elif t == "number":
        control = f'<input {common} type="number" inputmode="numeric" min="{f["min"]}" max="{f["max"]}" step="1">'
    else:
        control = f'<input {common} type="{t}"' + (' inputmode="tel"' if t == "tel" else "") + ">"
    return (f'<div class="field" data-field="{name}"><label class="field__label" for="{fid}">{_label_text(f)}</label>'
            f'{hint}{control}{error}</div>')


def _confirm(form_key, c):
    fid = f"{form_key}-{c['name']}"
    return (f'<div class="field field--check" data-field="{escape(c["name"])}"><label class="check" for="{fid}">'
            f'<input type="checkbox" id="{fid}" name="{escape(c["name"])}" value="Yes" required aria-describedby="{fid}-error">'
            f'<span>{escape(c["label"])}</span></label>'
            f'<p class="field__error" id="{fid}-error" hidden>{escape(c["error"])}</p></div>')


def form(key, texts):
    spec = FORMS[key]
    titles = [s["title"] for s in spec["steps"]] + [spec["review_title"]]
    progress = "".join(f'<li data-step-dot><span class="form__dot" aria-hidden="true">{n}</span>'
                       f'<span class="form__dot-label">{escape(t)}</span></li>' for n, t in enumerate(titles, 1))
    steps = "".join(
        f'<fieldset class="form__step" data-step><legend class="form__legend" tabindex="-1">{escape(s["title"])}</legend>'
        f'{"".join(_field(key, f) for f in s["fields"])}</fieldset>' for s in spec["steps"])
    review = (f'<fieldset class="form__step" data-step data-review-step><legend class="form__legend" tabindex="-1">'
              f'{escape(spec["review_title"])}</legend><div class="review" data-review></div>'
              f'{"".join(_confirm(key, c) for c in spec["confirm"])}'
              f'<p class="form__privacy">We use these details to find you a home and to check your suitability as a tenant. '
              f'See our <a href="/privacy/">privacy notice</a>.</p></fieldset>')
    ph = SITE["phones"]["uk"]
    done = (f'<div class="form__done" data-done hidden tabindex="-1">'
            f'<div data-sent hidden><span class="form__done-icon">{icon("check")}</span>'
            f'<h3 class="form__done-title">{escape(texts["sent_title"])}</h3><p>{escape(texts["sent_text"])}</p></div>'
            f'<div data-fallback hidden><h3 class="form__done-title">{escape(texts["fallback_title"])}</h3><p>{escape(texts["fallback_text"])}</p>'
            f'<div class="actions"><a class="btn btn--solid" href="#" data-send-wa>{icon("whatsapp")}Send on WhatsApp</a>'
            f'<a class="btn btn--line" href="#" data-send-email>{icon("mail")}Send by email</a></div></div></div>')
    # The trap field is hidden from people and assistive tech; bots that fill every field give themselves away.
    trap = ('<div class="form__trap" aria-hidden="true"><label>Leave this empty'
            '<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>')
    schema = json.dumps({"form": key, **{k: spec[k] for k in ("heading", "subject", "steps", "review_title", "confirm")}},
                        separators=(",", ":")).replace("</", "<\\/")
    return (f'<form class="form" id="{key}-form" action="{ENDPOINT}" method="post" novalidate data-form="{key}"'
            f' data-email="{escape(SITE["email"])}" data-wa="{ph["wa"]}">'
            f'<input type="hidden" name="form" value="{key}"><input type="hidden" name="elapsed" value="">{trap}'
            f'<ol class="form__progress" aria-label="Steps">{progress}</ol>'
            f'<p class="visually-hidden" aria-live="polite" data-status></p>'
            f'{steps}{review}'
            f'<p class="form__error" role="alert" data-error></p>'
            f'<div class="form__nav" data-nav><button class="btn btn--line" type="button" data-back hidden>Back</button>'
            f'<button class="btn btn--solid" type="submit" data-next>Send request</button></div>{done}'
            f'<script type="application/json" data-schema>{schema}</script></form>')
