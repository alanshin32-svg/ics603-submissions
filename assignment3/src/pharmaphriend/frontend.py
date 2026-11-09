"""Existing HTML interface with embedded public catalog configuration."""

import json

from fastcore.basics import NotStr
from fasthtml import common as ft

from . import catalog as c

Button = ft.Button
Div = ft.Div
Form = ft.Form
H1 = ft.H1
Input = ft.Input
Label = ft.Label
Main = ft.Main
Option = ft.Option
P = ft.P
Script = ft.Script
Section = ft.Section
Select = ft.Select
Span = ft.Span
Style = ft.Style
Textarea = ft.Textarea
Title = ft.Title


def headers() -> tuple[ft.FT, ...]:
    return (
        Style(
            NotStr("""
      :root{color-scheme:light;font-family:Inter,'Avenir Next',ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:#292329;background:#faf7f8;font-synthesis:none;--accent:#941b4c;--accent-dark:#741337;--accent-soft:#f8eaf0;--line:#ebdfe4;--muted:#837780}
      *{box-sizing:border-box}body{margin:0;background:#faf7f8}button,select,textarea,input{font:inherit;color-scheme:light}button{cursor:pointer}
      .shell{min-height:100vh;display:grid;grid-template-columns:340px 1fr}.sidebar{background:#fff;border-right:1px solid var(--line);padding:22px 24px 10px;display:flex;flex-direction:column;gap:10px;min-height:100vh;overflow-y:auto}
      .brand{display:flex;align-items:center;gap:10px;padding:0 8px;font-family:inherit;font-size:18px;font-weight:500;letter-spacing:-.25px;color:#674859}.brandmark{width:35px;height:35px;background:var(--accent-soft);color:var(--accent);border-radius:12px;display:grid;place-items:center;font-size:20px}
      .newchat{background:var(--accent);border:0;color:#fff;border-radius:10px;padding:9px 14px;font-weight:700;text-align:left;box-shadow:0 3px 8px #941b4c25}.newchat:hover,.send-btn:hover{background:var(--accent-dark)}.newchat span{font-size:19px;margin-right:9px;vertical-align:-1px}
      .section-label{font-size:11px;text-transform:uppercase;letter-spacing:1.1px;color:#988b92;font-weight:700;margin:0 8px 7px}.settings-heading{font-size:14px;text-transform:none;letter-spacing:0;color:#553546;font-weight:700;margin:2px 0 7px}.field + .settings-heading{margin-top:21px}.settings-panel{padding:7px 16px;background:#fff;border:1px solid var(--line);border-radius:12px}.settings{display:grid;gap:10px}.field label,.prompt-label{display:block;font-size:11px;font-weight:500;color:#74666e;margin:0 0 5px}.field select,.field input,.prompt{width:100%;border:1px solid #e7dce1;background:#fff;border-radius:9px;padding:8px 10px;color:#30272d;font-size:11px;outline:none}.field select:focus,.field input:focus,.prompt:focus,.composer:focus{border-color:#c26689;box-shadow:0 0 0 3px #941b4c12}.field select{height:35px}.field input{height:35px}.field.disabled{opacity:.42}.field.disabled select,.field.disabled input{background:#f6f2f4;cursor:not-allowed}.hint{font-size:10px;color:#93868d;margin:4px 1px 0;line-height:1.35}.model-note{margin:0 0 6px;color:#74666e;font-size:11px;font-weight:600;line-height:1.35}.settings + .prompt-box{margin-top:34px}
      .newchat{margin-top:0}.history{display:flex;flex:1;flex-direction:column;min-height:62px;overflow:hidden}.chat-list{flex:1;min-height:46px;overflow-y:auto;border:1px solid var(--line);border-radius:10px;background:#fff;padding:4px}.history-empty{padding:7px 8px;font-size:12px;color:#8f8189}.chat-link{display:block;width:100%;text-align:left;border:0;background:transparent;padding:7px 10px;border-radius:8px;color:#665961;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.chat-link:hover,.chat-link.active{background:var(--accent-soft);color:var(--accent-dark)}.profile{border-top:1px solid var(--line);padding:8px 8px 0;color:#958890;font-size:11px;line-height:1.4}
      .main{min-width:0;display:flex;flex-direction:column;height:100vh}.content{width:min(850px,100%);margin:0 auto;padding:48px 30px 20px;flex:1;display:flex;flex-direction:column;overflow:auto;scroll-behavior:smooth}.welcome{text-align:center;margin:23vh auto auto;max-width:600px}.welcome-brand{position:relative;isolation:isolate;display:flex;align-items:center;justify-content:center;gap:10px;height:58px;margin:0 auto 20px;color:#674859;font-size:17px;font-weight:500}.welcome-brand::before{content:"";position:absolute;z-index:-1;top:0;left:50%;transform:translateX(-50%);width:calc(100vw - 340px);height:100%;background:rgba(255,255,255,.78);backdrop-filter:blur(8px);border-bottom:1px solid #ffffffc9}.welcome-icon{width:48px;height:48px;margin:0;border-radius:15px;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center;font-size:27px}.welcome h1{color:#674859;font-family:inherit;font-size:clamp(30px,3.5vw,40px);font-weight:500;line-height:1.2;letter-spacing:-.5px;margin:0 0 14px}.welcome p{font-size:16px;line-height:1.65;color:#5d4d56;margin:0 auto;max-width:490px}.conversation{display:grid;gap:22px;padding-bottom:28px}.message{display:flex;gap:12px;align-items:flex-start;max-width:90%}.message.user{margin-left:auto;flex-direction:row-reverse}.avatar{width:31px;height:31px;flex:0 0 31px;border-radius:11px;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center;font-size:15px}.bubble{font-size:14px;line-height:1.65;padding:12px 15px;border-radius:4px 14px 14px 14px;background:#fff;border:1px solid var(--line);white-space:normal;overflow-wrap:anywhere}.bubble p{margin:0 0 10px}.bubble p:last-child{margin-bottom:0}.bubble h1,.bubble h2,.bubble h3,.bubble h4{margin:14px 0 7px;line-height:1.3;color:#553546}.bubble h1{font-size:1.35em}.bubble h2{font-size:1.22em}.bubble h3,.bubble h4{font-size:1.1em}.bubble ul,.bubble ol{margin:7px 0;padding-left:22px}.bubble blockquote{margin:8px 0;padding-left:12px;border-left:3px solid #d7a5b9;color:#66545d}.bubble pre{overflow:auto;padding:10px;background:#f7f3f5;border-radius:8px}.bubble code{font-size:.92em;background:#f5eff2;border-radius:4px;padding:1px 4px}.bubble pre code{padding:0;background:transparent}.bubble table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse}.bubble th,.bubble td{border:1px solid var(--line);padding:5px 8px;text-align:left}.bubble .message-meta{margin-top:10px;color:#92858c;font-size:10px;line-height:1.45}.user .bubble{background:#f9edf2;border-color:#f0dfe7;border-radius:14px 4px 14px 14px}.bubble .file-chip{font-size:11px;color:var(--accent-dark);margin-top:8px}.composer-wrap{width:min(850px,100%);margin:0 auto;padding:0 30px 25px}.prompt-box{margin-bottom:10px}.sidebar .prompt-box{margin:0;padding:0;border:0;background:transparent}.prompt-toggle{display:flex;width:100%;align-items:center;justify-content:space-between;gap:12px;border:0;background:transparent;padding:0;margin:3px 0 11px;color:#553546;font-size:14px;font-weight:700;text-align:left;border-radius:0;box-shadow:none;transition:none}.prompt-toggle:hover,.prompt-toggle:active{background:transparent;color:#553546;box-shadow:none;transform:none}.prompt-caret{font-size:12px;line-height:1}.prompt{display:block;resize:none;height:78px;max-height:78px;overflow-y:auto;font-size:11px;line-height:1.5;margin-top:0}.compose-card{background:#fff;border:1px solid #e6dbe0;border-radius:15px;box-shadow:0 5px 18px #39222d0b;padding:12px}.attachment-row{display:none;align-items:center;gap:8px;background:#fbf3f6;border:1px solid #f0dfe7;border-radius:9px;padding:8px 10px;margin-bottom:8px;font-size:12px;color:#66545d}.attachment-row.show{display:flex}.attachment-row button{margin-left:auto;border:0;background:none;color:#8d7e85;font-size:18px;line-height:1}.compose-line{display:flex;gap:10px;align-items:center;justify-content:center;min-height:76px}.composer{display:block;resize:vertical;flex:1;align-self:center;margin-block:auto;height:48px;min-height:48px;max-height:160px;border:1px solid #eee5e9;border-radius:10px;padding:12px 10px;outline:none;font-size:14px;background:#fff;color:#292329;line-height:22px}.composer::placeholder{color:#a0969c}.compose-actions{display:flex;align-items:center;align-self:center;gap:8px;margin-block:auto}.attach-btn,.send-btn{width:40px;height:40px;flex:0 0 40px;padding:0;border:0;border-radius:11px;display:grid;place-items:center;line-height:1}.attach-btn{background:#f7eef2;color:var(--accent);font-size:24px}.send-btn{background:var(--accent);color:#fff;font-size:23px}.compose-note{text-align:center;font-size:10px;color:#a0969c;margin:9px 0 0}.hidden{display:none!important}
      @media(max-width:780px){.shell{grid-template-columns:1fr}.sidebar{padding:16px;gap:16px;border-right:0;border-bottom:1px solid var(--line);min-height:auto;overflow:visible}.brand{display:none}.newchat{margin-top:0}.settings{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.history,.profile{display:none}.content{padding:24px 18px}.welcome-brand::before{width:100vw}.composer-wrap{padding:0 16px 15px}.compose-line{min-height:68px}}
      @media(max-width:480px){.sidebar{padding:12px}.settings{grid-template-columns:1fr 1fr}.field label,.field select,.field input{font-size:10px}.field select,.field input{padding:8px}.welcome h1{font-size:26px}.content{padding:20px 12px}.composer-wrap{padding:0 10px 12px}}
    """)
        ),
        Style(
            NotStr("""
      .main-brandbar{flex:0 0 64px;height:64px;display:flex;align-items:center;padding:8px 30px;background:rgba(255,255,255,.94);backdrop-filter:blur(8px);border:0;border-bottom:1px solid var(--line)}.main-brandbar .welcome-brand{height:auto;justify-content:flex-start;margin:0}.main-brandbar .welcome-brand::before{display:none}.main-brandbar .welcome-icon{width:36px;height:36px;border-radius:11px;font-size:21px}.main>.content{padding-top:28px}
      @media(max-width:780px){.main-brandbar{padding:8px 18px}.main>.content{padding-top:24px}}
    """)
        ),
        Style(
            NotStr("""
      .sidebar{border-right:1px solid var(--line);padding-bottom:22px}.sidebar-lower{display:flex;flex-direction:column;gap:10px;margin-top:0}.sidebar>.newchat{margin-top:auto;margin-bottom:auto}.profile{margin-top:0}.field + .settings-heading{margin-top:10px}.settings-panel{padding:22px 20px}.settings{gap:17px}.field select,.field input{height:38px}.settings + .prompt-box{margin-top:21px}.sidebar .prompt{padding:11px 12px;height:86px;max-height:86px}.history{flex:0 0 auto;min-height:0}.chat-list{height:clamp(70px,12vh,110px);min-height:60px;max-height:110px;flex:0 0 auto;overflow-y:auto}.file-error{margin:6px 2px 0;padding:8px 10px;border:1px solid #ead1da;border-radius:8px;background:#fbf3f6;color:#741337;font-size:11px;line-height:1.4}
    """)
        ),
        Style(
            NotStr("""
      .send-btn:disabled,.newchat:disabled,.attach-btn:disabled{opacity:.65;cursor:wait}.chat-link:disabled{opacity:.6;cursor:wait}.file-error:not(.hidden){display:block}
    """)
        ),
        Style(
            NotStr("""
      .bubble .message-info{margin-top:10px}.bubble .message-info summary{cursor:pointer;color:#92858c;font-size:10px;line-height:1.45;user-select:none}.bubble .message-info summary::marker{color:var(--accent)}.bubble .message-info .message-meta{margin-top:6px}.bubble .usage-details{display:grid;gap:3px}.bubble .usage-details a{color:var(--accent-dark);text-decoration:underline;text-underline-offset:2px}
    """)
        ),
    )


