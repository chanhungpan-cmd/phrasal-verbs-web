"""Generate detailed, meaning-matched flat-vector comic SVG illustrations.

Creates self-contained 800x600 SVG scenes (images/phrasal-verbs/<id>_scene.svg)
for every phrasal verb without an existing custom PNG (#22-#1010), matching the
sage-green, warm-cream, charcoal-ink textbook aesthetic of #1-#21 with:
  - 6 rich layered cel-shaded environments (indoor_room, office_study,
    park_nature, street_city, stage_spotlight, water_horizon)
  - 16 alternating human & animal characters with cel-shading, expressive
    emotion overlays, and horizontal flip support for 2-character interactions
  - 74 hyper-specific meaning-matched visual scenes & props
  - Example-driven secondary contextual prop accents
  - Zero embedded <text> elements
"""

import argparse
from collections import Counter
import os
import sys
from typing import Dict, List, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from prompt_template import BASE_DIR, STANDALONE_IMG_DIR, load_phrasal_verbs  # noqa: E402

INK = "#233D2D"
SAGE_DARK = "#2B6E4B"
SAGE_MID = "#58A677"
SAGE_LIGHT = "#A6DDBB"
SAGE_PALE = "#DFF4E6"
CREAM = "#FFFBF2"
GOLD = "#F5C451"
GOLD_DARK = "#C68B22"
CORAL = "#DF634D"
SKY = "#64A8D8"
WOOD = "#C68B59"
WOOD_DARK = "#8E5B32"

CHARACTERS = [
    "office_worker",
    "fox",
    "student",
    "cat",
    "traveler",
    "dog",
    "chef",
    "owl",
    "artist",
    "panda",
    "runner",
    "rabbit",
    "grandparent",
    "bear",
    "teacher",
    "penguin",
]

