# preload.py at each level defines special variables and/or functions to be
# inherited by pages farther down the tree.

# LOOK AND FEEL

cs_base_color = "#E63946"  # Red theme for Paper Math
cs_header = "Paper Math"  # the upper-left corner
cs_icon_url = "COURSE/favicon_local.gif"  # the favicon, if any
# the 'header' text for the page
cs_long_name = cs_content_header = "Paper Math"
cs_title = "Paper Math"  # the browser's title bar

# don't try to parse markdown inside of these tags
cs_markdown_ignore_tags = ("script", "svg", "textarea")

# defines the menu at the top of the page in the default template.
cs_top_menu = [
    {"link": "COURSE", "text": "Homepage"},
    {
        "text": "Modules",
        "link": [
            {
                "text": "Module 1: Equilateral Triangle",
                "link": "COURSE/equilateral_triangle",
            },
            {
                "text": "Module 2: Ratios and Exponents",
                "link": "COURSE/ratios_and_exponents",
            },
            {
                "text": "Module 3: Fractions with Folding",
                "link": "COURSE/fractions_folding",
            },
        ],
    },
    {"link": "COURSE/progress", "text": "Progress"},
]


# AUTHENTICATION
# Use login-based authentication (username/password)
cs_auth_type = "login"
cs_allow_registration = True  # Allow new users to register
cs_require_confirm_email = False  # No email confirmation needed for local testing

import hashlib

# custom XML tag handling
import re
import shutil
import subprocess


def environment_matcher(tag):
    return re.compile(
        """<%s>(?P<body>.*?)</%s>""" % (tag, tag), re.MULTILINE | re.DOTALL
    )


def cs_course_handle_custom_tags(text):
    # CHECKOFFS AND CHECK YOURSELFS
    checkoffs = 0

    def docheckoff(match):
        nonlocal checkoffs
        d = match.groupdict()
        checkoffs += 1
        return (
            '<div class="checkoff"><b>Checkoff %d:</b><p>%s</p><p><span id="queue_checkoff_%d"></span></p></div>'
            % (checkoffs, d["body"], checkoffs)
        )

    text = re.sub(environment_matcher("checkoff"), docheckoff, text)

    checkyourself = 0

    def docheckyourself(match):
        nonlocal checkyourself
        d = match.groupdict()
        checkyourself += 1
        return (
            '<div class="question"><b>Check Yourself %d:</b><p>%s</p><p><span id="queue_checkyourself_%d"></span></p></div>'
            % (checkyourself, d["body"], checkyourself)
        )

    text = re.sub(environment_matcher("checkyourself"), docheckyourself, text)

    return text


# PYTHON SANDBOX

csq_python3 = True
csq_python_sandbox = "python"


# PERMISSIONS

cs_default_role = "Student"
cs_permissions = {
    "Admin": [
        "view_all",
        "submit_all",
        "impersonate",
        "admin",
        "whdw",
        "email",
        "grade",
    ],
    "Instructor": [
        "view_all",
        "submit_all",
        "impersonate",
        "admin",
        "whdw",
        "email",
        "grade",
    ],
    "TA": ["view_all", "submit_all", "impersonate", "whdw", "email", "grade"],
    "UTA": ["view_all", "submit_all", "impersonate", "grade"],
    "LA": ["view_all", "submit_all", "impersonate", "grade"],
    "Student": ["view", "submit"],
    "Guest": ["view"],
}


# TIMING

cs_first_monday = "2017-02-06:00:00"
section_times = {
    "default": {
        "lec": "T:08:00",
        "lab": "T:09:00",
        "lab_due": "M+:22:00",
        "soln": "S+:08:00",
        "tut": "W:08:00",
    },
}


def cs_realize_time(meta, rel):
    try:
        start, end = rel.split(":")
        section = cs_user_info.get("section", "default")
        rel = section_times.get(section, {}).get(
            start, section_times["default"].get(start, "NEVER")
        )
        meta["cs_week_number"] = int(end)
    except:
        pass
    return csm_time.realize_time(meta, rel)


import time
from datetime import datetime


def cs_post_load(context):
    if "cs_long_name" in context:
        context["cs_content_header"] = context["cs_long_name"]
        context["cs_title"] = "%s | %s" % (context["cs_long_name"], context["cs_title"])
    try:
        loc = os.path.abspath(
            os.path.join(context["cs_data_root"], "courses", *context["cs_path_info"])
        )
        git_info = subprocess.check_output(
            [
                "git",
                "log",
                "--pretty=format:%h %ct",
                "-n1",
                "--",
                "content.catsoop",
                "content.md",
                "content.xml",
                "content.py",
            ],
            cwd=loc,
        )
        h, t = git_info.split()
        t = (
            context["csm_time"]
            .long_timestamp(datetime.fromtimestamp(float(t)))
            .replace(";", " at")
        )
        context["cs_footer"] = (
            "This page was last updated on %s (revision <code>%s</code>).<br/>&nbsp;<br/>"
            % (t, h.decode())
        )
    except:
        pass
