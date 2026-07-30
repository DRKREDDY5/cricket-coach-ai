"""Cricket Coach for Everyone — full app: auth, gamified progression, coaching agent."""
from __future__ import annotations
import os, sys
sys.path.insert(0, "src")

import gradio as gr
from cricket_coach.pipeline import coach
from cricket_coach.profile import PlayerProfile
from cricket_coach.news_agent import load_news
from cricket_coach.videos import find_video, embed_html
from cricket_coach.skill_check import CHECKLISTS, evaluate_checklist
from cricket_coach.llm import complete, complete_vision
from cricket_coach.levels import CURRICULUM, SKILLS, get_level, pass_threshold
from cricket_coach.store import (
    sign_up, sign_in, set_challenge, get_passed, is_level_cleared,
    overall_percent, ENABLED as SUPABASE_ENABLED,
)
from cricket_coach.progression_ui import progress_bar_html, skill_map_html

# ── AUTH ─────────────────────────────────────────────────────────────────
def do_signup(email, pw):
    ok, msg = sign_up(email, pw)
    return msg

def do_login(email, pw):
    ok, msg, uid = sign_in(email, pw)
    if not ok or not uid:
        return msg, gr.update(visible=True), gr.update(visible=False), None, ""
    welcome = f"Welcome back, **{email.split('@')[0]}**! 🏏"
    return msg, gr.update(visible=False), gr.update(visible=True), uid, welcome

def do_logout():
    return gr.update(visible=True), gr.update(visible=False), None, ""

# ── COACH ────────────────────────────────────────────────────────────────
GEAR_MAP = {"None — fully improvised":"none","Minimal (ball + open space)":"minimal","Full equipment":"full"}
AGE_MAP  = {"Youth (under 14)":"youth","Teen (14–18)":"teen","Adult (18+)":"adult"}

def get_plan(question, role, level, age_label, gear_label, partner, space):
    if not question or not question.strip():
        return "Please enter a question or goal.", "", ""
    if not os.environ.get("GROQ_API_KEY"):
        return "❌ GROQ_API_KEY not found — check your .env file.", "", ""
    profile = PlayerProfile(role=role, level=level, age_group=AGE_MAP.get(age_label,"teen"),
                            equipment=GEAR_MAP.get(gear_label,"minimal"), goal=question.strip(),
                            has_partner=partner, has_space=space)
    try:
        result = coach(question.strip(), profile)
    except Exception as e:
        return f"❌ Agent error: {e}", "", ""
    answer = result.get("answer", "(no response)")
    cids   = list(dict.fromkeys(result.get("citations", [])))
    if result.get("escalated"):
        return answer, "⚠️ *Safety escalation — consult a qualified coach or physiotherapist.*", ""
    sources_md = ("**Coaching sources:** " + "  ·  ".join(f"`{c}`" for c in cids)) if cids else ""
    vid = find_video(question, answer)
    return answer, sources_md, embed_html(vid) if vid else ""

# ── SKILL CHECK (freeform) ──────────────────────────────────────────────
def run_checklist(skill, level, q1, q2, q3, q4):
    if not os.environ.get("GROQ_API_KEY"):
        return "❌ GROQ_API_KEY not found.", ""
    questions = CHECKLISTS.get(skill, {}).get(level, [])
    answers = [q1, q2, q3, q4][:len(questions)]
    result = evaluate_checklist(skill, level, [bool(a) for a in answers], complete)
    passed, total = sum(bool(a) for a in answers), len(answers)
    status = "✅ **Ready to advance!**" if result.ready_to_advance else "🔄 **Keep practising.**"
    out = f"{status}\n\n**Score: {passed}/{total}**\n\n{result.feedback}"
    if result.weak_areas:
        out += "\n\n**Focus on:**\n" + "\n".join(f"- {w}" for w in result.weak_areas)
    return out, ("🏅 Level mastered!" if result.ready_to_advance else "🔄 Keep going!")

def run_photo(image, skill_context):
    if image is None:
        return "Please upload a photo first."
    try:
        import base64
        with open(image, "rb") as f: b64 = base64.b64encode(f.read()).decode()
        ext = image.lower().split(".")[-1]
        mime = {"jpg":"image/jpeg","jpeg":"image/jpeg","png":"image/png","webp":"image/webp"}.get(ext,"image/jpeg")
        from cricket_coach.skill_check import PHOTO_SYSTEM
        return complete_vision(PHOTO_SYSTEM, b64, mime, f"Analyse this cricket technique photo. Context: {skill_context or 'general cricket technique'}")
    except Exception as e:
        return f"❌ Error: {e}"