# (scene_id, env_type, english_terms, chinese_terms, emotion, pose)
SCENE_RULES: List[Tuple[str, str, Tuple[str, ...], Tuple[str, ...], str, str]] = [
    # Age & Life Stages
    ("under_age", "indoor_room", ("underage", "under age", "minor", "too young", "below age"), ("未成年", "未滿", "年紀太小"), "puzzled", "normal"),
    ("over_age", "indoor_room", ("overage", "over age", "too old", "above the age"), ("超齡", "超過年齡"), "surprised", "normal"),
    ("of_all_ages", "park_nature", ("all ages", "every generation", "young and old"), ("各年齡", "老少", "各時代", "男女老幼"), "happy", "waving"),
    ("come_of_age", "stage_spotlight", ("of age", "adulthood", "mature", "grown up", "graduation"), ("成年", "長大成人", "成熟"), "proud", "hands_up"),

    # Addition, Math & Comparison
    ("exceed_above", "office_study", ("exceed", "surpass", "well above", "above and beyond", "far exceeding", "superior", "excel", "outdo", "unlimited"), ("遠高於", "高於", "超過", "超越", "高一等", "領先", "勝過", "無限"), "proud", "pointing"),
    ("add_in", "indoor_room", ("add in", "include", "mix in", "pour in", "incorporate", "blend", "fill up", "pack", "merge"), ("注入", "加入", "摻入", "包含", "裝滿", "填補", "匯合"), "happy", "holding"),
    ("add_to", "office_study", ("add to", "augment", "pile on", "stack up", "increase", "grow", "expand", "boost", "gradually", "bit by bit", "in addition to", "as well", "extra", "besides", "moreover", "belongings"), ("增加", "增添", "加大", "成長", "擴大", "漸漸", "一點一點", "既～又", "除了", "也", "而且", "家當"), "happy", "pointing"),
    ("add_up", "office_study", ("add up", "sum up", "amount to", "total", "calculate", "compute", "altogether", "in all", "on the whole", "even out", "average"), ("加起來", "總計", "共計", "總共", "總而言之", "合計", "計算", "平均"), "happy", "pointing"),
    ("cut_down_reduce", "office_study", ("cut down", "reduce", "trim", "shrink", "lessen", "slash", "lower", "scale back", "remove", "eliminate", "short"), ("減少", "削減", "縮減", "降低", "節省開支", "消除", "去除"), "determined", "pointing"),

    # Rules, Balance, Reasoning & Prohibition
    ("follow_rule_base", "office_study", ("abide", "obey", "comply", "according to", "based on", "guideline", "rule", "law", "regulation", "standard", "provided that", "as long as"), ("依照", "根據", "遵守", "按", "遵循", "規定", "法則", "只要"), "calm", "pointing"),
    ("depend_balance", "office_study", ("according as", "depend", "rely", "hinge", "whether", "balance", "compensate", "make up for", "offset", "equal", "fair", "almost", "slightly", "a bit"), ("依靠", "取決", "依賴", "平衡", "彌補", "補償", "看情況", "幾乎", "差一點", "公平"), "thinking", "normal"),
    ("explain_clarify", "office_study", ("account for", "explain", "clarify", "illustrate", "define", "interpret", "spell out", "make clear", "mean", "signify", "essentials", "answer", "know", "understand", "expose", "method"), ("說明", "解釋", "闡明", "意味", "代表", "講清楚", "本質", "要點", "知道", "了解", "揭露", "方法"), "happy", "pointing"),
    ("think_twice_caution", "park_nature", ("think twice", "hesitate", "second thought", "weigh", "anyway", "despite", "although", "matter how", "pros and cons", "in case", "chance", "possibly"), ("三思", "再三考慮", "猶豫", "畢竟", "雖然", "無論如何", "怎麼也", "有利有弊", "萬一", "以防"), "thinking", "normal"),
    ("figure_out_solve", "office_study", ("figure out", "solve", "work out", "crack", "decode", "understand", "insight", "make sense", "occur to", "flash into"), ("想出", "解決", "弄懂", "理解", "看穿", "閃現"), "proud", "hands_up"),
    ("consider_think", "office_study", ("take into account", "consider", "ponder", "reflect", "contemplate", "regard", "bear in mind", "uncertain", "doubt", "opinion"), ("考慮", "重視", "思考", "仔細想", "體諒", "懷疑", "不確定"), "thinking", "normal"),
    ("forbid_never", "street_city", ("on no account", "never", "forbid", "prohibit", "ban", "refuse", "reject", "turn down", "veto", "deny", "rule out", "in the least", "slightest", "avoid"), ("絕不", "禁止", "拒絕", "不准", "否定", "排除", "根本", "絲毫", "避免"), "determined", "hands_up"),

    # Time & Repetition
    ("day_after_day", "indoor_room", ("day after day", "daily", "every day", "routine", "day in day out", "all along", "all the time", "always", "forever"), ("日復一日", "每天", "天天", "日常", "一直", "自始自終", "永遠"), "determined", "normal"),
    ("one_after_another", "street_city", ("one after another", "successively", "in a row", "domino", "chain", "step by step", "in turn", "start", "starting", "initially", "primarily", "first of all"), ("接連", "陸續", "一個接一個", "連續", "依序", "從～時起", "開始", "首先", "第一"), "calm", "pointing"),
    ("all_over_again", "indoor_room", ("all over again", "anew", "start over", "from scratch", "redo", "again"), ("重新", "再一遍", "重來", "從頭"), "determined", "hands_up"),
    ("back_and_forth", "park_nature", ("back and forth", "to and fro", "pendulum", "shuttle", "repeatedly", "over and over", "time and time again", "around", "about"), ("來回", "反覆", "來去", "一再", "周圍", "四處"), "calm", "normal"),
    ("now_and_again", "indoor_room", ("now and again", "now and then", "occasionally", "once in a while", "sometimes", "interval", "periodic", "suddenly", "moment", "time", "sooner or later"), ("不時", "偶爾", "有時", "每隔", "突然", "時刻", "時間", "遲早"), "calm", "normal"),
    ("put_off_delay", "office_study", ("put off", "postpone", "defer", "reschedule"), ("延後", "推遲", "延期"), "puzzled", "pointing"),
    ("wait_delay", "street_city", ("wait", "delay", "hold on", "hang on", "pause", "linger", "stay", "remain", "idle", "loaf"), ("等待", "等候", "拖延", "暫停", "稍等", "停留", "閒逛"), "puzzled", "normal"),
    ("hurry_run", "park_nature", ("hurry", "rush", "speed", "quick", "fast", "dash", "chase", "sprint", "catch up", "keep up", "race", "in time", "pursue", "follow after", "lag", "fall behind"), ("趕緊", "急忙", "追趕", "趕上", "加速", "奔跑", "及時", "追隨", "落後"), "determined", "running"),
    ("wake_up_morning", "indoor_room", ("wake up", "get up", "morning", "alarm", "awaken", "rise"), ("醒來", "起床", "早晨", "叫醒"), "happy", "hands_up"),

    # Air, Mood & Imagination
    ("build_castles_air", "park_nature", ("castles in the air", "fantasy", "pipe dream", "daydream", "illusion", "wishful", "unreal"), ("空想", "幻想", "白日夢", "不切實際", "虛幻"), "puzzled", "normal"),
    ("walk_on_air", "park_nature", ("walk on air", "elated", "overjoyed", "ecstatic", "on cloud nine"), ("欣喜若狂", "得意洋洋", "飄飄然"), "happy", "hands_up"),
    ("clear_the_air", "park_nature", ("clear the air", "dispel", "reconcile", "remove tension", "clear up"), ("消除誤會", "冰釋", "消散", "澄清"), "relieved", "waving"),
    ("on_the_air", "stage_spotlight", ("on the air", "broadcast", "radio", "live", "telecast", "transmit"), ("播音", "放送", "廣播", "播出"), "happy", "holding"),
    ("vanish_thin_air", "park_nature", ("vanish", "thin air", "disappear", "evaporate", "fade", "dim", "melt away", "gone", "missing", "skip"), ("無影無蹤", "消失", "不見", "消逝", "淡出", "忽略", "遺漏"), "surprised", "hands_up"),
    ("in_the_air", "street_city", ("in the air", "uncertain", "undecided", "rumor", "circulating", "pending"), ("尚未定案", "流傳", "懸而未決"), "puzzled", "normal"),
    ("all_ears", "indoor_room", ("all ears", "listen", "attentive", "hear", "pay attention", "heed", "tune in"), ("洗耳恭聽", "傾聽", "全神貫注", "注意聽"), "listening", "leaning"),
    ("all_fours", "park_nature", ("all fours", "crawl", "hands and knees", "crouch"), ("四肢著地", "爬行", "匍匐"), "thinking", "leaning"),

    # Social & Interpersonal
    ("make_up_reconcile", "park_nature", ("make up", "reconcile", "patch up", "forgive", "apologize"), ("和解", "和好", "原諒", "道歉", "重修舊好"), "relieved", "waving"),
    ("match_agree", "indoor_room", ("accord with", "agree", "match", "correspond", "suit", "fit", "consent", "settle", "totally agree", "compatible", "persuade", "convince"), ("符合", "一致", "同意", "協定", "適合", "一點也沒錯", "說服"), "happy", "waving"),
    ("get_along_friends", "park_nature", ("get along", "coexist", "along with", "companion", "friend", "friendly", "cherish", "beloved"), ("相處融洽", "相處", "一起", "陪伴", "朋友", "珍愛"), "happy", "waving"),
    ("conflict_anger", "street_city", ("argue", "quarrel", "fight", "angry", "mad", "conflict", "clash", "fall out", "discord", "ill will", "hostile", "against", "confront", "repel", "beat", "bruise", "strike", "ruthless", "flare up", "stir up", "knock out", "stun", "betray"), ("爭吵", "吵架", "生氣", "反對", "衝突", "對立", "翻臉", "不和", "恩怨", "打", "擊退", "無情", "大怒", "騷亂", "擊昏", "背棄"), "frustrated", "arms_crossed"),
    ("tell_off_scold", "indoor_room", ("tell off", "scold", "reprimand", "rebuke", "blame", "criticize", "lecture"), ("責備", "斥責", "訓斥", "罵", "指責"), "frustrated", "pointing"),
    ("for_sake_help", "street_city", ("aid", "help", "assist", "support", "sake", "behalf", "rescue", "lend a hand", "back up", "stand by", "vouch"), ("幫助", "協助", "援助", "支持", "為了", "依靠", "借助", "拯救", "負責", "擔保"), "relieved", "holding"),
    ("look_after_care", "indoor_room", ("look after", "take care", "care for", "tend", "nurse", "babysit"), ("照顧", "照料", "看護", "關心"), "relieved", "holding"),
    ("cheer_up_comfort", "park_nature", ("cheer up", "comfort", "console", "encourage", "brighten", "heart", "sympathize", "feel with", "leap at", "jump at"), ("振作", "安慰", "鼓勵", "開心起來", "同情", "欣然接受"), "happy", "holding"),
    ("eat_out_dine", "indoor_room", ("eat out", "dine", "meal", "dinner", "lunch", "breakfast", "feast", "snack", "drink", "coffee", "tea"), ("外食", "吃飯", "用餐", "晚餐", "喝茶", "咖啡"), "happy", "holding"),
    ("give_share", "indoor_room", ("give", "share", "offer", "hand", "pass", "donate", "distribute", "deliver", "present", "treat", "reward", "receive", "gratis", "for free"), ("給", "分享", "贈送", "分發", "遞給", "提供", "款待", "獎勵", "收到", "免費"), "happy", "holding"),
    ("alone_solo", "water_horizon", ("alone", "solitary", "solo", "by oneself", "lonely", "isolated", "apart", "ignored", "in the cold"), ("獨自", "單獨", "孤單", "孑然一身", "受冷落"), "calm", "normal"),
    ("stand_out_unique", "street_city", ("stand out", "outstanding", "distinctive", "noticeable", "unique", "remarkable"), ("顯眼", "突出", "傑出", "與眾不同"), "proud", "normal"),
    ("take_after_resemble", "indoor_room", ("take after", "resemble", "look like", "similar to", "alike"), ("相像", "長得像", "酷似", "像"), "happy", "normal"),
    ("show_off_boast", "stage_spotlight", ("show off", "boast", "brag", "flaunt", "airs and graces"), ("炫耀", "賣弄", "誇耀", "裝模作樣"), "proud", "hands_up"),
    ("speak_up_loud", "stage_spotlight", ("speak up", "speak out", "announce", "declare", "proclaim", "loud", "ask", "say", "tell", "scream", "cry out", "elicit"), ("大聲說", "公開發表", "宣布", "聲明", "問", "要求", "說", "喊叫", "喚起"), "determined", "holding"),
    ("broadcast_spread", "street_city", ("spread", "word", "rumor", "news", "publish", "circulate", "mention", "talk", "sound"), ("傳開", "消息", "流傳", "談論", "提及", "聽起來"), "happy", "holding"),

    # Roles, Actions, Objects & Work
    ("role_serve", "stage_spotlight", ("act as", "serve as", "function as", "work as", "stand in", "represent", "duty", "charge", "post"), ("擔任", "充當", "作為", "代表", "代理", "職責"), "proud", "normal"),
    ("action_execute", "office_study", ("act out", "carry out", "execute", "implement", "put into", "perform", "conduct", "enforce", "fulfill", "accomplish"), ("付諸行動", "執行", "實行", "完成", "履行", "實施"), "determined", "pointing"),
    ("misbehave_malfunction", "indoor_room", ("act up", "misbehave", "malfunction", "break down", "jam", "out of order", "naughty", "mess up", "go wrong", "deteriorate", "rough patch", "out of gear", "disengaged"), ("調皮", "運作不正常", "故障", "壞掉", "失靈", "搗蛋", "惡化", "倒楣", "失常"), "frustrated", "hands_up"),
    ("pretend_mask", "stage_spotlight", ("put on an act", "pretend", "feign", "fake", "disguise", "bluff", "pose as", "make believe", "mock", "deceive"), ("裝腔作勢", "裝模作樣", "假裝", "偽裝", "擺架子", "裝作", "欺騙"), "sneaky", "holding"),
    ("write_down_note", "office_study", ("write down", "jot down", "take notes", "note down", "record", "write up", "write out"), ("寫下", "記下", "筆記", "記錄"), "calm", "normal"),
    ("fill_in_form", "office_study", ("fill in", "fill out", "form", "application", "questionnaire", "register", "sign up"), ("填寫", "表格", "報名", "登記"), "calm", "pointing"),
    ("hand_in_submit", "office_study", ("hand in", "turn in", "submit", "deliver", "assignment"), ("繳交", "提交", "交出"), "happy", "holding"),
    ("sort_out_organize", "office_study", ("sort out", "organize", "arrange", "tidy", "classify", "straighten", "clean up"), ("整理", "分類", "安排", "理清", "清理"), "relieved", "pointing"),
    ("clean_clear", "indoor_room", ("clean", "sweep", "wash", "wipe", "dust", "neat", "pure"), ("打掃", "掃除", "擦", "清潔", "整潔"), "relieved", "waving"),
    ("set_up_build", "park_nature", ("set up", "establish", "build", "construct", "erect", "pitch", "found", "create", "store", "save", "reserve"), ("建立", "設立", "搭建", "建造", "創辦", "儲存", "保留"), "proud", "pointing"),
    ("shut_down_close", "street_city", ("shut down", "close down", "turn off", "switch off", "power off", "stop", "halt", "finish", "end", "dead end"), ("關閉", "停業", "關掉", "停止", "結束", "完成", "死胡同"), "calm", "pointing"),
    ("run_out_empty", "indoor_room", ("run out", "use up", "exhausted", "empty", "deplete", "short of", "lack", "missing", "dry up", "dry out", "parch", "emaciated"), ("用完", "耗盡", "缺乏", "空", "短缺", "乾涸", "乾透", "瘦"), "surprised", "hands_up"),
    ("throw_discard", "street_city", ("throw away", "throw out", "discard", "get rid", "dispose", "dump", "trash", "waste", "do away with", "drop"), ("丟棄", "拋棄", "擺脫", "消除", "浪費", "丟掉"), "determined", "pointing"),
    ("put_on_wear", "indoor_room", ("put on", "dress up", "wear", "try on", "zip up", "button"), ("穿上", "戴上", "試穿", "打扮"), "happy", "normal"),
    ("take_off_flight", "water_horizon", ("take off", "airplane", "flight", "launch", "soar", "ascend", "rise"), ("起飛", "發射", "上升", "起程"), "proud", "pointing"),
    ("check_in_hotel", "indoor_room", ("check in", "check out", "hotel", "lobby", "register", "ticket"), ("辦理入住", "退房", "報到", "登記"), "happy", "holding"),
    ("set_off_depart", "park_nature", ("set off", "set out", "depart", "embark", "head for", "journey", "hike", "travel", "advance", "forward", "progress"), ("出發", "啟程", "動身", "旅行", "前進", "推進"), "determined", "waving"),
    ("escape_leave", "street_city", ("escape", "flee", "get away", "run away", "exit", "break free", "on the loose", "part", "dismantle", "distance", "far", "away", "leave"), ("逃脫", "逃跑", "離開", "拆開", "分開", "未被逮捕", "距離", "遠"), "determined", "running"),
    ("arrive_return", "park_nature", ("arrive", "reach", "return", "come back", "home", "welcome", "show up", "turn up", "drop by", "visit", "call on"), ("到達", "抵達", "回來", "返回", "拜訪", "露面", "出現", "歡迎"), "happy", "waving"),
    ("break_into_enter", "street_city", ("break into", "break in", "intrude", "burglar", "trespass"), ("闖入", "破門而入", "打斷"), "surprised", "hands_up"),
    ("put_out_fire", "street_city", ("put out", "extinguish", "fire", "flame", "blaze", "quench"), ("撲滅", "熄滅", "滅火"), "determined", "pointing"),
    ("pick_up_lift", "indoor_room", ("pick up", "lift", "raise", "collect", "fetch", "grab"), ("撿起", "拾起", "拿起", "接人", "學會"), "happy", "holding"),
    ("hang_up_phone", "indoor_room", ("hang up", "phone", "call", "telephone", "ring off", "dial"), ("掛斷電話", "打電話", "通話"), "calm", "holding"),
    ("take_over_control", "office_study", ("take over", "control", "command", "manage", "govern", "rule", "hand over"), ("接管", "接手", "控制", "管理", "移交"), "determined", "holding"),
    ("work_out_exercise", "park_nature", ("work out", "exercise", "train", "fitness", "gym", "muscle", "warm up"), ("運動", "鍛鍊", "健身", "暖身"), "proud", "hands_up"),
    ("burn_out_tired", "office_study", ("burn out", "wear out", "exhaust", "tired", "fatigue", "stay up", "overwork", "collapse"), ("精疲力竭", "筋疲力盡", "疲憊", "熬夜", "累垮"), "sad", "normal"),
    ("let_down_disappoint", "indoor_room", ("let down", "disappoint", "fail", "sad", "upset", "depress", "suffer", "worry", "lose", "blind", "sight", "die of", "regret", "dismiss", "lay off"), ("失望", "沮喪", "難過", "擔心", "受苦", "失敗", "失去", "失明", "死", "自責", "解雇"), "sad", "normal"),
    ("give_up_surrender", "park_nature", ("give up", "give in", "surrender", "abandon", "quit", "yield"), ("放棄", "屈服", "投降", "戒掉"), "sad", "hands_up"),
    ("overcome_climb", "park_nature", ("overcome", "get over", "pull through", "survive", "endure", "cope", "tackle", "climb", "bear", "tolerate", "put up with"), ("克服", "渡過", "熬過", "應付", "忍受", "撐過"), "determined", "hands_up"),
    ("win_success", "stage_spotlight", ("win", "succeed", "victory", "triumph", "achieve", "pass", "master", "pay off", "pull off", "famous", "glory", "champion", "prize"), ("成功", "勝利", "贏", "達成", "通過", "奏效", "出名", "成就", "冠軍"), "proud", "hands_up"),
    ("look_up_search", "office_study", ("look up", "refer to", "dictionary", "consult", "research", "study", "review", "brush up", "book", "school"), ("查閱", "查詢", "參考", "研究", "學習", "複習", "讀書"), "thinking", "leaning"),
    ("look_forward_eager", "park_nature", ("look forward", "expect", "anticipate", "eager", "hope", "wish", "long for"), ("期待", "盼望", "期望", "渴望"), "happy", "leaning"),
    ("search_discover", "park_nature", ("search", "look for", "seek", "find", "discover", "detect", "inspect", "check", "examine", "investigate", "look into", "spot", "distinguish", "tell apart", "glimpse", "emerge"), ("尋找", "搜尋", "發現", "調查", "檢查", "探究", "察覺", "分辨", "辨別", "一瞥", "形成"), "thinking", "leaning"),
    ("protect_guard", "park_nature", ("protect", "guard", "defend", "shield", "safe", "shelter", "preserve", "watch over", "keep"), ("保護", "守護", "防衛", "安全", "遮蔽", "保存", "守衛"), "calm", "holding"),
    ("danger_warning", "street_city", ("danger", "warn", "beware", "watch out", "look out", "caution", "careful", "risk", "hazard", "accident", "alert", "crash", "threat", "emergency", "armed", "weapon"), ("危險", "小心", "警告", "注意", "提防", "風險", "意外", "碰撞", "威脅", "緊急", "武裝"), "surprised", "hands_up"),
    ("connect_bridge", "water_horizon", ("connect", "link", "bridge", "tie", "relate", "associate", "get across", "communicate", "contact", "touch", "meet"), ("連接", "聯繫", "溝通", "橋樑", "關聯", "接觸", "傳達", "見面"), "happy", "waving"),
    ("choice_crossroads", "park_nature", ("choose", "decide", "select", "pick", "opt", "alternative", "either", "crossroads", "direction", "make up one's mind", "confused", "at a loss", "mislead", "astray"), ("選擇", "決定", "挑選", "抉擇", "方向", "下定決心", "困惑", "不知所措", "歧途"), "puzzled", "normal"),
    ("pay_back_return", "street_city", ("pay back", "repay", "refund", "owe", "return money"), ("償還", "報答", "還錢", "退款"), "happy", "holding"),
    ("money_cost", "office_study", ("money", "pay", "cost", "spend", "save", "afford", "debt", "bank", "cash", "price", "value", "worth", "fund", "expense", "buy", "sell", "wealth", "profit"), ("錢", "花費", "支付", "節省", "存錢", "負債", "價格", "價值", "費用", "買", "賣", "利潤"), "thinking", "holding"),
    ("vote_choose_group", "indoor_room", ("vote", "elect", "poll", "ballot", "democracy", "campaign", "approve", "motion", "public", "group", "team"), ("投票", "選舉", "表決", "贊成票", "反對票", "公眾", "團隊"), "determined", "holding"),
    ("memory_recall", "indoor_room", ("remember", "recall", "memory", "remind", "look back", "nostalgia", "forget", "slip one's mind", "name after", "past", "history", "story", "deep-rooted"), ("記得", "回想", "回憶", "提醒", "懷念", "忘記", "命名", "過去", "歷史", "根深蒂固"), "relieved", "holding"),
    ("transform_turn", "park_nature", ("turn into", "become", "change", "transform", "convert", "develop", "evolve", "shift", "adapt", "make into", "switch", "alter"), ("變成", "改變", "轉變", "化為", "發展", "適應", "轉換"), "surprised", "pointing"),
    ("focus_target", "park_nature", ("focus", "concentrate", "aim", "target", "zero in", "goal", "purpose", "intend", "stick to", "insist", "zeal", "eager", "keen"), ("專注", "集中", "瞄準", "目標", "旨在", "堅持", "熱衷", "決心"), "determined", "pointing"),
    ("secret_quiet", "indoor_room", ("secret", "quiet", "silent", "hide", "conceal", "private", "hush", "keep to", "lock", "confidential", "zip", "shut"), ("秘密", "安靜", "沉默", "隱藏", "隱瞞", "私下", "保守", "閉嘴", "鎖"), "sneaky", "normal"),
    ("alive_energy", "park_nature", ("alive", "lively", "vibrant", "active", "vigorous", "energetic", "bloom", "thrive", "teem", "full of", "healthy", "joy", "happy", "fun", "enjoy", "relax", "ease"), ("充滿", "活躍", "生氣勃勃", "健在", "精力", "蓬勃", "富於", "快樂", "高興", "痛快", "放鬆"), "happy", "hands_up"),
    ("work_study", "office_study", ("work", "study", "office", "practice", "homework", "make", "craft", "do", "handle", "apply", "person", "body", "throat"), ("工作", "學習", "辦公室", "練習", "準備", "辦理", "操作", "人", "身體", "喉結"), "determined", "normal"),
]


