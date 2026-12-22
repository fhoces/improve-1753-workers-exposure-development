"""Which survey questions enter the weights of each O*NET ability.

The sets are survey variable names (facts about the PIAAC and STEP files). They are read from the Stata globals of the
authors' do-files 1_6_Figure_S1_Tables10_15.do (PIAAC) and 1_7_Tables_S16_S21.do (STEP), which are in the authors'
replication package (see inputs/SOURCES.tsv and the README). Here the names are sorted alphabetically, and the
order and the comments of the do-files are not kept. The order of the questions does not change an estimate.
STEP: all 35 abilities use the same 13 questions.
"""
PIAAC = {
    "armhandsteadiness": "f_q02c g_q01g g_q05a",
    "auditoryattention": "f_q02c f_q06b g_q01c",
    "categoryflexibility": "f_q02c f_q03a f_q03c f_q05b g_q05a",
    "controlprecision": "f_q02c g_q01g g_q03b g_q05a",
    "deductivereasoning": "f_q02c f_q03a f_q03c f_q05b g_q05a",
    "depthperception": "f_q02c g_q03b g_q05a",
    "dynamicflexibility": "d_q08a f_q02c f_q03c f_q05b g_q01f g_q01g g_q02d g_q05a",
    "dynamicstrength": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "explosivestrength": "d_q11a f_q02c f_q03a f_q03c g_q01g g_q03b g_q05a g_q05g",
    "extentflexibility": "d_q08a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "farvision": "d_q08a f_q03a f_q05b f_q06b g_q01d g_q01f g_q03b g_q03h",
    "fingerdexterity": "d_q11a f_q02c f_q03a f_q06b g_q01c g_q01d g_q01g g_q03b",
    "flexibilityofclosure": "f_q03a f_q03c f_q05b g_q01f g_q02d g_q03h g_q05a",
    "fluencyofideas": "f_q02c f_q03a g_q05a",
    "glaresensitivity": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q02d g_q03b g_q05a",
    "grossbodycoordination": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "grossbodyequilibrium": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "hearingsensitivity": "d_q11a f_q02c f_q03a f_q06b g_q01c g_q01d g_q01g g_q03b",
    "inductivereasoning": "f_q02c f_q03a f_q03c f_q05b g_q02d g_q05a",
    "informationordering": "f_q03a f_q05b g_q05a",
    "manualdexterity": "f_q02c g_q01g g_q05a",
    "mathematicalreasoning": "d_q08a f_q02c f_q03a f_q03c f_q05b g_q01g g_q03h g_q05a",
    "memorization": "f_q02c f_q03a g_q05a",
    "multilimbcoordination": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q03b g_q05a",
    "nearvision": "f_q03a f_q03c f_q05b g_q02d g_q05a",
    "nightvision": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q03b g_q05a g_q05g",
    "numberfacility": "d_q08a f_q03a f_q03c f_q05b g_q01g g_q02d g_q03h g_q05a",
    "oralcomprehension": "f_q02c f_q03a g_q05a",
    "oralexpression": "f_q02c f_q03a g_q05a",
    "originality": "f_q02c f_q03a g_q05a",
    "perceptualspeed": "f_q05b g_q01d g_q01f g_q02d g_q03b g_q03h g_q05a g_q05g",
    "peripheralvision": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q03b g_q05a g_q05g",
    "problemsensitivity": "f_q03a f_q05b g_q05a",
    "ratecontrol": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q03b g_q05a",
    "reactiontime": "d_q08a d_q11a f_q02c f_q03a f_q03c g_q01g g_q03b g_q05a",
    "responseorientation": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q03b g_q05a",
    "selectiveattention": "f_q05b g_q01f g_q02d g_q05a",
    "soundlocalization": "d_q11a f_q02c f_q03a f_q03c g_q01g g_q03b g_q05a",
    "spatialorientation": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q02d g_q05a g_q05g",
    "speechclarity": "f_q02c f_q03a g_q05a",
    "speechrecognition": "f_q02c g_q02d g_q05a",
    "speedofclosure": "f_q03a f_q05b g_q05a",
    "speedoflimbmovement": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "stamina": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "staticstrength": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "timesharing": "d_q08a f_q01b f_q05b g_q01c g_q01d g_q01f g_q02d g_q05a",
    "trunkstrength": "d_q11a f_q02c f_q03a f_q03c f_q05b g_q01g g_q02d g_q05a",
    "visualcolordis": "d_q11a f_q01b f_q02c f_q06b g_q01c g_q01d g_q01g g_q03b",
    "visualization": "f_q05b f_q06b g_q01d g_q01f g_q01g g_q03b g_q03h g_q05g",
    "wristfingerspeed": "d_q08a d_q11a f_q02c f_q03a f_q03c g_q01g g_q03b g_q05a",
    "writtencomprehension": "f_q02c f_q03a g_q05a",
    "writtenexpression": "d_q08a f_q02c f_q03a f_q03c f_q05b g_q01f g_q02d g_q05a",
}
STEP_QUESTIONS = (
    "ti_changing_order_rev ti_complex_problems ti_computer_use ti_email ti_fill_forms ti_physical "
    "ti_presenting ti_presenting_rev ti_read_news ti_read_professional ti_spread ti_supervising "
    "ti_use_programming "
).split()
STEP_ABILITIES = (
    "armhandsteadiness auditoryattention categoryflexibility deductivereasoning dynamicstrength "
    "extentflexibility flexibilityofclosure fluencyofideas grossbodycoordination hearingsensitivity "
    "inductivereasoning informationordering mathematicalreasoning memorization nearvision numberfacility "
    "oralcomprehension oralexpression originality perceptualspeed problemsensitivity responseorientation "
    "selectiveattention spatialorientation speechclarity speechrecognition speedofclosure "
    "speedoflimbmovement stamina staticstrength timesharing visualcolordis visualization "
    "writtencomprehension writtenexpression "
).split()
PIAAC = {k: v.split() for k, v in PIAAC.items()}
STEP = {k: list(STEP_QUESTIONS) for k in STEP_ABILITIES}