def update_questions(skill, level):
    qs = CHECKLISTS.get(skill, {}).get(level, [])
    return [gr.Checkbox(label=qs[i] if len(qs)>i else "", visible=len(qs)>i, value=False) for i in range(4)]

def news_md():
    try: data = load_news()
    except Exception: data = {}
    items = data.get("items", [])
    if not items:
        return "### No news loaded yet\n\nThe daily news agent will populate this once configured."
    lines = ["### 🗞️ Trials & Selection News\n", f"*{data.get('disclaimer','')}*\n",
             f"*Updated: {(data.get('updated_at') or '')[:10]}*\n"]
    for it in items:
        lines.append(f"**{it['title']}**  \n{it['summary']}  \n[Source ↗]({it['source_url']})\n\n---\n")
    return "\n".join(lines)

# ── JOURNEY handlers (module level so they're always in scope) ──────────
def j_load_level(uid, skill, lvl):
    """Load drills text + populate the challenge checkboxes for this level."""
    lv = get_level(skill, int(lvl))
    if not lv:
        return "", *[gr.update(visible=False) for _ in range(4)]
    drills_md = "\n".join(f"- {d}" for d in lv.drills)
    passed = get_passed(uid, skill, int(lvl)) if uid else set()
    checks = []
    for i in range(4):
        if i < len(lv.challenges):
            ch = lv.challenges[i]
            checks.append(gr.update(
                label=f"{ch.text}  —  target: {ch.target}",
                value=ch.key in passed, visible=True))
        else:
            checks.append(gr.update(visible=False, value=False))
    return drills_md, *checks

def j_refresh_top(uid, skill):
    bar = progress_bar_html(overall_percent(uid)) if uid else progress_bar_html(0)
    smap = skill_map_html(uid, skill) if uid else ""
    return bar, smap

def j_save_progress(uid, skill, lvl, c1, c2, c3, c4):
    if not uid:
        return progress_bar_html(0), "", "*Please log in to save progress.*"
    lv = get_level(skill, int(lvl))
    if lv:
        for i, val in enumerate([c1, c2, c3, c4]):
            if i < len(lv.challenges):
                set_challenge(uid, skill, int(lvl), lv.challenges[i].key, bool(val))
    bar = progress_bar_html(overall_percent(uid))
    smap = skill_map_html(uid, skill)
    if is_level_cleared(uid, skill, int(lvl)):
        nxt = int(lvl) + 1
        if get_level(skill, nxt):
            msg = f"🎉 **Level {int(lvl)} cleared — Level {nxt} unlocked!** Select Level {nxt} above to continue."
        else:
            msg = f"🏆 **You've mastered every level in {skill.title()}!**"
    else:
        need = pass_threshold(skill, int(lvl))
        have = len(get_passed(uid, skill, int(lvl)))
        msg = f"✅ Saved! {have} done — clear {need} to unlock the next level."
    return bar, smap, msg

