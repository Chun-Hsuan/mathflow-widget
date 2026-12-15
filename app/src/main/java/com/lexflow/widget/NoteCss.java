package com.lexflow.widget;

/** Reading styles for the note page: ChronoFlow warm paper, ink-gray text, light only. */
final class NoteCss {
    private NoteCss() {
    }

    static final String CSS = ""
            + ":root{--bg:#F9F8F5;--fg:#1B1F24;--muted:#5A6370;--line:rgba(58,63,71,.14);"
            + "--accent:#3A3F47;--accent-soft:rgba(58,63,71,.08);--panel:rgba(255,255,255,.55);}"
            + "html{min-height:100%;background:linear-gradient(180deg,#F9F8F5 0%,#FCFAF6 100%) fixed}"
            + "*{box-sizing:border-box}"
            + "html{-webkit-text-size-adjust:100%}"
            + "body{margin:0;padding:20px 20px 112px;background:transparent;color:var(--fg);"
            + "font-family:sans-serif;font-size:18px;line-height:1.7;word-wrap:break-word}"
            + "header{padding-bottom:6px;margin-bottom:10px;border-bottom:1px solid var(--line)}"
            + ".tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.08em;"
            + "color:var(--accent);background:var(--accent-soft);padding:2px 10px;border-radius:999px}"
            + "h1{font-size:31px;line-height:1.3;margin:10px 0 12px}"
            + ".core{margin:0;padding:12px 14px;background:var(--panel);border:1px solid var(--line);"
            + "border-radius:12px;font-size:17.5px}"
            + "h2{font-size:20px;margin:26px 0 8px;color:var(--accent)}"
            + "p{margin:8px 0}"
            + "ul,ol{margin:6px 0;padding-left:22px}"
            + "li{margin:4px 0}"
            + "li>ul,li>ol{margin:2px 0}"
            + "li>ul>li{color:var(--muted)}"
            + "strong{color:var(--fg)}"
            + "table{display:block;overflow-x:auto;border-collapse:collapse;margin:10px 0;"
            + "font-size:15.5px;line-height:1.55}"
            + "th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;min-width:96px}"
            + "th{background:var(--accent-soft);text-align:left;white-space:nowrap}"
            // math notes: question box, red marks, figures, formulas that may be wider than the screen
            + ".q{margin:4px 0 16px;padding:2px 0 14px 14px;border-left:3px solid var(--line);"
            + "border-bottom:1px solid var(--line);font-size:17.5px;color:var(--muted)}"
            + ".red{color:#B3261E;font-weight:700}"
            + ".fig{margin:12px 0;text-align:center}.fig img{max-width:100%;height:auto}"
            + ".katex{font-size:1.06em}";
}
