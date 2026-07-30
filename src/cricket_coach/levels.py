"""Level-based curriculum: the backbone of gamified progression.

Each SKILL has 4 LEVELS. Each level has:
  - drills:      what to practice
  - challenges:  concrete, measurable tests to clear the level
  - video_id:    a coaching video specific to THIS level
  - kb_refs:     knowledge-base citations backing this level's content

A player clears a level by passing its challenges; the next level then unlocks.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Challenge:
    key: str            # stable id, e.g. "bat-l1-grip"
    text: str           # what to do
    target: str         # measurable pass condition


@dataclass
class Level:
    number: int
    name: str
    summary: str
    drills: list[str]
    challenges: list[Challenge]
    video_id: str | None = None      # YouTube id for THIS level
    kb_refs: list[str] = field(default_factory=list)


CURRICULUM: dict[str, list[Level]] = {
    "batting": [
        Level(
            1, "Foundations", "Grip, stance, and watching the ball.",
            drills=[
                "Hold the grip correctly — check both Vs align down the spine (mirror check).",
                "Hold a balanced side-on stance for 30 seconds without wobbling.",
                "Shadow bat: 20 front drives and 20 back defences, focusing on footwork.",
                "Hang a ball in a sock — hit it 50 times, watching it onto the bat.",
            ],
            challenges=[
                Challenge("bat-l1-grip",   "Correct grip held without being corrected", "Both Vs aligned, 5/5 checks"),
                Challenge("bat-l1-stance", "Balanced stance held steady",               "30 seconds, no wobble"),
                Challenge("bat-l1-watch",  "Hit a hanging ball watching it onto the bat","7 out of 10 clean hits"),
                Challenge("bat-l1-shadow", "Shadow bat with correct footwork",           "20 reps each shot, no ball"),
            ],
            video_id="i3gGW91R_YQ",
            kb_refs=["BAT-GRIP-1", "BAT-STANCE-1", "WATCH-BAT-1", "DRILL-BAT-PROG-1"],
        ),
        Level(
            2, "Control", "Defensive shots and reading length.",
            drills=[
                "Wall rebounds — play returning balls, reading length each time.",
                "Front foot drive: step to the pitch of the ball, head over it.",
                "Back foot defence: transfer weight back, play the ball down.",
                "Underarm feeds from a partner (or wall) — focus on head still.",
            ],
            challenges=[
                Challenge("bat-l2-drive",  "Front foot drives with straight bat",  "8 out of 10 clean"),
                Challenge("bat-l2-defend", "Consecutive defensive shots off a wall","8 in a row controlled"),
                Challenge("bat-l2-head",   "Head stays still through contact",      "Confirmed by partner/video"),
                Challenge("bat-l2-foot",   "Front foot reaches the pitch of the ball","8 out of 10 deliveries"),
            ],
            video_id="Wpl7DqFcVuc",
            kb_refs=["BAT-FRONTFOOT-1", "BAT-BACKFOOT-1", "DRILL-BAT-FOOTWORK-1"],
        ),
        Level(
            3, "Attack", "Scoring shots and shot selection.",
            drills=[
                "Target drive — set cones in gaps and drive through them.",
                "Pull shot off short deliveries, weight fully on back foot.",
                "Practise leaving balls outside off stump — build the discipline.",
                "Call your shot out loud before playing it.",
            ],
            challenges=[
                Challenge("bat-l3-gaps",  "Hit through 3 different gaps",    "In 10 balls"),
                Challenge("bat-l3-pull",  "Pull shot with weight on back foot","Executed correctly 6/10"),
                Challenge("bat-l3-leave", "Judge which balls to leave",       "7 out of 10 correct"),
                Challenge("bat-l3-call",  "Call and execute the shot",        "Correct 8 out of 10"),
            ],
            video_id="YThb0s-KNHQ",
            kb_refs=["BAT-ADV-PLACEMENT-1", "BAT-ADV-LEAVE-1", "BAT-ADV-SWEEP-1"],
        ),
        Level(
            4, "Match Ready", "Combining skills under pressure.",
            drills=[
                "Simulate a match innings — face 30 balls, treat each as real.",
                "Practise the between-ball mental reset routine.",
                "Read the bowler's grip and predict the delivery before it pitches.",
                "Run between wickets: sprint, turn, ground the bat.",
            ],
            challenges=[
                Challenge("bat-l4-innings", "Complete a 30-ball simulated innings", "No mental lapses"),
                Challenge("bat-l4-reset",   "Use the reset routine every ball",     "30 balls, consistent"),
                Challenge("bat-l4-read",    "Predict delivery type from grip",      "6 out of 10 correct"),
                Challenge("bat-l4-run",     "Run a pitch-length and ground the bat", "Under target time"),
            ],
            video_id="CkX2K9ZLQ8c",
            kb_refs=["BAT-MENTAL-1", "BAT-READING-1", "FIT-SPRINT-1"],
        ),
    ],

    "bowling": [
        Level(
            1, "Foundations", "Grip, run-up, and a repeatable action.",
            drills=[
                "Hold the seam upright with fingers correctly placed.",
                "Bowl 20 deliveries from a standing start — focus on arm action.",
                "Mark your run-up start point and repeat it consistently.",
                "Place a target on a good length and bowl at it.",
            ],
            challenges=[
                Challenge("bowl-l1-grip",  "Correct seam grip every ball",       "10 out of 10"),
                Challenge("bowl-l1-runup", "Repeatable run-up, balanced arrival","5 in a row consistent"),
                Challenge("bowl-l1-target","Land deliveries on a good-length target","4 out of 10"),
                Challenge("bowl-l1-legal", "Bowl a legal over",                  "6 balls, no no-balls/wides"),
            ],
            video_id="RbFBg9h_fUs",
            kb_refs=["BOWL-GRIP-1", "BOWL-RUNUP-1", "BOWL-ACTION-1", "DRILL-BOWL-PROG-1"],
        ),
        Level(
            2, "Control", "Line, length, and consistency.",
            drills=[
                "Target bowling — count how many land on the good-length mark.",
                "Bowl a full over on one line (off stump or just outside).",
                "The six-in-a-row challenge: six consecutive on target.",
                "Vary pace while keeping the same action.",
            ],
            challenges=[
                Challenge("bowl-l2-length", "Land on good length",             "6 out of 10"),
                Challenge("bowl-l2-line",   "Full over on one line",           "6 balls consistent"),
                Challenge("bowl-l2-six",    "Six consecutive on target",       "6 in a row"),
                Challenge("bowl-l2-pace",   "Vary pace with same action",      "Noticeable, controlled"),
            ],
            video_id="RbFBg9h_fUs",
            kb_refs=["BOWL-LINELENGTH-1", "DRILL-BOWL-ACCURACY-1"],
        ),
        Level(
            3, "Attack", "Variations and bowling to a plan.",
            drills=[
                "Practise the off-cutter and leg-cutter in isolation.",
                "Bowl a planned over — mix lengths deliberately.",
                "Work on swing: seam angle and shiny side.",
                "Set a field trap in your mind and bowl to it.",
            ],
            challenges=[
                Challenge("bowl-l3-cutter", "Bowl a controlled cutter",     "5 out of 10"),
                Challenge("bowl-l3-plan",   "Execute a planned over",       "6 balls to plan"),
                Challenge("bowl-l3-swing",  "Consistent swing in one direction","5 out of 10"),
                Challenge("bowl-l3-trap",   "Execute a field trap plan",    "3 consecutive deliveries"),
            ],
            video_id="CtqtcX8HMHY",
            kb_refs=["BOWL-ADV-VARIATION-1", "BOWL-ADV-PLAN-1", "BOWL-SWING-1"],
        ),
        Level(
            4, "Match Ready", "Bowling spells and match craft.",
            drills=[
                "Bowl a 4-over spell maintaining line and length throughout.",
                "Adapt your plan mid-over based on what's working.",
                "Bowl with field settings in mind.",
                "Recovery: rest properly between bowling sessions.",
            ],
            challenges=[
                Challenge("bowl-l4-spell",  "Complete a 4-over spell on target", "70%+ on good length"),
                Challenge("bowl-l4-adapt",  "Change plan mid-over effectively",  "Demonstrated"),
                Challenge("bowl-l4-field",  "Bowl to a set field",               "Consistent execution"),
                Challenge("bowl-l4-load",   "Manage workload safely",            "Rest days respected"),
            ],
            video_id="RbFBg9h_fUs",
            kb_refs=["BOWL-ADV-FIELD-1", "BOWL-SAFETY-1", "FIT-BOWLER-1"],
        ),
    ],

    "fielding": [
        Level(
            1, "Foundations", "Catching basics and the long barrier.",
            drills=[
                "Wall rebounds — catch the ball back every time.",
                "Long barrier on rolling balls, body behind the line.",
                "Self-feed catches — throw up and catch, watching it in.",
                "Target throwing from 10 metres.",
            ],
            challenges=[
                Challenge("fld-l1-catch",   "Wall-rebound catches",     "8 out of 10 clean"),
                Challenge("fld-l1-barrier", "Long barrier used correctly","Every rolling ball"),
                Challenge("fld-l1-watch",   "Watch the ball into hands", "10 in a row"),
                Challenge("fld-l1-throw",   "Hit a target from 10m",     "5 out of 10"),
            ],
            video_id="nE-OZHZXSAM",
            kb_refs=["FIELD-CATCH-1", "FIELD-GROUND-1", "WATCH-CATCH-1", "DRILL-CATCH-PROG-1"],
        ),
        Level(
            2, "Control", "Clean hands and accurate throwing.",
            drills=[
                "Pick-up and throw in one smooth motion.",
                "Catch 10 in a row without a drop.",
                "Hit a single stump from 15 metres.",
                "Chase and retrieve — sprint, gather, return.",
            ],
            challenges=[
                Challenge("fld-l2-pickup", "Field and throw in one motion", "8 out of 10 smooth"),
                Challenge("fld-l2-streak", "Catches without a drop",        "10 in a row"),
                Challenge("fld-l2-stump",  "Hit a single stump from 15m",   "5 out of 10"),
                Challenge("fld-l2-chase",  "Chase, gather, and return",     "Clean under pressure"),
            ],
            video_id="G9kJ1cMsHy4",
            kb_refs=["FIELD-THROW-1", "DRILL-FIELD-PROG-1"],
        ),
        Level(
            3, "Attack", "Diving and reaction fielding.",
            drills=[
                "Practise safe diving technique — knee, hip, shoulder roll.",
                "Reaction catches off uneven bounce.",
                "Dive to the left and right from a crouch.",
                "Run-out practice: gather and throw at the stumps.",
            ],
            challenges=[
                Challenge("fld-l3-dive",     "Dive safely both directions", "10 reps each side"),
                Challenge("fld-l3-reaction", "Reaction catches",            "7 out of 10"),
                Challenge("fld-l3-runout",   "Direct hit for a run-out",    "3 out of 10 from 15m"),
                Challenge("fld-l3-commit",   "Full commitment to every ball","Demonstrated"),
            ],
            video_id="G9kJ1cMsHy4",
            kb_refs=["FIELD-ADV-DIVE-1"],
        ),
        Level(
            4, "Match Ready", "Fielding under match pressure.",
            drills=[
                "Field in match simulation — react to every ball.",
                "Backing up throws to prevent overthrows.",
                "Communicate and call in the field.",
                "Maintain intensity across a full session.",
            ],
            challenges=[
                Challenge("fld-l4-sim",     "Full match-sim fielding session", "No lapses"),
                Challenge("fld-l4-backup",  "Back up every throw",              "Consistent"),
                Challenge("fld-l4-call",    "Clear communication in the field", "Demonstrated"),
                Challenge("fld-l4-stamina", "Maintain intensity for a session", "Full duration"),
            ],
            video_id="G9kJ1cMsHy4",
            kb_refs=["FIELD-THROW-1", "FIT-SPRINT-1"],
        ),
    ],

    "keeping": [
        Level(
            1, "Foundations", "Stance and taking the ball cleanly.",
            drills=[
                "Hold the low keeping crouch for 30 seconds, gloves together.",
                "Take rolling balls into soft hands.",
                "Rise with the ball on underarm feeds.",
                "Watch the ball out of the hand every delivery.",
            ],
            challenges=[
                Challenge("kp-l1-stance", "Hold the crouch steady",       "30 seconds"),
                Challenge("kp-l1-roll",   "Take rolling balls cleanly",   "10 in a row"),
                Challenge("kp-l1-rise",   "Rise with the ball and take it","8 out of 10"),
                Challenge("kp-l1-watch",  "Watch ball into the gloves",   "Every ball, 20 reps"),
            ],
            video_id="jLqMFHxLo6M",
            kb_refs=["KEEP-STANCE-1", "KEEP-TAKE-1", "WATCH-KEEP-1", "DRILL-KEEP-PROG-1"],
        ),
        Level(
            2, "Control", "Angled takes and footwork.",
            drills=[
                "Take balls from different angles, moving feet first.",
                "Take-and-stump in one fluid motion.",
                "Stand up to a slow bowler.",
                "Practise silent takes — the ball settles, doesn't slap.",
            ],
            challenges=[
                Challenge("kp-l2-angle",  "Clean takes from all angles",  "8 out of 10"),
                Challenge("kp-l2-stump",  "Take-and-stump in one motion", "7 out of 10"),
                Challenge("kp-l2-up",     "Stand up to a slow bowler",    "Full over clean"),
                Challenge("kp-l2-soft",   "Silent, soft-handed takes",    "Consistent"),
            ],
            video_id="jLqMFHxLo6M",
            kb_refs=["KEEP-ADV-STUMPING-1", "DRILL-KEEP-PROG-1"],
        ),
        Level(
            3, "Attack", "Stumpings and standing up to pace.",
            drills=[
                "Fast stumping off a spinner.",
                "Take edges and deflections.",
                "Track every ball past the bat, even ones you don't take.",
                "Stand back to a faster bowler.",
            ],
            challenges=[
                Challenge("kp-l3-fast",   "Fast stumping executed",     "5 out of 10"),
                Challenge("kp-l3-edge",   "Take edges cleanly",         "6 out of 10"),
                Challenge("kp-l3-track",  "Track every ball past bat",  "Full session"),
                Challenge("kp-l3-back",   "Stand back to pace",         "Clean takes"),
            ],
            video_id="jLqMFHxLo6M",
            kb_refs=["KEEP-ADV-STUMPING-1", "KEEP-ADV-DRS-1"],
        ),
        Level(
            4, "Match Ready", "Keeping across a full innings.",
            drills=[
                "Keep for a full simulated innings, maintaining concentration.",
                "Communicate with bowlers and fielders.",
                "Appeal confidently and accurately.",
                "Recover concentration after a mistake.",
            ],
            challenges=[
                Challenge("kp-l4-innings", "Keep a full simulated innings", "No concentration lapses"),
                Challenge("kp-l4-comms",   "Lead from behind the stumps",   "Demonstrated"),
                Challenge("kp-l4-appeal",  "Accurate appeals",              "Confident and correct"),
                Challenge("kp-l4-reset",   "Recover after a mistake",       "Demonstrated"),
            ],
            video_id="jLqMFHxLo6M",
            kb_refs=["KEEP-ADV-DRS-1", "WATCH-KEEP-1"],
        ),
    ],

    "fitness": [
        Level(
            1, "Foundations", "Warm-up and basic conditioning.",
            drills=[
                "Proper cricket warm-up before every session (jog + dynamic stretches).",
                "Bodyweight basics: push-ups, squats, planks.",
                "Pitch-length sprints (22 yards) with short rest.",
                "Cool down and stretch after every session.",
            ],
            challenges=[
                Challenge("fit-l1-warmup", "Warm up before every session", "100% consistency"),
                Challenge("fit-l1-body",   "20 push-ups, 20 squats, 60s plank","Without stopping"),
                Challenge("fit-l1-sprint", "Pitch-length sprints",           "5 reps with short rest"),
                Challenge("fit-l1-cool",   "Cool down after every session",  "100% consistency"),
            ],
            video_id="vK-KN2KdqoE",
            kb_refs=["FIT-WARMUP-1", "FIT-STRENGTH-1", "FIT-SPRINT-1"],
        ),
        Level(
            2, "Control", "Building cricket-specific strength and speed.",
            drills=[
                "Increase sprint volume and reduce rest.",
                "Progress bodyweight exercises (single-leg variations).",
                "Core stability: planks, side planks, bird-dogs.",
                "Track weekly training — 4+ days with a rest day.",
            ],
            challenges=[
                Challenge("fit-l2-sprint", "10 pitch-length sprints",      "Under target time"),
                Challenge("fit-l2-core",   "90-second plank, 30 squats",   "Without stopping"),
                Challenge("fit-l2-single", "Single-leg strength work",     "Both sides, controlled"),
                Challenge("fit-l2-week",   "Consistent weekly training",   "4+ days, 1 rest day"),
            ],
            video_id="vK-KN2KdqoE",
            kb_refs=["FIT-PRINCIPLE-1", "FIT-STRENGTH-1", "FIT-RECOVERY-1"],
        ),
        Level(
            3, "Attack", "Power, agility, and role-specific conditioning.",
            drills=[
                "Rotational power work for batting and throwing.",
                "Agility ladder and shuttle runs.",
                "Role-specific: bowlers do back/core resilience work.",
                "Nutrition and hydration discipline.",
            ],
            challenges=[
                Challenge("fit-l3-power",  "Rotational power exercises",     "Consistent form"),
                Challenge("fit-l3-agility","Agility drills",                 "Target time hit"),
                Challenge("fit-l3-role",   "Role-specific conditioning",     "Weekly consistency"),
                Challenge("fit-l3-fuel",   "Nutrition and hydration",        "Tracked for 2 weeks"),
            ],
            video_id="vK-KN2KdqoE",
            kb_refs=["FIT-BOWLER-1", "DIET-PRINCIPLE-1", "DIET-HYDRATION-1"],
        ),
        Level(
            4, "Match Ready", "Match-day fitness and recovery.",
            drills=[
                "Full match-day simulation — sustained intensity.",
                "Recovery protocol: sleep, rest days, listening to the body.",
                "Peak for a match — taper training beforehand.",
                "Maintain fitness across a season.",
            ],
            challenges=[
                Challenge("fit-l4-match",   "Sustain intensity for a full match","Demonstrated"),
                Challenge("fit-l4-recover", "Follow a recovery protocol",        "Consistently"),
                Challenge("fit-l4-peak",    "Taper and peak for a match",        "Planned correctly"),
                Challenge("fit-l4-season",  "Maintain fitness over time",        "8+ weeks consistent"),
            ],
            video_id="vK-KN2KdqoE",
            kb_refs=["FIT-RECOVERY-1", "FIT-PRINCIPLE-1"],
        ),
    ],
}

SKILLS = list(CURRICULUM.keys())


def get_level(skill: str, number: int) -> Level | None:
    for lv in CURRICULUM.get(skill, []):
        if lv.number == number:
            return lv
    return None


def total_challenges(skill: str, number: int) -> int:
    lv = get_level(skill, number)
    return len(lv.challenges) if lv else 0


def pass_threshold(skill: str, number: int) -> int:
    """How many challenges must pass to clear the level (75%, min 1)."""
    total = total_challenges(skill, number)
    return max(1, int(total * 0.75 + 0.5))