def classify_scene(record: Dict) -> Tuple[str, str, str, str]:
    """Return (scene_id, env_type, emotion, pose) matched to the phrasal verb."""
    syn = (record.get("syn") or "").lower()
    zh = (record.get("zh") or "").lower()
    phrase = (record.get("phrase") or "").lower()
    caption = (record.get("caption") or "").lower()
    ex = (record.get("example_en") or "").lower()

    best_score = 0
    best_match = None

    for scene_id, env_type, en_terms, zh_terms, emotion, pose in SCENE_RULES:
        score = 0
        for term in en_terms:
            if term in syn:
                score += 4
            if term in phrase:
                score += 4
            if term in caption:
                score += 2
            if term in ex:
                score += 1
        for term in zh_terms:
            if term in zh:
                score += 5
            if term in caption:
                score += 2
        if score > best_score:
            best_score = score
            best_match = (scene_id, env_type, emotion, pose)

    if best_match and best_score >= 2:
        return best_match

    fallbacks = [
        ("work_study", "office_study", "thinking", "normal"),
        ("explain_clarify", "office_study", "happy", "pointing"),
        ("connect_bridge", "water_horizon", "happy", "waving"),
        ("search_discover", "park_nature", "thinking", "leaning"),
        ("choice_crossroads", "park_nature", "puzzled", "normal"),
    ]
    return fallbacks[(int(record.get("num", 1)) - 1) % len(fallbacks)]