def configuration_script() -> ft.FT:
    # Escape markup delimiters so embedded JSON cannot terminate its script tag.
    data = (
        json.dumps(c.browser_config())
        .replace("<", "\u003c")
        .replace(">", "\u003e")
        .replace("&", "\u0026")
    )
    return Script(NotStr(data), type="application/json", id="app-config")


def page() -> tuple[ft.FT, ...]:
    model_field = Div(
        Label("Choose a model", fr="model"),
        Select(
            *(
                Option(spec.name, value=key, selected=key == c.DEFAULT_MODEL)
                for key, spec in c.MODELS.items()
            ),
            id="model",
        ),
        cls="field",
    )
    settings = Div(
        Div(
            Label("Reasoning effort", fr="reasoning"),
            Select(id="reasoning"),
            id="reasoning-wrap",
            cls="field",
        ),
        Div(
            Label("Temperature", fr="temperature"),
            Input(
                type="number",
                id="temperature",
                placeholder="Model default",
                min=c.MIN_TEMPERATURE,
                max=c.MAX_TEMPERATURE,
                step="0.1",
            ),
            P("Leave blank to use the model default.", cls="hint"),
            id="temp-wrap",
            cls="field",
        ),
        Div(
            Label("Maximum output tokens", fr="max-output"),
            Input(
                type="number",
                id="max-output",
                value=c.DEFAULT_OUTPUT_TOKENS,
                min=c.MIN_OUTPUT_TOKENS,
                max=c.MAX_OUTPUT_TOKENS,
                step="1",
            ),
            cls="field",
        ),
        cls="settings",
    )
    prompt_box = Div(
        Button(
            Span("Edit study instructions", id="prompt-toggle-label"),
            Span("▴", id="prompt-caret", cls="prompt-caret"),
            id="prompt-toggle",
            cls="prompt-toggle",
            aria_expanded="true",
        ),
        Textarea(c.DEFAULT_STUDY_INSTRUCTIONS, id="system-prompt", cls="prompt open"),
        cls="prompt-box",
    )
    sidebar = Div(
        Div(
            P("Model", cls="section-label settings-heading"),
            model_field,
            P("Generation settings", cls="section-label settings-heading"),
            P("“Depends on the selected model.”", cls="model-note"),
            settings,
            prompt_box,
            cls="settings-panel",
        ),
        Button(Span("+"), "New Chat", id="new-chat", cls="newchat"),
        Div(
            Div(
                P("Chats", cls="section-label"),
                Div(
                    Div("Your recent chats will appear here.", cls="history-empty"),
                    id="history-list",
                    cls="chat-list",
                ),
                cls="history",
            ),
            Div(
                "Chats stay in this browser tab and clear when you refresh.",
                cls="profile",
            ),
            cls="sidebar-lower",
        ),
        cls="sidebar",
    )
    welcome = Div(
        H1("What would you like to study today?"),
        P(
            "If you need help, I can suggest a random medication class or give you a short quiz!"
        ),
        cls="welcome",
        id="welcome",
    )
    content = Section(
        welcome, Div(id="conversation", cls="conversation"), cls="content"
    )
    compose_card = Form(
        Input(
            type="file",
            id="file-input",
            accept=".txt,.pdf,text/plain,application/pdf",
            multiple=True,
            cls="hidden",
        ),
        Div(
            Span("", id="file-name"),
            Button("×", type="button", id="remove-file"),
            id="attachment-row",
            cls="attachment-row",
        ),
        P(
            "Only .txt and .pdf files can be attached.",
            id="file-error",
            cls="file-error hidden",
            role="alert",
            aria_live="polite",
        ),
        Div(
            Textarea(
                placeholder="Ask about a medication class, mechanism, or concept…",
                id="message-input",
                cls="composer",
                rows="1",
            ),
            Div(
                Button(
                    "＋",
                    type="button",
                    id="attach-btn",
                    cls="attach-btn",
                    title="Attach a file",
                ),
                Button("↑", type="submit", cls="send-btn", title="Send message"),
                cls="compose-actions",
            ),
            cls="compose-line",
        ),
        id="chat-form",
        cls="compose-card",
    )
    composer = Div(
        compose_card,
        P(
            "For educational purposes only. AI responses are not medical advice. Talk with your doctor about personal medical questions.",
            cls="compose-note",
        ),
        P(
            "Real responses from the selected model · Chats stay in this browser tab.",
            cls="compose-note",
            id="request-status",
            role="status",
            aria_live="polite",
        ),
        cls="composer-wrap",
    )
    main_brandbar = Div(
        Div(Div("💊", cls="welcome-icon"), Span("PharmaPhriend"), cls="welcome-brand"),
        cls="main-brandbar",
    )
    main_area = Div(main_brandbar, content, composer, cls="main")
    return (
        Title("PharmaPhriend"),
        Main(Div(sidebar, main_area, cls="shell")),
        configuration_script(),
        Script(src="/app.js?v=step6-error-messages"),
    )
