"""LOOK AND FEEL. One palette per user category; every colour, font and shape comes from the PAL table below.
Design choices (from standard UX and psychology principles):
 - high-contrast dark text on light surfaces and white text on deep colours (WCAG AA), forced to light mode so
   text can never turn invisible on dark-mode phones
 - one strong call-to-action colour per theme, generous white space, rounded cards (less visual noise, lower cognitive load)
 - progress bars everywhere (goal-gradient effect), gentle motion only (and none if the user prefers reduced motion)"""

PAL = {
 "School Student": dict(gf="family=Baloo+2:wght@600;800&family=Nunito:wght@400;700;800", head="'Baloo 2',sans-serif", body="'Nunito',sans-serif",
     bg="#FFF8EE", ink="#2B2A4C", mute="#66648A", pri="#D9480F", prid="#A83708", tint="#FFE6D5", line="#F2DCC6", ring="rgba(217,72,15,.25)",
     hero="linear-gradient(135deg,#C2410C 0%,#DB2777 60%,#7C3AED 100%)", rad="22px"),
 "College Student": dict(gf="family=Plus+Jakarta+Sans:wght@600;800&family=Inter:wght@400;600", head="'Plus Jakarta Sans',sans-serif", body="'Inter',sans-serif",
     bg="#F5F3FF", ink="#1E1B4B", mute="#5B5880", pri="#4F46E5", prid="#3730A3", tint="#E8E5FF", line="#DDD6FE", ring="rgba(79,70,229,.25)",
     hero="linear-gradient(135deg,#4F46E5 0%,#7C3AED 55%,#0E7490 100%)", rad="16px"),
 "Working Professional": dict(gf="family=Source+Serif+4:wght@600;700&family=Inter:wght@400;600", head="'Source Serif 4',Georgia,serif", body="'Inter',sans-serif",
     bg="#F3F5F8", ink="#14213D", mute="#5A6578", pri="#1F4E79", prid="#15375A", tint="#E1EAF3", line="#D5DCE6", ring="rgba(31,78,121,.25)",
     hero="linear-gradient(135deg,#14213D 0%,#1F4E79 100%)", rad="10px"),
}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?@GF@&display=swap');
:root{color-scheme:light;}
html{font-size:@FS@;}
html,body,.stApp,[data-testid="stAppViewContainer"]{background:@BG@ !important;color:@INK@;font-family:@BODY@;}
header[data-testid="stHeader"]{background:transparent !important;}
#MainMenu,footer,.stDeployButton,[data-testid="stToolbar"]{visibility:hidden;}
.block-container{max-width:1100px;padding-top:1.5rem;}
h1,h2,h3,h4{font-family:@HEAD@ !important;color:@INK@ !important;letter-spacing:-.01em;}
[data-testid="stMarkdownContainer"],[data-testid="stWidgetLabel"] p,button p,input,textarea{font-family:@BODY@;}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stWidgetLabel"] *,[data-testid="stRadio"] label *,
[data-testid="stCheckbox"] label *,[data-testid="stToggle"] label *,[data-testid="stExpander"] summary *,[data-testid="stTabs"] button *,
[data-testid="stAlert"] *,[data-testid="stTable"] *,[data-testid="stSidebar"] label *{color:@INK@ !important;}
[data-testid="stCaptionContainer"] *{color:@MUTE@ !important;}
[data-testid="stMarkdownContainer"] a{color:@PRI@ !important;font-weight:600;}
/* inputs: always white with dark text so you can see what you type */
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]>div,[data-testid="stNumberInput"] div[data-baseweb="input"]{background:#fff !important;border:1.5px solid @LINE@ !important;border-radius:@RAD@ !important;}
input,textarea{color:@INK@ !important;-webkit-text-fill-color:@INK@ !important;background:transparent !important;}
input::placeholder,textarea::placeholder{color:#8B8BA7 !important;-webkit-text-fill-color:#8B8BA7 !important;}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within,[data-baseweb="select"]:focus-within>div{border-color:@PRI@ !important;box-shadow:0 0 0 3px @RING@ !important;}
[data-baseweb="select"] *{color:@INK@ !important;}
[data-baseweb="popover"] ul,[data-baseweb="popover"] li{background:#fff !important;}
[data-baseweb="popover"] li *{color:@INK@ !important;}
/* buttons */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{background:@PRI@ !important;border:0 !important;border-radius:@RAD@;padding:.6rem 1.4rem;
 font-weight:700;box-shadow:0 4px 0 @PRID@;transition:transform .15s,box-shadow .15s;}
.stButton>button *,.stFormSubmitButton>button *,.stDownloadButton>button *{color:#fff !important;}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-2px);box-shadow:0 7px 0 @PRID@;}
.stButton>button:active{transform:translateY(2px);box-shadow:0 1px 0 @PRID@;}
.st-key-google_btn button{background:#fff !important;border:1.5px solid @LINE@ !important;box-shadow:0 2px 8px rgba(0,0,0,.08) !important;}
.st-key-google_btn button *{color:#1F1F1F !important;}
[data-testid^="stBaseButton-pills"]{border-radius:99px !important;background:#fff !important;border:1.5px solid @LINE@ !important;}
[data-testid^="stBaseButton-pills"] *{color:@INK@ !important;}
[data-testid="stBaseButton-pillsActive"]{background:@PRI@ !important;border-color:@PRI@ !important;}
[data-testid="stBaseButton-pillsActive"] *{color:#fff !important;}
/* cards */
[data-testid="stExpander"],[data-testid="stForm"],[data-testid="stAlert"],div[data-testid="stVerticalBlockBorderWrapper"]:has(>div>div[data-testid="stVerticalBlock"]){background:#fff;border-radius:@RAD@;}
div[data-testid="stVerticalBlockBorderWrapper"]{border-color:@LINE@ !important;border-radius:@RAD@ !important;}
[data-testid="stExpander"]{border:1.5px solid @LINE@;box-shadow:0 6px 20px rgba(30,27,75,.06);}
button[role="tab"]{font-weight:700;}
[data-baseweb="tab-highlight"]{background:@PRI@ !important;}
[data-testid="stSidebar"]{background:#fff !important;border-right:1px solid @LINE@;}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.5rem .7rem;border-radius:12px;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:@TINT@;}
/* building blocks used by the pages */
.hero{background:@HERO@;border-radius:calc(@RAD@ + 8px);padding:2rem 2.2rem;box-shadow:0 14px 34px rgba(30,27,75,.22);margin-bottom:1.2rem;animation:rise .5s ease both;}
[data-testid="stMarkdownContainer"] .hero *{color:#fff !important;}
.hero h1{font-size:2.3rem;line-height:1.15;margin:0 0 .5rem;}
.hero p{font-size:1.05rem;opacity:.95;margin:0 0 .8rem;}
.hero ul{margin:.8rem 0 0;padding-left:1.1rem;line-height:1.9;}
.chip{display:inline-block;background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.45);padding:.2rem .8rem;border-radius:99px;margin:.15rem .3rem .15rem 0;font-size:.85rem;font-weight:600;}
.badge{display:inline-block;background:@TINT@;padding:.25rem .8rem;border-radius:99px;margin:.15rem .3rem .15rem 0;font-weight:700;font-size:.9rem;}
.bar{height:12px;background:@TINT@;border-radius:99px;overflow:hidden;margin:.3rem 0 .6rem;}
.bar>i{display:block;height:100%;background:linear-gradient(90deg,@PRI@,@PRID@);border-radius:99px;transition:width .8s ease;}
.skill{display:grid;grid-template-columns:110px 1fr 46px;gap:10px;align-items:center;margin:.2rem 0;}
.gamecard{background:#fff;border-radius:@RAD@;padding:1rem 1.2rem;margin:.6rem 0 1rem;box-shadow:0 6px 20px rgba(30,27,75,.07);}
.gamecard b{font-family:@HEAD@;font-size:1.3rem;display:block;}
.gamecard span{color:@MUTE@;}
.or{text-align:center;color:@MUTE@;margin:.6rem 0;font-size:.9rem;}
@keyframes rise{from{opacity:0;transform:translateY(8px);}to{opacity:1;transform:none;}}
@media (max-width:640px){.block-container{padding:1rem .8rem !important;}.hero{padding:1.3rem 1.2rem;}.hero h1{font-size:1.65rem;}.skill{grid-template-columns:80px 1fr 40px;}}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important;}}
</style>"""

def css(category, class_num=None):
    t = dict(PAL.get(category, PAL["College Student"]))
    t["fs"] = "19px" if class_num is not None and class_num <= 5 else "16px"   # bigger text for younger children
    out = CSS
    for k, v in t.items(): out = out.replace(f"@{k.upper()}@", v)
    return out

def hero(title, sub, chips=(), extra=""):
    c = "".join(f"<span class='chip'>{x}</span>" for x in chips)
    return f"<div class='hero'><h1>{title}</h1><p>{sub}</p><div>{c}</div>{extra}</div>"

def bar(pct):
    return f"<div class='bar'><i style='width:{max(0, min(100, int(pct)))}%'></i></div>"