def draw_environment(env_type: str, idx: int) -> str:
    """Render a layered, cel-shaded textbook environment backdrop."""
    parts: List[str] = [
        '<defs>'
        '<linearGradient id="skyG" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#F6FCF7"/>'
        '<stop offset="100%" stop-color="#E1F3E6"/>'
        '</linearGradient>'
        '<linearGradient id="wallG" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#FFFDF7"/>'
        '<stop offset="100%" stop-color="#EFF8F1"/>'
        '</linearGradient>'
        '<linearGradient id="spotG" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#FFEAA0" stop-opacity="0.55"/>'
        '<stop offset="100%" stop-color="#FFEAA0" stop-opacity="0.04"/>'
        '</linearGradient>'
        '</defs>'
    ]

    if env_type == "indoor_room":
        parts.append('<rect width="800" height="600" fill="url(#wallG)"/>')
        parts.append(f'<rect x="0" y="455" width="800" height="145" fill="#EAD7BD"/>')
        parts.append(f'<line x1="0" y1="455" x2="800" y2="455" stroke="{INK}" stroke-width="3"/>')
        for fx in range(40, 800, 140):
            parts.append(f'<line x1="{fx}" y1="455" x2="{fx-35}" y2="600" stroke="#D1BA9B" stroke-width="2"/>')
        # Window on left with soft curtains & distant tree
        parts.append(f'<rect x="55" y="70" width="150" height="165" rx="10" fill="#DDF0F9" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="115" cy="185" r="32" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<circle cx="155" cy="195" r="24" fill="{SAGE_MID}" opacity="0.6"/>')
        parts.append(f'<line x1="130" y1="70" x2="130" y2="235" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<line x1="55" y1="152" x2="205" y2="152" stroke="{INK}" stroke-width="2.5"/>')
        # Framed wall art
        parts.append(f'<rect x="655" y="85" width="90" height="72" rx="8" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="685" cy="112" r="11" fill="{GOLD}"/>')
        parts.append(f'<polygon points="670,145 700,115 732,145" fill="{SAGE_LIGHT}"/>')
        # Potted plant in corner
        parts.append(f'<polygon points="56,455 96,455 90,492 62,492" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<ellipse cx="66" cy="435" rx="16" ry="9" transform="rotate(-30 66 435)" fill="{SAGE_MID}" stroke="{INK}" stroke-width="2.2"/>')
        parts.append(f'<ellipse cx="86" cy="432" rx="16" ry="9" transform="rotate(30 86 432)" fill="{SAGE_MID}" stroke="{INK}" stroke-width="2.2"/>')
        parts.append(f'<ellipse cx="76" cy="422" rx="10" ry="18" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="2.2"/>')
        # Floor rug
        parts.append(f'<ellipse cx="400" cy="515" rx="280" ry="38" fill="{SAGE_PALE}" stroke="{SAGE_MID}" stroke-width="2.5"/>')

    elif env_type == "office_study":
        parts.append('<rect width="800" height="600" fill="url(#wallG)"/>')
        parts.append('<rect x="0" y="460" width="800" height="140" fill="#E3EDE5"/>')
        parts.append(f'<line x1="0" y1="460" x2="800" y2="460" stroke="{INK}" stroke-width="3"/>')
        # Bookshelf left
        parts.append(f'<rect x="45" y="90" width="140" height="190" rx="10" fill="{WOOD}" opacity="0.22" stroke="{INK}" stroke-width="2.5"/>')
        for sy in (148, 212):
            parts.append(f'<line x1="45" y1="{sy}" x2="185" y2="{sy}" stroke="{INK}" stroke-width="2.5"/>')
        for bx, bh, col in [(58, 42, SAGE_MID), (76, 48, GOLD), (96, 38, CORAL), (114, 46, SKY), (138, 44, SAGE_DARK)]:
            parts.append(f'<rect x="{bx}" y="{148-bh}" width="15" height="{bh}" rx="3" fill="{col}" stroke="{INK}" stroke-width="2"/>')
        for bx, bh, col in [(62, 46, SKY), (82, 40, SAGE_LIGHT), (104, 48, GOLD), (126, 42, CORAL)]:
            parts.append(f'<rect x="{bx}" y="{212-bh}" width="16" height="{bh}" rx="3" fill="{col}" stroke="{INK}" stroke-width="2"/>')
        # Corkboard right
        parts.append(f'<rect x="615" y="75" width="135" height="95" rx="8" fill="#E8CFAF" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="632" y="92" width="38" height="32" rx="4" fill="#FFFDF7" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(f'<rect x="684" y="102" width="44" height="36" rx="4" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="651" cy="94" r="4" fill="{CORAL}"/>')
        parts.append(f'<circle cx="706" cy="104" r="4" fill="{SAGE_DARK}"/>')

    elif env_type == "street_city":
        parts.append('<rect width="800" height="600" fill="url(#skyG)"/>')
        # Soft skyline silhouettes
        for bx, bw, bh in [(30, 80, 175), (120, 65, 220), (200, 95, 150), (540, 85, 195), (640, 110, 235)]:
            parts.append(f'<rect x="{bx}" y="{430-bh}" width="{bw}" height="{bh}" rx="6" fill="#CBE7D3" opacity="0.72"/>')
        # Lamp post
        parts.append(f'<line x1="78" y1="150" x2="78" y2="445" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
        parts.append(f'<circle cx="78" cy="140" r="16" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        # Sidewalk & curb
        parts.append('<rect x="0" y="445" width="800" height="155" fill="#DCECE0"/>')
        parts.append(f'<line x1="0" y1="445" x2="800" y2="445" stroke="{INK}" stroke-width="3"/>')
        parts.append('<rect x="0" y="490" width="800" height="110" fill="#CBE3D1"/>')
        # Street tree
        parts.append(f'<line x1="720" y1="310" x2="720" y2="445" stroke="{WOOD_DARK}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<circle cx="720" cy="270" r="48" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(f'<circle cx="695" cy="285" r="30" fill="{SAGE_MID}" opacity="0.45"/>')

    elif env_type == "stage_spotlight":
        parts.append('<rect width="800" height="600" fill="#2A4A38"/>')
        parts.append('<polygon points="240,0 560,0 710,500 90,500" fill="url(#spotG)"/>')
        parts.append(f'<path d="M0 0 H145 Q90 250 130 470 H0 Z" fill="{CORAL}" opacity="0.88" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M800 0 H655 Q710 250 670 470 H800 Z" fill="{CORAL}" opacity="0.88" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="0" y="460" width="800" height="140" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="0" y1="505" x2="800" y2="505" stroke="{WOOD_DARK}" stroke-width="2.2"/>')

    elif env_type == "water_horizon":
        parts.append('<rect width="800" height="600" fill="url(#skyG)"/>')
        parts.append(f'<circle cx="660" cy="115" r="48" fill="{GOLD}" opacity="0.75"/>')
        parts.append('<path d="M0 365 Q180 315 390 365 T800 345 L800 430 L0 430 Z" fill="#C4E6CF"/>')
        parts.append('<rect x="0" y="405" width="800" height="195" fill="#9BD0EA"/>')
        parts.append(f'<path d="M0 405 Q100 392 200 405 T400 405 T600 405 T800 405" fill="none" stroke="{INK}" stroke-width="3"/>')
        for wx, wy in [(90, 465), (270, 515), (510, 455), (650, 535)]:
            parts.append(f'<path d="M{wx} {wy} Q{wx+35} {wy-10} {wx+70} {wy}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>')
        # Distant gulls
        parts.append(f'<path d="M180 120 Q192 108 204 120 Q216 108 228 120" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')

    else:  # park_nature
        parts.append('<rect width="800" height="600" fill="url(#skyG)"/>')
        parts.append(f'<circle cx="685" cy="95" r="44" fill="{GOLD}" opacity="0.72"/>')
        # Clouds
        parts.append('<path d="M85 110 C75 86 110 74 130 88 C150 68 192 78 192 104 C215 108 212 132 185 132 L95 132 C72 132 68 112 85 110 Z" fill="#fff" opacity="0.9"/>')
        parts.append('<path d="M0 440 Q210 385 450 435 T800 415 L800 600 L0 600 Z" fill="#C9EBD3"/>')
        parts.append('<path d="M0 485 Q260 445 530 485 T800 470 L800 600 L0 600 Z" fill="#B1DFC0"/>')
        # Left tree & bushes
        parts.append(f'<line x1="72" y1="340" x2="72" y2="455" stroke="{WOOD_DARK}" stroke-width="11" stroke-linecap="round"/>')
        parts.append(f'<circle cx="72" cy="295" r="52" fill="{SAGE_MID}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(f'<circle cx="96" cy="278" r="30" fill="{SAGE_LIGHT}" opacity="0.75"/>')
        # Wildflower tufts
        for fx, fy, col in [(680, 515, GOLD), (725, 495, CORAL), (120, 535, "#fff")]:
            parts.append(f'<circle cx="{fx}" cy="{fy}" r="7" fill="{col}" stroke="{INK}" stroke-width="1.8"/>')

    return "".join(parts)


def draw_face_details(cx: float, cy: float, emotion: str, scale: float = 1.0) -> str:
    """Draw expressive eyes, eyebrows, cheeks, and mouth."""
    s = scale
    parts: List[str] = []
    ex = 11 * s
    ey = cy - 2 * s

    if emotion in ("happy", "proud", "relieved"):
        if emotion == "proud":
            parts.append(f'<path d="M{cx-ex-5*s:.1f} {ey:.1f} Q{cx-ex:.1f} {ey-7*s:.1f} {cx-ex+5*s:.1f} {ey:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
            parts.append(f'<path d="M{cx+ex-5*s:.1f} {ey:.1f} Q{cx+ex:.1f} {ey-7*s:.1f} {cx+ex+5*s:.1f} {ey:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        else:
            parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{3.3*s:.1f}" fill="{INK}"/>')
            parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{3.3*s:.1f}" fill="{INK}"/>')
            parts.append(f'<circle cx="{cx-ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1.1*s:.1f}" fill="#fff"/>')
            parts.append(f'<circle cx="{cx+ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1.1*s:.1f}" fill="#fff"/>')
        parts.append(f'<path d="M{cx-9*s:.1f} {cy+8*s:.1f} Q{cx:.1f} {cy+16*s:.1f} {cx+9*s:.1f} {cy+8*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>')
        parts.append(f'<ellipse cx="{cx-15*s:.1f}" cy="{cy+6*s:.1f}" rx="{4.2*s:.1f}" ry="{2.4*s:.1f}" fill="{CORAL}" opacity="0.45"/>')
        parts.append(f'<ellipse cx="{cx+15*s:.1f}" cy="{cy+6*s:.1f}" rx="{4.2*s:.1f}" ry="{2.4*s:.1f}" fill="{CORAL}" opacity="0.45"/>')
    elif emotion == "surprised":
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{4.4*s:.1f}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{4.4*s:.1f}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<path d="M{cx-ex-4*s:.1f} {ey-8*s:.1f} Q{cx-ex:.1f} {ey-12*s:.1f} {cx-ex+4*s:.1f} {ey-8*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx+ex-4*s:.1f} {ey-8*s:.1f} Q{cx+ex:.1f} {ey-12*s:.1f} {cx+ex+4*s:.1f} {ey-8*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy+11*s:.1f}" rx="{4.5*s:.1f}" ry="{5.5*s:.1f}" fill="{CORAL}" stroke="{INK}" stroke-width="2.4"/>')
    elif emotion in ("frustrated", "determined"):
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey+1*s:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey+1*s:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<line x1="{cx-ex-5*s:.1f}" y1="{ey-7*s:.1f}" x2="{cx-ex+5*s:.1f}" y2="{ey-3*s:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        parts.append(f'<line x1="{cx+ex+5*s:.1f}" y1="{ey-7*s:.1f}" x2="{cx+ex-5*s:.1f}" y2="{ey-3*s:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        if emotion == "frustrated":
            parts.append(f'<path d="M{cx-9*s:.1f} {cy+12*s:.1f} Q{cx-3*s:.1f} {cy+7*s:.1f} {cx:.1f} {cy+12*s:.1f} Q{cx+4*s:.1f} {cy+7*s:.1f} {cx+9*s:.1f} {cy+12*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
        else:
            parts.append(f'<path d="M{cx-7*s:.1f} {cy+10*s:.1f} Q{cx:.1f} {cy+13*s:.1f} {cx+8*s:.1f} {cy+9*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>')
    elif emotion in ("puzzled", "thinking"):
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey-1*s:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<path d="M{cx-ex-4*s:.1f} {ey-8*s:.1f} Q{cx-ex:.1f} {ey-11*s:.1f} {cx-ex+4*s:.1f} {ey-7*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
        parts.append(f'<line x1="{cx+ex-4*s:.1f}" y1="{ey-6*s:.1f}" x2="{cx+ex+5*s:.1f}" y2="{ey-6*s:.1f}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx-6*s:.1f} {cy+11*s:.1f} Q{cx:.1f} {cy+9*s:.1f} {cx+6*s:.1f} {cy+12*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    elif emotion == "sad":
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey+1*s:.1f}" r="{3.1*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey+1*s:.1f}" r="{3.1*s:.1f}" fill="{INK}"/>')
        parts.append(f'<line x1="{cx-ex-5*s:.1f}" y1="{ey-4*s:.1f}" x2="{cx-ex+4*s:.1f}" y2="{ey-8*s:.1f}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'<line x1="{cx+ex+5*s:.1f}" y1="{ey-4*s:.1f}" x2="{cx+ex-4*s:.1f}" y2="{ey-8*s:.1f}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx-8*s:.1f} {cy+14*s:.1f} Q{cx:.1f} {cy+7*s:.1f} {cx+8*s:.1f} {cy+14*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    elif emotion == "sneaky":
        parts.append(f'<line x1="{cx-ex-4*s:.1f}" y1="{ey:.1f}" x2="{cx-ex+5*s:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        parts.append(f'<line x1="{cx+ex-5*s:.1f}" y1="{ey:.1f}" x2="{cx+ex+4*s:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx-7*s:.1f} {cy+10*s:.1f} Q{cx+2*s:.1f} {cy+14*s:.1f} {cx+9*s:.1f} {cy+7*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    else:
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
        parts.append(f'<circle cx="{cx-ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1*s:.1f}" fill="#fff"/>')
        parts.append(f'<circle cx="{cx+ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1*s:.1f}" fill="#fff"/>')
        parts.append(f'<path d="M{cx-6*s:.1f} {cy+9*s:.1f} Q{cx:.1f} {cy+13*s:.1f} {cx+6*s:.1f} {cy+9*s:.1f}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    return "".join(parts)


def draw_character(
    char_type: str,
    cx: float,
    cy: float,
    emotion: str = "happy",
    pose: str = "normal",
    scale: float = 1.0,
    flip: bool = False,
) -> str:
    """Draw a richly cel-shaded human or animal character with emotion overlays."""
    sx = -scale if flip else scale
    out: List[str] = [f'<g transform="translate({cx:.1f},{cy:.1f}) scale({sx:.3f},{scale:.3f})">']
    out.append(f'<ellipse cx="0" cy="118" rx="54" ry="12" fill="{SAGE_DARK}" opacity="0.18"/>')

    if char_type == "fox":
        out.append(f'<path d="M-26 68 Q-86 58 -78 14 Q-62 -2 -38 28 Q-24 44 -20 62 Z" fill="#D96B43" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append('<path d="M-78 14 Q-65 2 -52 16 Q-62 24 -75 24 Z" fill="#FFF7EB"/>')
    elif char_type == "cat":
        out.append(f'<path d="M-24 72 Q-75 74 -70 32 Q-66 12 -52 18" fill="none" stroke="#E0A46A" stroke-width="11" stroke-linecap="round"/>')
        out.append(f'<path d="M-24 72 Q-75 74 -70 32 Q-66 12 -52 18" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    elif char_type == "dog":
        out.append(f'<path d="M-28 65 Q-64 46 -56 20" fill="none" stroke="#E6B668" stroke-width="12" stroke-linecap="round"/>')
        out.append(f'<path d="M-28 65 Q-64 46 -56 20" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    elif char_type == "rabbit":
        out.append(f'<circle cx="-32" cy="70" r="12" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')

    if pose == "running":
        out.append(f'<path d="M-14 74 L-34 110 L-46 110" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<path d="M14 74 L38 106 L52 104" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
    else:
        out.append(f'<line x1="-16" y1="74" x2="-18" y2="112" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<line x1="16" y1="74" x2="18" y2="112" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="-20" cy="114" rx="12" ry="6.5" fill="#2F4F3C" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<ellipse cx="20" cy="114" rx="12" ry="6.5" fill="#2F4F3C" stroke="{INK}" stroke-width="3"/>')

    torso_colors = {
        "office_worker": "#4B9369", "student": "#57A678", "traveler": "#71B48C",
        "chef": "#FFFFFF", "artist": "#5E9B79", "runner": "#3E885F",
        "grandparent": "#82BA98", "teacher": "#367855", "fox": "#4B9369",
        "cat": "#62A87D", "dog": "#50986E", "owl": "#946F4B",
        "panda": "#FFFFFF", "rabbit": "#6EB087", "bear": "#58956F", "penguin": "#2B3F34",
    }
    torso_fill = torso_colors.get(char_type, SAGE_MID)
    out.append(f'<path d="M-34 12 C-38 56 -32 82 -24 84 L24 84 C32 82 38 56 34 12 C24 -2 -24 -2 -34 12 Z" fill="{torso_fill}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    # Subtle cel-shade right side of torso
    out.append('<path d="M16 8 C28 24 31 64 21 81 L25 81 C35 64 32 24 20 8 Z" fill="#000" opacity="0.10"/>')

    if char_type == "office_worker":
        out.append(f'<polygon points="0,4 -6,28 0,44 6,28" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>')
        out.append(f'<rect x="10" y="34" width="14" height="14" rx="3" fill="none" stroke="{INK}" stroke-width="2"/>')
    elif char_type == "chef":
        out.append(f'<rect x="-22" y="24" width="44" height="58" rx="6" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="2.8"/>')
    elif char_type == "traveler":
        out.append(f'<line x1="-18" y1="6" x2="-14" y2="74" stroke="{WOOD_DARK}" stroke-width="5"/>')
        out.append(f'<line x1="18" y1="6" x2="14" y2="74" stroke="{WOOD_DARK}" stroke-width="5"/>')
    elif char_type == "panda":
        out.append('<path d="M-32 10 Q0 28 32 10 L35 28 Q0 42 -35 28 Z" fill="#2B3F34"/>')
        out.append(f'<rect x="-18" y="2" width="36" height="12" rx="6" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
    elif char_type == "penguin":
        out.append('<ellipse cx="0" cy="46" rx="22" ry="34" fill="#FFFDF8"/>')
        out.append(f'<polygon points="-10,6 0,12 10,6 10,16 0,10 -10,16" fill="{CORAL}" stroke="{INK}" stroke-width="2"/>')
    elif char_type == "owl":
        out.append(f'<ellipse cx="0" cy="46" rx="22" ry="30" fill="#EAD6B7" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<path d="M-10 38 Q-5 44 0 38 Q5 44 10 38" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    elif char_type == "teacher":
        out.append(f'<polygon points="-14,4 0,20 14,4" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')

    skin_colors = {
        "office_worker": "#FAD8B8", "student": "#F7CFAF", "traveler": "#E8B78E",
        "chef": "#FAD8B8", "artist": "#F5CA9F", "runner": "#D99F73",
        "grandparent": "#FAD8B8", "teacher": "#F4C9A4", "fox": "#D96B43",
        "cat": "#E8B178", "dog": "#E6B668", "owl": "#946F4B",
        "panda": "#2B3F34", "rabbit": "#FFFDF8", "bear": "#A6734B", "penguin": "#2B3F34",
    }
    hand_fill = skin_colors.get(char_type, "#FAD8B8")

    if pose == "hands_up":
        for side in (-1, 1):
            out.append(f'<path d="M{side*32} 16 Q{side*58} -6 {side*52} -32" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
            out.append(f'<path d="M{side*32} 16 Q{side*58} -6 {side*52} -32" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
            out.append(f'<circle cx="{side*52}" cy="-35" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
    elif pose == "pointing":
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="-35" cy="58" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<path d="M32 16 L68 2" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 16 L68 2" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="71" cy="1" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
    elif pose == "waving":
        out.append(f'<path d="M-32 18 Q-48 42 -38 56" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 Q-48 42 -38 56" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="-36" cy="58" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<path d="M32 16 Q62 -4 60 -30" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 16 Q62 -4 60 -30" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="60" cy="-34" r="9" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
    elif pose == "arms_crossed":
        out.append(f'<path d="M-34 18 Q-8 38 22 32" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-34 18 Q-8 38 22 32" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<path d="M34 18 Q8 42 -22 34" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M34 18 Q8 42 -22 34" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    elif pose == "leaning":
        out.append(f'<path d="M-32 18 L-50 48" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 L-50 48" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 Q54 34 62 12" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 Q54 34 62 12" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="64" cy="10" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
    elif pose == "running":
        out.append(f'<path d="M-32 18 L-58 34" fill="none" stroke="{torso_fill}" stroke-width="13" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 L-58 34" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 L58 6" fill="none" stroke="{torso_fill}" stroke-width="13" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 L58 6" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    else:
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="-35" cy="58" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<path d="M32 18 Q48 40 46 52" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 Q48 40 46 52" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="46" cy="54" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')

    hy = -32
    if char_type in ("office_worker", "student", "traveler", "chef", "artist", "runner", "grandparent", "teacher"):
        out.append(f'<circle cx="-33" cy="{hy+4}" r="7" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="33" cy="{hy+4}" r="7" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="0" cy="{hy}" r="33" fill="{hand_fill}" stroke="{INK}" stroke-width="3.5"/>')
        if char_type == "office_worker":
            out.append(f'<path d="M-33 {hy-6} Q-28 {hy-40} 0 {hy-38} Q28 {hy-40} 33 {hy-6} Q14 {hy-20} -33 {hy-6} Z" fill="#3D2B1F" stroke="{INK}" stroke-width="3.2"/>')
        elif char_type == "student":
            out.append(f'<path d="M-33 {hy-4} Q-24 {hy-42} 4 {hy-38} Q30 {hy-38} 33 {hy-4} Q10 {hy-18} -33 {hy-4} Z" fill="#4A3525" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<circle cx="-11" cy="{hy-2}" r="10" fill="none" stroke="{INK}" stroke-width="2.8"/>')
            out.append(f'<circle cx="11" cy="{hy-2}" r="10" fill="none" stroke="{INK}" stroke-width="2.8"/>')
            out.append(f'<line x1="-1" y1="{hy-2}" x2="1" y2="{hy-2}" stroke="{INK}" stroke-width="2.8"/>')
        elif char_type == "traveler":
            out.append(f'<path d="M-33 {hy-10} Q0 {hy-46} 34 {hy-10} Z" fill="#4B9369" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<path d="M-34 {hy-10} L44 {hy-12}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
        elif char_type == "chef":
            out.append(f'<path d="M-24 {hy-22} C-38 {hy-46} -18 {hy-62} 0 {hy-56} C18 {hy-62} 38 {hy-46} 24 {hy-22} Z" fill="#FFFFFF" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<rect x="-24" y="{hy-24}" width="48" height="10" rx="4" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        elif char_type == "artist":
            out.append(f'<path d="M-34 {hy-10} Q-10 {hy-48} 34 {hy-18} Q26 {hy-4} -34 {hy-10} Z" fill="{CORAL}" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<line x1="2" y1="{hy-36}" x2="6" y2="{hy-44}" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        elif char_type == "runner":
            out.append(f'<path d="M-32 {hy-6} Q0 {hy-42} 32 {hy-6} Z" fill="#2F2621" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<rect x="-33" y="{hy-17}" width="66" height="9" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>')
        elif char_type == "grandparent":
            out.append(f'<circle cx="0" cy="{hy-42}" r="14" fill="#E6ECE8" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<path d="M-33 {hy-4} Q-24 {hy-40} 0 {hy-38} Q24 {hy-40} 33 {hy-4} Q0 {hy-18} -33 {hy-4} Z" fill="#E6ECE8" stroke="{INK}" stroke-width="3.2"/>')
        elif char_type == "teacher":
            out.append(f'<path d="M-33 {hy-4} Q0 {hy-44} 33 {hy-4} Q14 {hy-16} -33 {hy-4} Z" fill="#5A3E2B" stroke="{INK}" stroke-width="3.2"/>')
            out.append(f'<rect x="-21" y="{hy-10}" width="18" height="12" rx="4" fill="none" stroke="{INK}" stroke-width="2.5"/>')
            out.append(f'<rect x="3" y="{hy-10}" width="18" height="12" rx="4" fill="none" stroke="{INK}" stroke-width="2.5"/>')
            out.append(f'<line x1="-3" y1="{hy-4}" x2="3" y2="{hy-4}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(draw_face_details(0, hy + 4, emotion, 1.0))

    elif char_type == "fox":
        out.append(f'<polygon points="-32,-44 -26,-78 -6,-56" fill="#D96B43" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<polygon points="32,-44 26,-78 6,-56" fill="#D96B43" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="36" ry="30" fill="#D96B43" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<path d="M-34 {hy+4} Q-14 {hy+2} 0 {hy+14} Q14 {hy+2} 34 {hy+4} Q22 {hy+30} 0 {hy+30} Q-22 {hy+30} -34 {hy+4} Z" fill="#FFF7EB"/>')
        out.append(f'<circle cx="0" cy="{hy+8}" r="4.5" fill="{INK}"/>')
        out.append(draw_face_details(0, hy - 2, emotion, 0.95))

    elif char_type == "cat":
        out.append(f'<polygon points="-30,-42 -28,-74 -8,-56" fill="#E8B178" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<polygon points="30,-42 28,-74 8,-56" fill="#E8B178" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="34" ry="30" fill="#E8B178" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<line x1="-38" y1="{hy+4}" x2="-20" y2="{hy+6}" stroke="{INK}" stroke-width="2.2"/>')
        out.append(f'<line x1="-38" y1="{hy+12}" x2="-20" y2="{hy+10}" stroke="{INK}" stroke-width="2.2"/>')
        out.append(f'<line x1="38" y1="{hy+4}" x2="20" y2="{hy+6}" stroke="{INK}" stroke-width="2.2"/>')
        out.append(f'<line x1="38" y1="{hy+12}" x2="20" y2="{hy+10}" stroke="{INK}" stroke-width="2.2"/>')
        out.append(f'<polygon points="-4,-26 4,-26 0,-21" fill="{CORAL}"/>')
        out.append(draw_face_details(0, hy - 2, emotion, 0.95))

    elif char_type == "dog":
        out.append(f'<ellipse cx="-34" cy="{hy+6}" rx="11" ry="24" transform="rotate(14 -34 -26)" fill="#BA823A" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="34" cy="{hy+6}" rx="11" ry="24" transform="rotate(-14 34 -26)" fill="#BA823A" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<circle cx="0" cy="{hy}" r="33" fill="#E6B668" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="0" cy="{hy+10}" rx="14" ry="11" fill="#FFF3DD"/>')
        out.append(f'<ellipse cx="0" cy="{hy+5}" rx="5.5" ry="4" fill="{INK}"/>')
        out.append(draw_face_details(0, hy - 4, emotion, 0.95))

    elif char_type == "owl":
        out.append(f'<polygon points="-28,-48 -36,-68 -14,-56" fill="#946F4B" stroke="{INK}" stroke-width="3.2"/>')
        out.append(f'<polygon points="28,-48 36,-68 14,-56" fill="#946F4B" stroke="{INK}" stroke-width="3.2"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="34" ry="30" fill="#946F4B" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<circle cx="-13" cy="{hy-2}" r="13" fill="#FFF9EE" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="13" cy="{hy-2}" r="13" fill="#FFF9EE" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="-5,{hy+5} 5,{hy+5} 0,{hy+13}" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>')
        out.append(draw_face_details(0, hy, emotion, 0.95))

    elif char_type == "panda":
        out.append(f'<circle cx="-26" cy="{hy-24}" r="12" fill="#2B3F34" stroke="{INK}" stroke-width="3.2"/>')
        out.append(f'<circle cx="26" cy="{hy-24}" r="12" fill="#2B3F34" stroke="{INK}" stroke-width="3.2"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="35" ry="31" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        out.append('<ellipse cx="-13" cy="-34" rx="10" ry="8" transform="rotate(-16 -13 -34)" fill="#2B3F34"/>')
        out.append('<ellipse cx="13" cy="-34" rx="10" ry="8" transform="rotate(16 13 -34)" fill="#2B3F34"/>')
        out.append(f'<ellipse cx="0" cy="{hy+7}" rx="5" ry="3.5" fill="{INK}"/>')
        out.append(f'<circle cx="-13" cy="{hy-2}" r="3.2" fill="#fff"/>')
        out.append(f'<circle cx="13" cy="{hy-2}" r="3.2" fill="#fff"/>')
        out.append(f'<path d="M-7 {hy+14} Q0 {hy+19} 7 {hy+14}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')

    elif char_type == "rabbit":
        out.append(f'<ellipse cx="-14" cy="{hy-44}" rx="9" ry="26" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="14" cy="{hy-44}" rx="9" ry="26" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="-14" cy="{hy-44}" rx="4.5" ry="18" fill="#F4B6B2"/>')
        out.append(f'<ellipse cx="14" cy="{hy-44}" rx="4.5" ry="18" fill="#F4B6B2"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="33" ry="29" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<circle cx="0" cy="{hy+6}" r="4" fill="{CORAL}"/>')
        out.append(draw_face_details(0, hy - 2, emotion, 0.95))

    elif char_type == "bear":
        out.append(f'<circle cx="-25" cy="{hy-24}" r="11" fill="#A6734B" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<circle cx="25" cy="{hy-24}" r="11" fill="#A6734B" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="0" cy="{hy}" rx="34" ry="30" fill="#A6734B" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<ellipse cx="0" cy="{hy+9}" rx="15" ry="11" fill="#E8CFAF"/>')
        out.append(f'<ellipse cx="0" cy="{hy+4}" rx="5" ry="3.5" fill="{INK}"/>')
        out.append(draw_face_details(0, hy - 4, emotion, 0.95))

    else:  # penguin
        out.append(f'<circle cx="0" cy="{hy}" r="32" fill="#2B3F34" stroke="{INK}" stroke-width="3.5"/>')
        out.append(f'<path d="M-24 {hy+4} Q-14 {hy-16} 0 {hy-6} Q14 {hy-16} 24 {hy+4} Q20 {hy+28} 0 {hy+28} Q-20 {hy+28} -24 {hy+4} Z" fill="#FFFDF8"/>')
        out.append(f'<polygon points="-6,{hy+4} 6,{hy+4} 0,{hy+13}" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>')
        out.append(draw_face_details(0, hy - 2, emotion, 0.92))

    # Expressive emotion overlay
    if emotion in ("frustrated", "surprised"):
        out.append(f'<path d="M44 -56 Q52 -46 46 -38 Q38 -42 44 -56 Z" fill="{SKY}" stroke="{INK}" stroke-width="2"/>')
    elif emotion in ("happy", "proud"):
        out.append(f'<polygon points="48,-76 51,-68 59,-65 51,-62 48,-54 45,-62 37,-65 45,-68" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>')
    elif emotion == "puzzled":
        out.append(f'<path d="M38 -74 Q48 -84 56 -72 Q62 -64 52 -58" fill="none" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="51" cy="-49" r="3.5" fill="{CORAL}"/>')

    out.append("</g>")
    return "".join(out)


def draw_example_accent(record: Dict, scene_id: str) -> str:
    """Add a subtle top-right or secondary visual clue derived from the example sentence."""
    ex = (record.get("example_en") or "").lower()
    zh = (record.get("zh") or "").lower()
    txt = ex + " " + zh

    if any(w in txt for w in ("rain", "storm", "umbrella", "weather")) and scene_id not in ("for_sake_help", "clear_the_air"):
        return f'<g transform="translate(690,55)"><path d="M12 28 C4 14 22 4 36 12 C48 2 70 10 66 26 C78 32 70 48 54 46 L16 46 C4 46 2 32 12 28 Z" fill="#D4E2DC" stroke="{INK}" stroke-width="2.5"/><line x1="24" y1="54" x2="18" y2="70" stroke="{SKY}" stroke-width="3.2" stroke-linecap="round"/><line x1="48" y1="54" x2="42" y2="70" stroke="{SKY}" stroke-width="3.2" stroke-linecap="round"/></g>'
    if any(w in txt for w in ("letter", "mail", "message", "news", "contract")) and scene_id not in ("follow_rule_base", "broadcast_spread", "in_the_air"):
        return f'<g transform="translate(670,48)"><rect x="0" y="0" width="76" height="48" rx="8" fill="#FFFDF8" stroke="{INK}" stroke-width="2.6"/><polyline points="4,4 38,28 72,4" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/></g>'
    if any(w in txt for w in ("clock", "hour", "minute", "time", "schedule")) and scene_id not in ("now_and_again", "wait_delay", "hurry_run", "wake_up_morning"):
        return f'<g transform="translate(715,72)"><circle cx="0" cy="0" r="28" fill="#fff" stroke="{INK}" stroke-width="2.8"/><line x1="0" y1="0" x2="0" y2="-16" stroke="{INK}" stroke-width="3" stroke-linecap="round"/><line x1="0" y1="0" x2="12" y2="8" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/></g>'
    if any(w in txt for w in ("money", "dollar", "salary", "price", "wage", "coin")) and scene_id not in ("money_cost", "pay_back_return", "add_up"):
        return f'<g transform="translate(710,74)"><ellipse cx="0" cy="10" rx="22" ry="9" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/><ellipse cx="0" cy="-2" rx="22" ry="9" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/><ellipse cx="0" cy="-14" rx="22" ry="9" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/></g>'
    if any(w in txt for w in ("ship", "boat", "sea", "ocean", "river")) and scene_id not in ("connect_bridge", "alone_solo"):
        return f'<g transform="translate(670,58)"><polygon points="8,30 68,30 56,48 20,48" fill="{WOOD}" stroke="{INK}" stroke-width="2.5"/><polygon points="38,0 38,26 60,26" fill="#fff" stroke="{INK}" stroke-width="2.5"/></g>'
    return ""


def draw_scene_props(scene_id: str, char_type: str, emotion: str, pose: str, idx: int) -> str:
    """Compose rich multi-prop storytelling scenes tailored to each phrasal verb."""
    companion = CHARACTERS[(idx + 5) % len(CHARACTERS)]
    parts: List[str] = []

    if scene_id == "under_age":
        parts.append(f'<line x1="415" y1="120" x2="415" y2="465" stroke="{WOOD_DARK}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<rect x="330" y="210" width="220" height="18" rx="6" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="620" cy="240" r="56" fill="#FFF0ED" stroke="{CORAL}" stroke-width="12"/>')
        parts.append(f'<line x1="580" y1="200" x2="660" y2="280" stroke="{CORAL}" stroke-width="12" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 260, 385, "puzzled", "normal", 0.78))

    elif scene_id == "over_age":
        parts.append(f'<path d="M400 465 V275 A95 85 0 0 1 590 275 V465" fill="none" stroke="{WOOD_DARK}" stroke-width="16"/>')
        parts.append(f'<line x1="370" y1="195" x2="620" y2="195" stroke="{CORAL}" stroke-width="5" stroke-dasharray="10 8"/>')
        parts.append(draw_character(char_type, 240, 325, "surprised", "pointing", 1.25))

    elif scene_id == "of_all_ages":
        parts.append(draw_character(char_type, 200, 385, "happy", "waving", 0.76))
        parts.append(draw_character(companion, 405, 345, "happy", "normal", 1.10))
        parts.append(draw_character("grandparent", 605, 350, "relieved", "waving", 1.05, flip=True))

    elif scene_id == "come_of_age":
        parts.append(f'<polygon points="440,210 550,165 660,210 550,255" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="495" y="235" width="110" height="40" rx="8" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="640" y1="215" x2="640" y2="295" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<circle cx="550" cy="365" r="34" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="576" y="357" width="66" height="16" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 235, 345, "proud", "hands_up", 1.18))

    elif scene_id == "exceed_above":
        parts.append(f'<rect x="355" y="115" width="380" height="335" rx="20" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        for gy in (185, 250, 315, 380):
            parts.append(f'<line x1="385" y1="{gy}" x2="705" y2="{gy}" stroke="#E5EFE8" stroke-width="2.2"/>')
        parts.append(f'<line x1="385" y1="305" x2="705" y2="305" stroke="{CORAL}" stroke-width="4.5" stroke-dasharray="10 8"/>')
        for bx, bh, col in [(405, 75, SAGE_LIGHT), (475, 105, SAGE_LIGHT), (545, 92, SAGE_LIGHT), (620, 245, SAGE_MID)]:
            parts.append(f'<rect x="{bx}" y="{415-bh}" width="50" height="{bh}" rx="8" fill="{col}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="645,112 653,134 676,134 657,148 664,170 645,157 626,170 633,148 614,134 637,134" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(draw_character(char_type, 200, 345, "proud", "pointing", 1.18))

    elif scene_id == "add_in":
        parts.append(f'<path d="M415 315 H665 Q650 440 540 440 Q430 440 415 315 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M595 140 L675 180 L645 235 L565 195 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M565 195 Q525 235 535 310" fill="none" stroke="{SKY}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(f'<circle cx="485" cy="185" r="36" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append('<line x1="485" y1="166" x2="485" y2="204" stroke="#fff" stroke-width="7" stroke-linecap="round"/>')
        parts.append('<line x1="466" y1="185" x2="504" y2="185" stroke="#fff" stroke-width="7" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "happy", "holding", 1.18))

    elif scene_id == "add_to":
        for i in range(4):
            parts.append(f'<rect x="465" y="{395-i*52}" width="150" height="44" rx="10" fill="{SAGE_LIGHT if i<3 else GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M655 370 L655 195" stroke="{SAGE_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<polygon points="635,215 655,175 675,215" fill="{SAGE_DARK}"/>')
        parts.append(draw_character(char_type, 225, 345, "happy", "pointing", 1.18))

    elif scene_id == "add_up":
        for x, n in [(380, 2), (465, 3), (595, 5)]:
            for k in range(n):
                parts.append(f'<ellipse cx="{x}" cy="{430-k*28}" rx="28" ry="12" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(f'<line x1="518" y1="382" x2="544" y2="382" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<line x1="518" y1="398" x2="544" y2="398" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<circle cx="675" cy="240" r="32" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3"/>')
        parts.append('<polyline points="660,240 672,252 692,226" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 215, 345, "happy", "pointing", 1.18))

    elif scene_id == "cut_down_reduce":
        parts.append(f'<rect x="380" y="155" width="76" height="295" rx="10" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<rect x="560" y="305" width="76" height="145" rx="10" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<line x1="485" y1="265" x2="555" y2="215" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<line x1="485" y1="215" x2="555" y2="265" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<circle cx="475" cy="208" r="14" fill="none" stroke="{INK}" stroke-width="4"/>')
        parts.append(f'<circle cx="475" cy="272" r="14" fill="none" stroke="{INK}" stroke-width="4"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "pointing", 1.18))

    elif scene_id == "follow_rule_base":
        parts.append(f'<rect x="420" y="140" width="270" height="310" rx="18" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="455" y="180" width="200" height="28" rx="8" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="2.5"/>')
        for ry in (228, 260, 292, 324):
            parts.append(f'<rect x="455" y="{ry}" width="180" height="16" rx="6" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<circle cx="628" cy="388" r="38" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append('<polyline points="610,388 623,402 648,374" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<line x1="80" y1="472" x2="720" y2="472" stroke="{SAGE_MID}" stroke-width="6" stroke-dasharray="14 10"/>')
        parts.append(draw_character(char_type, 225, 345, "calm", "pointing", 1.18))

    elif scene_id == "depend_balance":
        parts.append(f'<rect x="450" y="425" width="180" height="24" rx="10" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="540" y1="170" x2="540" y2="425" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<line x1="400" y1="215" x2="680" y2="165" stroke="{GOLD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<circle cx="540" cy="190" r="12" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M380 305 L400 215 L420 305 Z" fill="none" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(f'<path d="M362 305 Q400 330 438 305 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M660 255 L680 165 L700 255 Z" fill="none" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(f'<path d="M642 255 Q680 280 718 255 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="400" cy="296" r="16" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 200, 345, "thinking", "normal", 1.18))

    elif scene_id == "explain_clarify":
        parts.append(f'<line x1="470" y1="455" x2="500" y2="360" stroke="{WOOD_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<line x1="650" y1="455" x2="620" y2="360" stroke="{WOOD_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<rect x="415" y="140" width="285" height="220" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="485" cy="215" r="24" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="515" y1="215" x2="575" y2="215" stroke="{INK}" stroke-width="4"/>')
        parts.append(f'<polygon points="565,205 585,215 565,225" fill="{INK}"/>')
        parts.append(f'<rect x="595" y="191" width="60" height="48" rx="10" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="555" cy="300" r="26" fill="{GOLD}" opacity="0.28"/>')
        parts.append(f'<circle cx="555" cy="296" r="15" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "happy", "pointing", 1.18))

    elif scene_id == "think_twice_caution":
        parts.append(f'<circle cx="430" cy="180" r="56" fill="#ECFDF5" stroke="{SAGE_MID}" stroke-width="3.5"/>')
        parts.append(f'<polyline points="408,182 424,198 455,164" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<circle cx="600" cy="180" r="56" fill="#FFF0ED" stroke="{CORAL}" stroke-width="3.5"/>')
        parts.append(f'<line x1="578" y1="158" x2="622" y2="202" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<line x1="622" y1="158" x2="578" y2="202" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "thinking", "normal", 1.18))

    elif scene_id == "figure_out_solve":
        parts.append(f'<circle cx="540" cy="175" r="42" fill="{GOLD}" opacity="0.32"/>')
        parts.append(f'<circle cx="540" cy="175" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M445 275 H505 V303 A16 16 0 1 1 505 335 V363 H445 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M515 275 H575 V363 H515 V335 A16 16 0 1 0 515 303 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 230, 345, "proud", "hands_up", 1.18))

    elif scene_id == "consider_think":
        parts.append(f'<circle cx="345" cy="255" r="10" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="380" cy="225" r="16" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M430 165 C420 120 475 95 520 118 C555 85 630 105 635 152 C680 162 680 225 630 238 C600 265 510 265 470 242 C415 245 395 190 430 165 Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="515" cy="175" r="24" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="515" cy="175" r="9" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="575" cy="190" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "thinking", "normal", 1.18))

    elif scene_id == "forbid_never":
        parts.append(f'<circle cx="550" cy="245" r="92" fill="#FFF0ED" stroke="{CORAL}" stroke-width="16"/>')
        parts.append(f'<line x1="485" y1="180" x2="615" y2="310" stroke="{CORAL}" stroke-width="16" stroke-linecap="round"/>')
        parts.append(f'<rect x="440" y="380" width="220" height="42" rx="10" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "hands_up", 1.18))

    elif scene_id == "day_after_day":
        parts.append(f'<circle cx="465" cy="200" r="40" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M635 168 A38 38 0 1 0 635 232 A28 32 0 1 1 635 168 Z" fill="{SKY}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M465 270 Q545 315 625 270" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<path d="M625 140 Q545 95 465 140" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "normal", 1.18))

    elif scene_id == "one_after_another":
        for i in range(5):
            bx = 345 + i * 74
            by = 340 - i * 24
            parts.append(f'<rect x="{bx}" y="{by}" width="46" height="{115+i*24}" rx="10" fill="{SAGE_LIGHT if i<4 else GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 195, 345, "calm", "pointing", 1.18))

    elif scene_id == "all_over_again":
        parts.append(f'<rect x="445" y="385" width="60" height="60" rx="10" transform="rotate(-18 475 415)" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="525" y="395" width="60" height="60" rx="10" transform="rotate(14 555 425)" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M445 275 A95 95 0 1 1 615 315" fill="none" stroke="{SAGE_DARK}" stroke-width="12" stroke-linecap="round"/>')
        parts.append(f'<polygon points="418,275 465,245 465,305" fill="{SAGE_DARK}"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "hands_up", 1.18))

    elif scene_id == "back_and_forth":
        parts.append(f'<line x1="540" y1="115" x2="465" y2="275" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<circle cx="465" cy="275" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<line x1="540" y1="115" x2="615" y2="275" stroke="{INK}" stroke-width="4" stroke-dasharray="8 6"/>')
        parts.append(f'<circle cx="615" cy="275" r="24" fill="{GOLD}" opacity="0.4" stroke="{INK}" stroke-width="2.8" stroke-dasharray="6 4"/>')
        parts.append(f'<line x1="415" y1="365" x2="665" y2="365" stroke="{SAGE_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<polygon points="400,365 430,348 430,382" fill="{SAGE_DARK}"/>')
        parts.append(f'<polygon points="680,365 650,348 650,382" fill="{SAGE_DARK}"/>')
        parts.append(draw_character(char_type, 225, 345, "calm", "normal", 1.18))

    elif scene_id == "now_and_again":
        parts.append(f'<rect x="375" y="145" width="245" height="225" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="375" y="145" width="245" height="46" rx="16" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        for r in range(3):
            for c in range(4):
                col = GOLD if (r, c) in [(0, 2), (1, 1), (2, 3)] else SAGE_PALE
                parts.append(f'<circle cx="{416+c*54}" cy="{230+r*46}" r="15" fill="{col}" stroke="{INK}" stroke-width="2.2"/>')
        parts.append(f'<circle cx="670" cy="200" r="46" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="670" y1="200" x2="670" y2="172" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="670" y1="200" x2="692" y2="212" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 200, 345, "calm", "normal", 1.18))

    elif scene_id == "put_off_delay":
        parts.append(f'<rect x="375" y="170" width="145" height="175" rx="14" fill="#fff" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<rect x="550" y="170" width="145" height="175" rx="14" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M460 150 Q540 100 615 150" fill="none" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<polygon points="602,130 630,158 592,162" fill="{CORAL}"/>')
        parts.append(draw_character(char_type, 215, 345, "puzzled", "pointing", 1.18))

    elif scene_id == "wait_delay":
        parts.append(f'<rect x="470" y="155" width="140" height="18" rx="6" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<rect x="470" y="405" width="140" height="18" rx="6" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M485 173 L595 173 L548 288 L595 405 L485 405 L532 288 Z" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="502,402 578,402 540,342" fill="{GOLD}"/>')
        parts.append(draw_character(char_type, 235, 345, "puzzled", "normal", 1.18))

    elif scene_id == "hurry_run":
        for sy in (225, 280, 335):
            parts.append(f'<line x1="90" y1="{sy}" x2="235" y2="{sy}" stroke="{SAGE_MID}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<circle cx="605" cy="210" r="58" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="593" y="138" width="24" height="15" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="605" y1="210" x2="605" y2="173" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="605" y1="210" x2="637" y2="227" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 370, 340, "determined", "running", 1.18))

    elif scene_id == "wake_up_morning":
        parts.append(f'<circle cx="555" cy="265" r="70" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="555" cy="265" r="52" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="500" cy="195" r="22" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="610" cy="195" r="22" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="555" y1="265" x2="555" y2="228" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="555" y1="265" x2="585" y2="275" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 240, 345, "happy", "hands_up", 1.18))

    elif scene_id == "build_castles_air":
        parts.append(f'<path d="M400 225 C380 180 435 155 475 175 C510 140 585 155 595 190 C645 190 655 245 610 255 L420 255 C380 255 370 228 400 225 Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="460" y="135" width="95" height="65" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="450,135 480,90 510,135" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="505,135 535,90 565,135" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 350, "puzzled", "normal", 1.18))

    elif scene_id == "walk_on_air":
        parts.append(f'<path d="M295 415 C280 380 325 360 365 375 C395 348 455 358 465 388 C500 390 505 430 470 435 L315 435 C285 435 280 418 295 415 Z" fill="#fff" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 395, 255, "happy", "hands_up", 1.12))

    elif scene_id == "clear_the_air":
        parts.append(f'<circle cx="400" cy="145" r="46" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M310 185 Q400 145 495 185" fill="none" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 350, "relieved", "waving", 1.08))
        parts.append(draw_character(companion, 575, 350, "happy", "waving", 1.08, flip=True))

    elif scene_id == "on_the_air":
        parts.append(f'<rect x="445" y="190" width="90" height="125" rx="45" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="490" y1="315" x2="490" y2="415" stroke="{INK}" stroke-width="8"/>')
        parts.append(f'<rect x="445" y="415" width="90" height="20" rx="8" fill="{WOOD_DARK}" stroke="{INK}" stroke-width="3"/>')
        for r in (65, 105, 145):
            parts.append(f'<path d="M{555+r*0.2:.1f} {250-r*0.7:.1f} A{r} {r} 0 0 1 {555+r*0.2:.1f} {250+r*0.7:.1f}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "holding", 1.18))

    elif scene_id == "vanish_thin_air":
        parts.append(f'<ellipse cx="550" cy="240" rx="52" ry="60" fill="none" stroke="{SAGE_DARK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<rect x="500" y="308" width="100" height="120" rx="28" fill="none" stroke="{SAGE_DARK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<path d="M475 210 Q540 165 620 205" fill="none" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "in_the_air":
        for bx, by, col in [(450, 175, CORAL), (555, 145, GOLD), (645, 200, SAGE_MID)]:
            parts.append(f'<circle cx="{bx}" cy="{by}" r="36" fill="{col}" stroke="{INK}" stroke-width="3.2"/>')
            parts.append(f'<path d="M{bx} {by+36} Q{bx+12} {by+75} {bx-8} {by+115}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 225, 345, "puzzled", "normal", 1.18))

    elif scene_id == "all_ears":
        for r in (40, 75, 110):
            parts.append(f'<path d="M{530-r*0.3:.1f} {250-r:.1f} A{r} {r} 0 0 0 {530-r*0.3:.1f} {250+r:.1f}" fill="none" stroke="{SAGE_MID}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="560,220 645,175 645,325 560,280" fill="{GOLD}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 250, 345, "listening", "leaning", 1.18))

    elif scene_id == "all_fours":
        parts.append(f'<circle cx="560" cy="395" r="36" fill="{GOLD}" opacity="0.35"/>')
        parts.append(f'<polygon points="465,335 555,375 555,415 465,355" fill="{GOLD}" opacity="0.3"/>')
        parts.append(draw_character(char_type, 270, 365, "thinking", "leaning", 1.12))

    elif scene_id == "make_up_reconcile":
        parts.append(f'<path d="M400 175 C382 142 338 152 346 184 C355 208 400 232 400 232 C400 232 445 208 454 184 C462 152 418 142 400 175 Z" fill="{CORAL}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 225, 350, "relieved", "waving", 1.08))
        parts.append(draw_character(companion, 575, 350, "happy", "waving", 1.08, flip=True))

    elif scene_id == "match_agree":
        parts.append(f'<path d="M335 130 H395 V158 A16 16 0 1 1 395 190 V218 H335 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M405 130 H465 V218 H405 V190 A16 16 0 1 0 405 158 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "waving", 1.10))
        parts.append(draw_character(companion, 565, 345, "happy", "waving", 1.10, flip=True))

    elif scene_id == "get_along_friends":
        parts.append(f'<circle cx="400" cy="185" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(draw_character(char_type, 250, 345, "happy", "waving", 1.08))
        parts.append(draw_character(companion, 540, 345, "happy", "waving", 1.08, flip=True))

    elif scene_id == "conflict_anger":
        parts.append(f'<path d="M340 165 C325 130 365 105 400 122 C430 98 485 118 475 155 C495 168 480 198 450 195 L355 195 C325 195 320 168 340 165 Z" fill="#C7D3CA" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polyline points="405,205 385,245 412,245 390,290" fill="none" stroke="{CORAL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 220, 350, "frustrated", "arms_crossed", 1.08))
        parts.append(draw_character(companion, 580, 350, "frustrated", "arms_crossed", 1.08, flip=True))

    elif scene_id == "tell_off_scold":
        parts.append(draw_character(char_type, 225, 345, "frustrated", "pointing", 1.12))
        parts.append(draw_character(companion, 565, 365, "sad", "normal", 1.02, flip=True))

    elif scene_id == "for_sake_help":
        parts.append(f'<path d="M270 190 Q400 85 530 190 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="400" y1="190" x2="400" y2="315" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
        parts.append(f'<path d="M400 118 C392 104 374 108 378 122 C382 132 400 142 400 142 C400 142 418 132 422 122 C426 108 408 104 400 118 Z" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 315, 350, "relieved", "holding", 1.06))
        parts.append(draw_character(companion, 485, 360, "happy", "normal", 0.94, flip=True))

    elif scene_id == "look_after_care":
        parts.append(f'<rect x="435" y="340" width="230" height="24" rx="8" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M485 305 H595 Q585 340 540 340 Q495 340 485 305 Z" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M518 282 Q524 265 518 250" fill="none" stroke="{SAGE_DARK}" stroke-width="3.5" stroke-linecap="round"/>')
        parts.append(f'<path d="M552 282 Q558 265 552 250" fill="none" stroke="{SAGE_DARK}" stroke-width="3.5" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 235, 345, "relieved", "holding", 1.15))

    elif scene_id == "cheer_up_comfort":
        parts.append(f'<circle cx="400" cy="215" r="34" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="400" cy="215" r="14" fill="{WOOD_DARK}"/>')
        parts.append(draw_character(char_type, 225, 345, "happy", "holding", 1.08))
        parts.append(draw_character(companion, 575, 355, "relieved", "normal", 1.05, flip=True))

    elif scene_id == "eat_out_dine":
        parts.append(f'<rect x="310" y="345" width="180" height="20" rx="8" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="400" y1="365" x2="400" y2="455" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<ellipse cx="400" cy="336" rx="34" ry="12" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 215, 345, "happy", "holding", 1.06))
        parts.append(draw_character(companion, 585, 345, "happy", "holding", 1.06, flip=True))

    elif scene_id == "give_share":
        parts.append(f'<rect x="345" y="295" width="110" height="90" rx="12" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="388" y="295" width="24" height="90" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="345" y="328" width="110" height="22" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 200, 345, "happy", "waving", 1.08))
        parts.append(draw_character(companion, 600, 345, "happy", "hands_up", 1.08, flip=True))

    elif scene_id == "alone_solo":
        parts.append(f'<polygon points="485,375 635,375 610,415 510,415" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polygon points="560,245 560,368 620,368" fill="#FFFDF8" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 250, 355, "calm", "normal", 1.12))

    elif scene_id == "stand_out_unique":
        for ox, oy, col in [(365, 290, "#C7D3CA"), (435, 290, "#C7D3CA"), (585, 290, "#C7D3CA"), (655, 290, "#C7D3CA")]:
            parts.append(f'<path d="M{ox-34} {oy} Q{ox} {oy-42} {ox+34} {oy} Z" fill="{col}" stroke="{INK}" stroke-width="2.8"/>')
            parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+70}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M460 225 Q510 155 560 225 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="510" y1="225" x2="510" y2="365" stroke="{INK}" stroke-width="4.5"/>')
        parts.append(draw_character(char_type, 215, 345, "proud", "pointing", 1.18))

    elif scene_id == "take_after_resemble":
        parts.append(draw_character(char_type, 260, 345, "happy", "normal", 1.15))
        parts.append(draw_character(char_type, 535, 385, "happy", "normal", 0.78, flip=True))

    elif scene_id == "show_off_boast":
        parts.append(f'<rect x="335" y="395" width="150" height="65" rx="12" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M385 150 H435 L425 195 Q410 212 395 195 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 410, 290, "proud", "hands_up", 1.05))
        parts.append(draw_character(companion, 610, 360, "puzzled", "normal", 0.98, flip=True))

    elif scene_id == "speak_up_loud":
        parts.append(f'<polygon points="415,230 525,175 525,325 415,270" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        for r in (45, 85, 125):
            parts.append(f'<path d="M{540+r*0.3:.1f} {250-r*0.8:.1f} A{r} {r} 0 0 1 {540+r*0.3:.1f} {250+r*0.8:.1f}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 240, 345, "determined", "holding", 1.18))

    elif scene_id == "broadcast_spread":
        for r in (50, 90, 130):
            parts.append(f'<path d="M{530+r*0.4:.1f} {250-r*0.8:.1f} A{r} {r} 0 0 1 {530+r*0.4:.1f} {250+r*0.8:.1f}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="415,230 515,180 515,320 415,270" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "holding", 1.18))

    elif scene_id == "role_serve":
        parts.append(f'<rect x="445" y="290" width="210" height="175" rx="12" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="430" y="270" width="240" height="28" rx="8" fill="{WOOD_DARK}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="550" cy="365" r="34" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 240, 345, "proud", "normal", 1.18))

    elif scene_id == "action_execute":
        parts.append(f'<circle cx="485" cy="230" r="56" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5" stroke-dasharray="16 10"/>')
        parts.append(f'<circle cx="485" cy="230" r="24" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="595" cy="300" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="3.5" stroke-dasharray="12 8"/>')
        parts.append(f'<rect x="440" y="365" width="220" height="90" rx="14" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append('<polyline points="480,410 500,430 540,390" fill="none" stroke="#2B6E4B" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 220, 345, "determined", "pointing", 1.18))

    elif scene_id == "misbehave_malfunction":
        parts.append(f'<rect x="445" y="255" width="200" height="160" rx="18" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="505" cy="315" r="22" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="580" cy="345" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="515" cy="175" r="26" fill="#E3EAE5" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="565" cy="145" r="32" fill="#E3EAE5" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 220, 345, "frustrated", "hands_up", 1.18))

    elif scene_id == "pretend_mask":
        parts.append(f'<ellipse cx="525" cy="255" rx="68" ry="82" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M488 238 Q500 225 512 238" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<path d="M538 238 Q550 225 562 238" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<path d="M495 275 Q525 305 555 275" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>')
        parts.append(f'<line x1="525" y1="337" x2="525" y2="450" stroke="{WOOD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 275, 345, "sneaky", "holding", 1.18))

    elif scene_id in ("write_down_note", "fill_in_form", "hand_in_submit"):
        parts.append(f'<rect x="430" y="155" width="230" height="295" rx="18" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="495" y="138" width="100" height="30" rx="8" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        for ly in (225, 275, 325, 375):
            parts.append(f'<rect x="462" y="{ly}" width="22" height="22" rx="5" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="2.5"/>')
            parts.append(f'<line x1="502" y1="{ly+11}" x2="628" y2="{ly+11}" stroke="{SAGE_LIGHT}" stroke-width="8" stroke-linecap="round"/>')
            parts.append(f'<polyline points="466,{ly+11} 472,{ly+17} 482,{ly+5}" fill="none" stroke="{SAGE_DARK}" stroke-width="3.5" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "calm", "pointing", 1.18))

    elif scene_id == "sort_out_organize":
        parts.append(f'<path d="M365 265 Q410 215 435 265 Q455 315 395 305 Q350 285 385 245" fill="none" stroke="{CORAL}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<line x1="465" y1="275" x2="520" y2="275" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="510,262 535,275 510,288" fill="{INK}"/>')
        for sy, col in [(200, SAGE_MID), (260, GOLD), (320, SKY)]:
            parts.append(f'<rect x="555" y="{sy}" width="130" height="44" rx="10" fill="{col}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 215, 345, "relieved", "pointing", 1.18))

    elif scene_id == "clean_clear":
        parts.append(f'<circle cx="575" cy="175" r="56" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="425" y1="295" x2="555" y2="425" stroke="{WOOD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<polygon points="535,405 575,380 610,450 550,463" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 225, 345, "relieved", "waving", 1.18))

    elif scene_id == "set_up_build":
        parts.append(f'<polygon points="405,445 545,205 685,445" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="505,445 545,325 585,445" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "proud", "pointing", 1.18))

    elif scene_id == "shut_down_close":
        parts.append(f'<rect x="435" y="175" width="230" height="270" rx="12" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.5"/>')
        for sy in range(215, 425, 35):
            parts.append(f'<line x1="435" y1="{sy}" x2="665" y2="{sy}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="550" cy="310" r="34" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 235, 345, "calm", "pointing", 1.18))

    elif scene_id == "run_out_empty":
        parts.append(f'<circle cx="550" cy="285" r="90" fill="#fff" stroke="{INK}" stroke-width="4"/>')
        parts.append(f'<path d="M475 285 A75 75 0 0 1 625 285" fill="none" stroke="{SAGE_LIGHT}" stroke-width="18"/>')
        parts.append(f'<path d="M475 285 A75 75 0 0 1 505 225" fill="none" stroke="{CORAL}" stroke-width="18"/>')
        parts.append(f'<line x1="550" y1="285" x2="495" y2="250" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<circle cx="550" cy="285" r="10" fill="{INK}"/>')
        parts.append(draw_character(char_type, 225, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "throw_discard":
        parts.append(f'<polygon points="505,280 615,280 595,450 525,450" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M310 250 Q445 110 555 245" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<circle cx="485" cy="185" r="22" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "pointing", 1.18))

    elif scene_id == "put_on_wear":
        parts.append(f'<rect x="445" y="135" width="190" height="310" rx="95" fill="#EBF6FC" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<path d="M495 240 L540 220 L585 240 L595 360 L485 360 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "normal", 1.18))

    elif scene_id == "take_off_flight":
        parts.append(f'<path d="M425 275 L645 170 L600 265 L635 300 L565 285 L525 325 L520 275 Z" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<line x1="355" y1="320" x2="435" y2="285" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 215, 355, "proud", "pointing", 1.15))

    elif scene_id in ("check_in_hotel", "pick_up_lift"):
        parts.append(f'<rect x="440" y="295" width="220" height="150" rx="12" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M510 295 A40 40 0 0 1 590 295 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<rect x="345" y="345" width="76" height="98" rx="10" fill="{CORAL}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 215, 345, "happy", "holding", 1.15))

    elif scene_id in ("set_off_depart", "escape_leave"):
        parts.append(f'<rect x="470" y="135" width="175" height="310" rx="10" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="470,135 555,165 555,415 470,445" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="360" y="375" width="76" height="58" rx="10" fill="{CORAL}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "running", 1.15))

    elif scene_id == "arrive_return":
        parts.append(f'<rect x="445" y="215" width="230" height="230" rx="12" fill="#FFF7EB" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="425,215 560,120 695,215" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="525" y="315" width="70" height="130" rx="35" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 245, 345, "happy", "waving", 1.18))

    elif scene_id == "break_into_enter":
        parts.append(f'<rect x="455" y="170" width="180" height="200" rx="12" fill="#2A4A38" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="510,270 545,210 580,270 545,320" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 235, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "put_out_fire":
        parts.append(f'<path d="M510 445 C475 385 520 320 555 280 C575 330 620 385 595 445 Z" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M530 445 C515 405 540 360 555 335 C568 365 588 405 575 445 Z" fill="{GOLD}"/>')
        parts.append(f'<path d="M310 315 Q425 225 540 320" fill="none" stroke="{SKY}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "pointing", 1.18))

    elif scene_id == "hang_up_phone":
        parts.append(f'<rect x="465" y="305" width="170" height="110" rx="18" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M445 270 Q550 225 655 270 L645 305 L605 305 L595 280 H505 L495 305 L455 305 Z" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 235, 345, "calm", "holding", 1.18))

    elif scene_id == "take_over_control":
        parts.append(f'<circle cx="400" cy="245" r="56" fill="none" stroke="{WOOD_DARK}" stroke-width="14"/>')
        for ang in (0, 60, 120, 180, 240, 300):
            parts.append(f'<line x1="400" y1="245" x2="400" y2="175" transform="rotate({ang} 400 245)" stroke="{WOOD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 220, 350, "determined", "holding", 1.08))
        parts.append(draw_character(companion, 580, 350, "calm", "waving", 1.05, flip=True))

    elif scene_id == "work_out_exercise":
        parts.append(f'<line x1="465" y1="275" x2="645" y2="275" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<rect x="445" y="240" width="28" height="70" rx="8" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="637" y="240" width="28" height="70" rx="8" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 240, 345, "proud", "hands_up", 1.18))

    elif scene_id in ("burn_out_tired", "let_down_disappoint", "give_up_surrender"):
        parts.append(f'<rect x="425" y="190" width="210" height="90" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="635" y="216" width="16" height="38" rx="4" fill="{INK}"/>')
        parts.append(f'<rect x="442" y="207" width="42" height="56" rx="8" fill="{CORAL}"/>')
        parts.append(f'<path d="M540 460 Q540 365 595 360" fill="none" stroke="{SAGE_DARK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<circle cx="605" cy="368" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 230, 355, "sad", "normal", 1.15))

    elif scene_id == "overcome_climb":
        parts.append(f'<circle cx="620" cy="155" r="46" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M290 475 L465 305 L690 475 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="465,305 465,245 510,265 465,285" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "hands_up", 1.18))

    elif scene_id == "win_success":
        parts.append(f'<rect x="465" y="340" width="160" height="120" rx="14" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M495 170 H595 L575 265 Q545 290 515 265 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="532" y="275" width="26" height="45" fill="{GOLD_DARK}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="505" y="318" width="80" height="22" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 235, 345, "proud", "hands_up", 1.18))

    elif scene_id in ("look_up_search", "work_study"):
        parts.append(f'<rect x="375" y="340" width="320" height="24" rx="8" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="400" y1="364" x2="400" y2="465" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<line x1="670" y1="364" x2="670" y2="465" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<path d="M430 338 L495 322 L560 338 L560 285 L495 270 L430 285 Z" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="635" y1="340" x2="635" y2="230" stroke="{INK}" stroke-width="6"/>')
        parts.append(f'<polygon points="595,230 665,230 645,190 615,190" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "normal", 1.18))

    elif scene_id in ("look_forward_eager", "search_discover"):
        parts.append(f'<circle cx="535" cy="245" r="68" fill="#EBF8FF" stroke="{INK}" stroke-width="8"/>')
        parts.append(f'<line x1="585" y1="295" x2="655" y2="365" stroke="{WOOD_DARK}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(f'<polygon points="535,205 562,240 535,280 508,240" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 240, 345, emotion, "leaning", 1.18))

    elif scene_id == "protect_guard":
        parts.append(f'<path d="M460 155 L630 155 L630 285 C630 375 545 430 545 430 C545 430 460 375 460 285 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="4"/>')
        parts.append(f'<path d="M485 180 L605 180 L605 280 C605 348 545 392 545 392 C545 392 485 348 485 280 Z" fill="{SAGE_LIGHT}"/>')
        parts.append('<polyline points="518,280 538,302 578,255" fill="none" stroke="#233D2D" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 230, 345, "calm", "holding", 1.18))

    elif scene_id == "danger_warning":
        parts.append(f'<polygon points="550,150 660,340 440,340" fill="{GOLD}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        parts.append(f'<line x1="550" y1="215" x2="550" y2="278" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<circle cx="550" cy="306" r="7" fill="{INK}"/>')
        parts.append(draw_character(char_type, 225, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "connect_bridge":
        parts.append(f'<path d="M295 415 Q495 260 695 415" fill="none" stroke="{WOOD}" stroke-width="26" stroke-linecap="round"/>')
        parts.append(f'<path d="M295 415 Q495 260 695 415" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 210, 340, "happy", "waving", 1.15))

    elif scene_id == "choice_crossroads":
        parts.append(f'<line x1="540" y1="150" x2="540" y2="465" stroke="{WOOD_DARK}" stroke-width="12" stroke-linecap="round"/>')
        parts.append(f'<polygon points="405,190 540,190 540,235 405,235 380,212" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polygon points="540,255 675,255 700,278 675,300 540,300" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 230, 345, "puzzled", "normal", 1.18))

    elif scene_id in ("pay_back_return", "money_cost"):
        parts.append(f'<ellipse cx="555" cy="340" rx="85" ry="62" fill="#F4B6B2" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="640" cy="335" r="18" fill="#F4B6B2" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="530" y="274" width="42" height="8" rx="4" fill="{INK}"/>')
        for cy in (415, 392, 369):
            parts.append(f'<ellipse cx="425" cy="{cy}" rx="28" ry="11" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(draw_character(char_type, 220, 345, emotion, "holding", 1.18))

    elif scene_id == "vote_choose_group":
        parts.append(f'<rect x="440" y="275" width="210" height="175" rx="16" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="485" y="295" width="120" height="14" rx="6" fill="{INK}"/>')
        parts.append(f'<rect x="500" y="165" width="90" height="125" rx="10" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append('<polyline points="525,220 542,238 572,202" fill="none" stroke="#2B6E4B" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 230, 345, "determined", "holding", 1.18))

    elif scene_id == "memory_recall":
        parts.append(f'<rect x="405" y="195" width="280" height="200" rx="16" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="425" y="215" width="110" height="160" rx="8" fill="#FFFDF8" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="555" y="215" width="110" height="160" rx="8" fill="#FFFDF8" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="480" cy="275" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<polygon points="570,335 610,275 650,335" fill="{SAGE_MID}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 225, 345, "relieved", "holding", 1.18))

    elif scene_id == "transform_turn":
        parts.append(f'<ellipse cx="420" cy="330" rx="28" ry="38" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M465 300 Q525 230 585 275" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<polygon points="575,245 602,282 558,288" fill="{SAGE_DARK}"/>')
        parts.append(f'<circle cx="635" cy="245" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="635" cy="245" r="18" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 215, 345, "surprised", "pointing", 1.18))

    elif scene_id == "focus_target":
        parts.append(f'<circle cx="555" cy="275" r="105" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="555" cy="275" r="70" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="555" cy="275" r="35" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="405" y1="220" x2="555" y2="275" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="542,262 562,277 536,282" fill="{INK}"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "pointing", 1.18))

    elif scene_id == "secret_quiet":
        parts.append(f'<path d="M495 250 V210 A50 50 0 0 1 595 210 V250" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(f'<rect x="465" y="245" width="160" height="145" rx="20" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="545" cy="308" r="16" fill="{INK}"/>')
        parts.append(f'<polygon points="537,315 553,315 558,350 532,350" fill="{INK}"/>')
        parts.append(draw_character(char_type, 230, 345, "sneaky", "normal", 1.18))

    else:  # alive_energy
        for fx, fy, col in [(450, 410, CORAL), (550, 390, GOLD), (640, 420, SKY)]:
            parts.append(f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="475" stroke="{SAGE_DARK}" stroke-width="5"/>')
            parts.append(f'<circle cx="{fx}" cy="{fy}" r="20" fill="{col}" stroke="{INK}" stroke-width="3"/>')
            parts.append(f'<circle cx="{fx}" cy="{fy}" r="7" fill="#fff"/>')
        parts.append(f'<ellipse cx="525" cy="190" rx="18" ry="12" transform="rotate(-25 525 190)" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<ellipse cx="555" cy="190" rx="18" ry="12" transform="rotate(25 555 190)" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 235, 340, "happy", "hands_up", 1.18))

    return "".join(parts)


def render_vector_scene(record: Dict) -> Tuple[str, str, str]:
    """Build a complete self-contained 800x600 SVG illustration for one phrasal verb."""
    num = int(record["num"])
    char_type = CHARACTERS[(num - 1) % len(CHARACTERS)]
    scene_id, env_type, emotion, pose = classify_scene(record)

    bg = draw_environment(env_type, num)
    fg = draw_scene_props(scene_id, char_type, emotion, pose, num)
    accent = draw_example_accent(record, scene_id)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" '
        'width="800" height="600">'
        + bg
        + fg
        + accent
        + "</svg>"
    )
    return svg, scene_id, env_type


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate detailed meaning-matched flat-vector SVG scenes for phrasal verbs."
    )
    parser.add_argument("--overwrite", action="store_true", help="Regenerate existing _scene.svg files")
    args = parser.parse_args()

    os.makedirs(STANDALONE_IMG_DIR, exist_ok=True)
    records = load_phrasal_verbs()

    generated = 0
    skipped_png = 0
    scene_counts: Counter = Counter()

    for rec in records:
        item_id = rec["id"]
        png_path = os.path.join(STANDALONE_IMG_DIR, f"{item_id}.png")
        if os.path.exists(png_path):
            skipped_png += 1
            continue

        scene_path = os.path.join(STANDALONE_IMG_DIR, f"{item_id}_scene.svg")
        svg, scene_id, _ = render_vector_scene(rec)
        scene_counts[scene_id] += 1
        if os.path.exists(scene_path) and not args.overwrite:
            continue

        with open(scene_path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        generated += 1

    print(
        f"Generated {generated} detailed vector scenes (skipped {skipped_png} existing PNGs). "
        f"Distinct scenes used: {len(scene_counts)}"
    )
    print("Top 10 scenes:", scene_counts.most_common(10))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