# ── CSS ──────────────────────────────────────────────────────────────────
CSS = """
.gradio-container{background:#fdf8f2!important;font-family:'Inter',system-ui,sans-serif!important;max-width:1120px!important;margin:0 auto!important}
.gradio-container,.gradio-container *{color:#1c1410!important}
.dark .gradio-container,.dark .gradio-container *{background:#fdf8f2!important;color:#1c1410!important}
.hero-wrap{background:linear-gradient(135deg,#1c0f05 0%,#3d1a06 50%,#1c0f05 100%);border-radius:20px;padding:40px 36px;margin-bottom:24px;text-align:center;position:relative;overflow:hidden}
.hero-wrap *{color:#f7f1ea!important}
.hero-title{font-size:2.3rem;font-weight:800;letter-spacing:-1px;margin-bottom:8px;background:linear-gradient(120deg,#ff8a3d,#ffb347);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
.hero-sub{color:#c8b8a8!important;font-size:.95rem;margin-bottom:14px;max-width:560px;margin-left:auto;margin-right:auto}
.hero-badge{display:inline-block;background:rgba(255,138,61,0.2);border:1px solid rgba(255,138,61,0.4);color:#ffb347!important;font-size:.73rem;font-weight:600;padding:6px 14px;border-radius:100px}
.hero-pitch{position:absolute;bottom:0;left:0;right:0;height:4px;background:repeating-linear-gradient(90deg,#2d6a1e 0px,#2d6a1e 22px,#c8a96e 22px,#c8a96e 24px)}
.tab-nav{border-bottom:2px solid #e8d5c0!important}
.tab-nav button{background:transparent!important;color:#8b6040!important;border:none!important;font-weight:500!important;font-size:.9rem!important;padding:10px 18px!important;border-bottom:2px solid transparent!important;margin-bottom:-2px!important}
.tab-nav button.selected{color:#e8590c!important;border-bottom-color:#e8590c!important;font-weight:600!important}
input,textarea,select{background:#fffaf5!important;border:1px solid #ddc4a8!important;border-radius:8px!important;color:#1c1410!important;font-size:.95rem!important}
input:focus,textarea:focus{border-color:#e8590c!important;box-shadow:0 0 0 3px rgba(232,89,12,.1)!important;outline:none!important}
button.primary,.gr-button-primary{background:linear-gradient(120deg,#ff8a3d,#e8590c)!important;color:#fff!important;border:none!important;font-weight:700!important;border-radius:100px!important;padding:12px 28px!important;box-shadow:0 6px 20px -4px rgba(232,89,12,.5)!important}
button.primary:hover{transform:translateY(-2px)!important}
button.secondary,.gr-button-secondary{background:#fff8f0!important;color:#8b6040!important;border:1px solid #ddc4a8!important;border-radius:100px!important;font-size:.85rem!important}
.gr-markdown p,.gr-markdown li,.gr-markdown span{color:#1c1410!important;line-height:1.75!important}
.gr-markdown h1,.gr-markdown h2,.gr-markdown h3{color:#3d1a06!important;font-weight:700!important}
.gr-markdown strong{color:#3d1a06!important}
.gr-markdown code{background:#fff0e6!important;color:#c2410c!important;border:1px solid #fcd5b0!important;border-radius:4px!important;padding:1px 6px!important}
.gr-markdown a{color:#c2410c!important}
label{color:#5c3a1e!important;font-size:.8rem!important;font-weight:500!important}
.gr-box,.gr-form,[class*="block"]{background:#fff!important;border:1px solid #e8d5c0!important;border-radius:14px!important}
.gr-examples .gr-example{background:#fff8f0!important;border:1px solid #e8d5c0!important;border-radius:8px!important;color:#8b6040!important;font-size:.8rem!important}

/* ── STRONG CHECKBOX VISIBILITY ── */
input[type="checkbox"]{
  accent-color:#e8590c!important;
  width:20px!important;height:20px!important;
  cursor:pointer!important;
}
/* Each checkbox row = a card that highlights when checked */
.gr-check-radio label, label:has(input[type="checkbox"]){
  display:flex!important;align-items:center!important;gap:10px!important;
  background:#fff!important;border:1.5px solid #e8d5c0!important;
  border-radius:10px!important;padding:12px 16px!important;
  margin-bottom:8px!important;cursor:pointer!important;
  transition:all .15s!important;font-size:.92rem!important;
}
.gr-check-radio label:hover, label:has(input[type="checkbox"]):hover{
  border-color:#ff8a3d!important;background:#fff8f0!important;
}
/* checked state — orange fill + bold */
label:has(input[type="checkbox"]:checked){
  background:#fff0e6!important;border-color:#e8590c!important;
  box-shadow:0 2px 8px -2px rgba(232,89,12,.3)!important;
}
label:has(input[type="checkbox"]:checked) span{
  color:#c2410c!important;font-weight:600!important;
}

/* ── DROPDOWN SELECTED VALUE VISIBILITY ── */
.gr-dropdown, [class*="dropdown"]{font-weight:500!important}
.gr-dropdown input, [class*="dropdown"] input{
  color:#3d1a06!important;font-weight:600!important;font-size:.98rem!important;
}
/* selected option highlighted in the list */
li.selected, li[aria-selected="true"], .item.selected{
  background:#fff0e6!important;color:#c2410c!important;font-weight:600!important;
}
li:hover, .item:hover{background:#fff8f0!important}

/* progress result message pops */
#jc_result_box{background:#fff8f0!important;border:1px solid #ffb347!important;
  border-radius:10px!important;padding:12px 16px!important;margin-top:10px!important}
"""

HERO = """<div class="hero-wrap">
  <div class="hero-title">🏏 Cricket Coach for Everyone</div>
  <div class="hero-sub">Personalized AI coaching with real progression — sign up, level up, master every skill.</div>
  <span class="hero-badge">⚡ LangGraph · Groq · Supabase · 20 levels · 80 challenges</span>
  <div class="hero-pitch"></div>
</div>"""

ROLES  = ["all-rounder","batsman","bowler","wicket-keeper"]
LVLS   = ["beginner","intermediate","advanced"]
AGES   = ["Youth (under 14)","Teen (14–18)","Adult (18+)"]
GEAR   = ["None — fully improvised","Minimal (ball + open space)","Full equipment"]

with gr.Blocks(css=CSS, title="Cricket Coach for Everyone",
               theme=gr.themes.Default(primary_hue="orange", neutral_hue="stone")) as demo:
    gr.HTML(HERO)
    user_id = gr.State(None)

    # ── AUTH PANEL ──────────────────────────────────────────────────────
    with gr.Group(visible=True) as auth_panel:
        gr.Markdown("### 👋 Welcome — sign up or log in to track your progress" +
                    ("" if SUPABASE_ENABLED else "\n\n*(Running in local mode — Supabase not configured yet)*"))
        with gr.Row():
            auth_email = gr.Textbox(label="Email")
            auth_pw    = gr.Textbox(label="Password", type="password")
        with gr.Row():
            signup_btn = gr.Button("Sign Up", variant="secondary")
            login_btn  = gr.Button("Log In", variant="primary")
        auth_msg = gr.Markdown()

    welcome_msg = gr.Markdown(visible=False)

    with gr.Group(visible=False) as app_panel:
        logout_btn = gr.Button("Log out", variant="secondary")

        with gr.Tabs():
            # ── TAB: MY JOURNEY ──────────────────────────────────────────
            with gr.Tab("🗺️  My Journey"):
                gr.Markdown("## 🏆 Your Cricket Journey")
                journey_bar = gr.HTML()
                with gr.Row():
                    journey_skill = gr.Dropdown(SKILLS, value="batting", label="Choose a skill", scale=2)
                    jc_level = gr.Dropdown([1,2,3,4], value=1, label="Level", scale=1)
                journey_map = gr.HTML()

                gr.Markdown("### 📋 This level's drills")
                journey_drills = gr.Markdown()

                gr.Markdown("### 🎯 Challenges — tick each one as you master it")
                jc1 = gr.Checkbox(label="Challenge 1", visible=False)
                jc2 = gr.Checkbox(label="Challenge 2", visible=False)
                jc3 = gr.Checkbox(label="Challenge 3", visible=False)
                jc4 = gr.Checkbox(label="Challenge 4", visible=False)
                jc_save = gr.Button("💾  Save My Progress", variant="primary")
                jc_result = gr.Markdown(elem_id="jc_result_box")

                # events
                journey_skill.change(j_refresh_top, [user_id, journey_skill], [journey_bar, journey_map])
                journey_skill.change(j_load_level, [user_id, journey_skill, jc_level],
                                     [journey_drills, jc1, jc2, jc3, jc4])
                jc_level.change(j_load_level, [user_id, journey_skill, jc_level],
                                [journey_drills, jc1, jc2, jc3, jc4])
                user_id.change(j_refresh_top, [user_id, journey_skill], [journey_bar, journey_map])
                user_id.change(j_load_level, [user_id, journey_skill, jc_level],
                               [journey_drills, jc1, jc2, jc3, jc4])
                jc_save.click(j_save_progress,
                              [user_id, journey_skill, jc_level, jc1, jc2, jc3, jc4],
                              [journey_bar, journey_map, jc_result])

            # ── TAB: COACH ────────────────────────────────────────────────
            with gr.Tab("🏏  Coach"):
                with gr.Row(equal_height=False):
                    with gr.Column(scale=1, min_width=240):
                        gr.Markdown("### 👤 Your Profile")
                        role    = gr.Dropdown(ROLES, value="all-rounder", label="Role")
                        level   = gr.Dropdown(LVLS,  value="beginner",    label="Skill level")
                        age     = gr.Dropdown(AGES,  value="Teen (14–18)",label="Age group")
                        gear    = gr.Dropdown(GEAR,  value="Minimal (ball + open space)", label="Equipment")
                        partner = gr.Checkbox(label="Can practice with a partner")
                        space   = gr.Checkbox(label="Has open space available", value=True)
                    with gr.Column(scale=2):
                        gr.Markdown("### 💬 Ask Your Coach")
                        question = gr.Textbox(label="Your goal or question",
                            placeholder="e.g. I want to be a good all-rounder but have no equipment.", lines=3)
                        go = gr.Button("🏏  Get My Personalized Plan", variant="primary")
                answer = gr.Markdown(); sources = gr.Markdown(); video_out = gr.HTML()
                go.click(get_plan, [question,role,level,age,gear,partner,space], [answer,sources,video_out])
                question.submit(get_plan, [question,role,level,age,gear,partner,space], [answer,sources,video_out])
                gr.Examples(examples=[
                    "I want to become a good all-rounder but have no equipment — where do I start?",
                    "How do I practice batting at home with just a ball and a wall?",
                    "I'm a beginner fast bowler. How do I build accuracy and stay injury-free?",
                ], inputs=question)

            # ── TAB: SKILL CHECK ──────────────────────────────────────────
            with gr.Tab("✅  Skill Check"):
                gr.Markdown("#### Quick self-assessment (freeform, not tied to your Journey level)")
                with gr.Row():
                    sk_skill = gr.Dropdown(list(CHECKLISTS.keys()), value="batting", label="Skill")
                    sk_level = gr.Dropdown(list(CHECKLISTS["batting"].keys()), value="Level 1 — Foundations", label="Level")
                sq1 = gr.Checkbox(label="Q1"); sq2 = gr.Checkbox(label="Q2")
                sq3 = gr.Checkbox(label="Q3"); sq4 = gr.Checkbox(label="Q4", visible=False)
                sk_skill.change(update_questions, [sk_skill,sk_level], [sq1,sq2,sq3,sq4])
                sk_level.change(update_questions, [sk_skill,sk_level], [sq1,sq2,sq3,sq4])
                demo.load(update_questions, [sk_skill,sk_level], [sq1,sq2,sq3,sq4])
                assess_btn = gr.Button("✅ Check My Progress", variant="primary")
                assess_out = gr.Markdown(); badge_out = gr.Markdown()
                assess_btn.click(run_checklist, [sk_skill,sk_level,sq1,sq2,sq3,sq4], [assess_out,badge_out])

                gr.Markdown("---\n#### Photo Technique Check")
                with gr.Row():
                    photo_in = gr.Image(label="Upload photo", type="filepath")
                    photo_ctx = gr.Textbox(label="What skill?", value="batting grip")
                photo_btn = gr.Button("📷 Analyse My Photo", variant="primary")
                photo_out = gr.Markdown()
                photo_btn.click(run_photo, [photo_in,photo_ctx], photo_out)

            # ── TAB: NEWS ─────────────────────────────────────────────────
            with gr.Tab("📰  Trials & News"):
                news_box = gr.Markdown(news_md())
                gr.Button("↻ Refresh", variant="secondary").click(lambda: news_md(), outputs=news_box)

    # ── wire auth ────────────────────────────────────────────────────────
    signup_btn.click(do_signup, [auth_email, auth_pw], auth_msg)

    # On login: authenticate, reveal app, then populate the Journey tab
    login_evt = login_btn.click(
        do_login, [auth_email, auth_pw],
        [auth_msg, auth_panel, app_panel, user_id, welcome_msg])
    login_evt.then(lambda: gr.update(visible=True), outputs=welcome_msg)
    login_evt.then(j_refresh_top, [user_id, journey_skill], [journey_bar, journey_map])
    login_evt.then(j_load_level, [user_id, journey_skill, jc_level],
                   [journey_drills, jc1, jc2, jc3, jc4])

    logout_btn.click(do_logout, outputs=[auth_panel, app_panel, user_id, welcome_msg])

    gr.Markdown("---\n*Not a substitute for a qualified coach or physiotherapist.*")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)