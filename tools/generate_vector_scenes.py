"""Generate custom flat-vector comic SVG illustrations for phrasal verbs.

Creates self-contained 800x600 SVG scenes (images/phrasal-verbs/<id>_scene.svg)
for every phrasal verb without an existing custom PNG (#22-#1010), matching the
sage-green, warm-cream, charcoal-ink textbook aesthetic of #1-#21 with:
  - 16 alternating human & animal characters
  - Parameterized facial expressions & dynamic poses
  - 48 meaning-matched visual scenes & props (zero embedded <text> elements)
"""

import argparse
from collections import Counter
import os
import re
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

# Weighted keyword rules: (scene_id, english_terms, chinese_terms, emotion, pose)
SCENE_RULES: List[Tuple[str, Tuple[str, ...], Tuple[str, ...], str, str]] = [
    (
        "exceed_above",
        ("exceed", "surpass", "above", "beyond", "superior", "top", "peak", "excel", "outdo", "unlimited", "vast", "extreme", "huge", "tower", "giant", "extra"),
        ("高於", "超過", "超越", "高一等", "遠高", "領先", "勝過", "極度", "無限", "大量", "巨大", "非凡"),
        "proud",
        "pointing",
    ),
    (
        "follow_rule_base",
        ("obey", "comply", "abide", "based on", "according to", "guideline", "rule", "law", "regulation", "standard", "follow", "provided that", "condition", "as long as", "strict"),
        ("依照", "根據", "遵守", "按", "遵循", "規定", "法則", "基準", "只要", "條件", "規則", "嚴格"),
        "calm",
        "pointing",
    ),
    (
        "depend_balance",
        ("depend", "rely", "hinge", "whether", "balance", "compensate", "make up for", "offset", "equal", "fair", "even", "similar", "alike", "slightly", "a bit", "almost", "nearly"),
        ("依靠", "取決", "依賴", "平衡", "彌補", "補償", "抵消", "看情況", "幾乎", "差一點", "一點", "相似", "相等", "公平"),
        "thinking",
        "normal",
    ),
    (
        "match_agree",
        ("match", "correspond", "agree", "accord", "harmonize", "suit", "fit", "consent", "settle", "reconcile", "compatible", "coexist", "together", "along with", "company", "companion", "friend", "cherish", "beloved", "persuade", "convince"),
        ("符合", "一致", "同意", "協定", "相合", "適合", "配合", "贊成", "和解", "相處", "一起", "陪伴", "朋友", "珍愛", "說服", "融洽"),
        "happy",
        "waving",
    ),
    (
        "explain_clarify",
        ("explain", "clarify", "account for", "illustrate", "define", "interpret", "spell out", "make clear", "mean", "signify", "know", "answer", "understand", "sense", "essentials", "point", "gist"),
        ("說明", "解釋", "闡明", "意味", "代表", "講清楚", "知道", "了解", "明白", "本質", "要點", "答案"),
        "happy",
        "pointing",
    ),
    (
        "consider_think",
        ("consider", "think", "ponder", "reflect", "contemplate", "regard", "view", "judge", "evaluate", "bear in mind", "deliberate", "doubt", "uncertain", "opinion", "mind", "suppose", "assume"),
        ("考慮", "重視", "思考", "仔細想", "認為", "體諒", "顧及", "懷疑", "不確定", "意見", "以為", "假設"),
        "thinking",
        "normal",
    ),
    (
        "forbid_never",
        ("never", "forbid", "prohibit", "ban", "refuse", "reject", "turn down", "veto", "deny", "no way", "not at all", "rule out", "in the least", "slightest", "avoid", "prevent", "refrain", "bar"),
        ("絕不", "禁止", "拒絕", "不准", "不許", "否定", "排除", "絕非", "根本", "絲毫", "避免", "阻止", "不顧"),
        "determined",
        "hands_up",
    ),
    (
        "for_sake_help",
        ("aid", "help", "assist", "support", "favor", "sake", "behalf", "rescue", "lend a hand", "back up", "stand by", "vouch", "responsible", "care for", "kind", "mercy"),
        ("幫助", "協助", "援助", "支持", "為了", "依靠", "借助", "拯救", "負責", "擔保", "照顧", "好心"),
        "relieved",
        "waving",
    ),
    (
        "role_serve",
        ("serve as", "act as", "function as", "work as", "stand in", "represent", "duty", "charge", "office", "post", "role", "position", "status", "authority", "command", "lead"),
        ("擔任", "充當", "作為", "代表", "代理", "職責", "職務", "角色", "地位", "領導", "指揮"),
        "proud",
        "normal",
    ),
    (
        "action_execute",
        ("carry out", "execute", "implement", "put into", "perform", "conduct", "enforce", "fulfill", "accomplish", "do", "finish", "complete", "handle", "operate", "apply", "practice"),
        ("付諸行動", "執行", "實行", "完成", "履行", "進行", "辦理", "操作", "實施", "動手"),
        "determined",
        "pointing",
    ),
    (
        "misbehave_malfunction",
        ("misbehave", "malfunction", "break down", "jam", "fail to work", "out of order", "naughty", "mess up", "go wrong", "trouble", "spoil", "ruin", "deteriorate", "worse", "rough patch"),
        ("調皮", "運作不正常", "故障", "壞掉", "失靈", "搗蛋", "出錯", "糟糕", "惡化", "倒楣", "毀壞"),
        "frustrated",
        "hands_up",
    ),
    (
        "pretend_mask",
        ("pretend", "feign", "fake", "disguise", "act", "bluff", "pose as", "make believe", "airs", "mock", "deceive", "trick", "cheat", "fool"),
        ("裝腔作勢", "裝模作樣", "假裝", "偽裝", "擺架子", "裝作", "欺騙", "愚弄", "花招"),
        "sneaky",
        "holding",
    ),
    (
        "add_combine",
        ("include", "add in", "combine", "mix", "blend", "append", "attach", "unite", "merge", "join", "plus", "besides", "in addition", "as well", "along", "also", "moreover", "extra"),
        ("加入", "注入", "合併", "混合", "加上", "包含", "聯合", "附帶", "除了", "而且", "也", "另外"),
        "happy",
        "holding",
    ),
    (
        "increase_grow",
        ("increase", "grow", "rise", "expand", "boost", "multiply", "swell", "soar", "escalate", "build up", "develop", "gradually", "bit by bit", "mount", "pile"),
        ("增加", "成長", "上升", "擴大", "提高", "增長", "累積", "漸漸", "一點一點", "發展"),
        "proud",
        "hands_up",
    ),
    (
        "calculate_sum",
        ("sum", "amount to", "total", "count", "calculate", "add up", "figure out", "compute", "number", "altogether", "on the whole", "in all", "whole", "score"),
        ("加起來", "總計", "共計", "計算", "總數", "合計", "總共", "總而言之", "全部", "一共"),
        "happy",
        "pointing",
    ),
    (
        "repeat_daily",
        ("daily", "anew", "again", "repeat", "routine", "cycle", "over and over", "reiterate", "refresh", "all the time", "always", "forever", "back and forth", "to and fro", "constant"),
        ("日復一日", "重新", "再一遍", "反覆", "重複", "每天", "循環", "一直", "來回", "永遠", "始終"),
        "determined",
        "normal",
    ),
    (
        "sequence_chain",
        ("successively", "sequence", "order", "chain", "row", "line", "series", "one after", "turn", "step by step", "next", "after", "following", "then"),
        ("接連", "陸續", "連續", "依序", "一個接一個", "排隊", "接下來", "其次", "順序"),
        "calm",
        "pointing",
    ),
    (
        "occasionally_time",
        ("occasionally", "sometimes", "now and then", "once in", "interval", "periodic", "schedule", "punctual", "in time", "on time", "suddenly", "at once", "moment", "starting from", "since", "until", "sooner", "later"),
        ("不時", "偶爾", "有時", "準時", "及時", "定期", "突然", "立刻", "從～時起", "時間", "遲早", "不久"),
        "calm",
        "normal",
    ),
    (
        "age_growth",
        ("age", "adulthood", "mature", "generation", "young", "youth", "old", "elder", "childhood", "grow up", "bring up", "born", "family", "child", "boy", "girl", "person", "body", "skinny"),
        ("成年", "年齡", "未成年", "超齡", "世代", "長大", "撫養", "青春", "出生", "家人", "孩子", "人"),
        "happy",
        "normal",
    ),
    (
        "daydream_cloud",
        ("castle", "fantasy", "dream", "illusion", "unreal", "imagine", "wishful", "daydream", "thin air", "mirage", "hope", "wish", "air", "sky", "cloud"),
        ("空想", "幻想", "夢想", "白日夢", "虛幻", "不切實際", "希望", "期待"),
        "puzzled",
        "normal",
    ),
    (
        "joy_celebrate",
        ("happy", "joy", "delight", "elated", "cheer", "celebrate", "thrill", "glad", "excited", "laugh", "smile", "merry", "great time", "fun", "enjoy", "pleasure", "amuse", "play"),
        ("欣喜", "快樂", "高興", "慶祝", "興奮", "開心", "歡呼", "洋溢", "痛快", "玩", "享受", "愉快", "笑"),
        "happy",
        "hands_up",
    ),
    (
        "listen_attention",
        ("listen", "attentive", "hear", "ears", "pay attention", "notice", "heed", "eavesdrop", "tune in", "sound", "voice", "loud", "quietly"),
        ("傾聽", "全神貫注", "洗耳恭聽", "注意聽", "留心", "聽", "聲音", "聽說"),
        "listening",
        "leaning",
    ),
    (
        "vanish_disappear",
        ("vanish", "disappear", "fade", "evaporate", "melt away", "wipe out", "erase", "gone", "missing", "absent", "empty", "lack", "short", "solitary", "alone", "solo", "lose"),
        ("消失", "不見", "消逝", "無影無蹤", "抹去", "缺席", "獨自", "缺乏", "空", "失去", "不見了"),
        "surprised",
        "hands_up",
    ),
    (
        "broadcast_spread",
        ("broadcast", "spread", "rumor", "news", "announce", "publish", "circulate", "public", "word", "declare", "speak out", "talk", "say", "tell", "mention", "rumour", "expose", "impress"),
        ("播音", "放送", "傳開", "宣布", "公開", "消息", "廣播", "發表", "談論", "提及", "揭露", "說", "告知"),
        "happy",
        "holding",
    ),
    (
        "clean_clear",
        ("clear", "clean", "tidy", "sweep", "wash", "clarify", "resolve", "settle", "free of", "brighten", "dry", "pure", "neat", "calm", "peace"),
        ("清除", "消除", "打掃", "清理", "整理", "弄清", "消散", "乾", "整潔", "平靜", "和平"),
        "relieved",
        "waving",
    ),
    (
        "alive_energy",
        ("alive", "lively", "vibrant", "active", "vigorous", "energetic", "bloom", "thrive", "teem", "full of", "healthy", "ignite", "fire", "burn", "light", "bright", "hot", "warm"),
        ("充滿", "活躍", "生氣勃勃", "健在", "精力", "蓬勃", "富於", "點燃", "火", "明亮", "熱情", "溫暖"),
        "happy",
        "hands_up",
    ),
    (
        "wait_delay",
        ("wait", "delay", "postpone", "put off", "hold on", "hang on", "pause", "linger", "patient", "stand by", "stay", "remain", "rest", "loaf", "idle", "slow"),
        ("等待", "等候", "延後", "推遲", "拖延", "暫停", "稍等", "停留", "保持", "偷懶", "閒逛", "慢"),
        "puzzled",
        "normal",
    ),
    (
        "hurry_run",
        ("hurry", "rush", "speed", "quick", "fast", "dash", "chase", "sprint", "catch up", "keep up", "race", "run", "walk", "step", "move", "go", "pace"),
        ("趕緊", "急忙", "追趕", "趕上", "加速", "衝", "奔跑", "走", "快", "趕", "行動"),
        "determined",
        "running",
    ),
    (
        "search_discover",
        ("search", "look for", "seek", "find", "discover", "detect", "inspect", "check", "examine", "investigate", "look into", "spot", "distinguish", "tell apart", "identify", "see", "watch", "observe"),
        ("尋找", "搜尋", "發現", "調查", "檢查", "探究", "察覺", "分辨", "辨別", "看", "觀察", "找"),
        "thinking",
        "leaning",
    ),
    (
        "escape_leave",
        ("escape", "flee", "leave", "depart", "set out", "set off", "get away", "run away", "exit", "abandon", "quit", "give up", "loose", "distance", "far", "away", "part", "separate", "split", "dismantle"),
        ("逃脫", "逃跑", "離開", "出發", "啟程", "放棄", "退出", "拋棄", "距離", "遠", "分開", "拆開", "未被逮捕"),
        "determined",
        "running",
    ),
    (
        "arrive_return",
        ("arrive", "reach", "return", "come back", "home", "welcome", "show up", "turn up", "drop by", "visit", "call on", "come", "enter", "get to", "bring"),
        ("到達", "抵達", "回來", "返回", "拜訪", "露面", "出現", "歡迎", "來", "進入", "帶"),
        "happy",
        "waving",
    ),
    (
        "money_cost",
        ("money", "pay", "cost", "spend", "save", "afford", "debt", "bank", "cash", "price", "value", "worth", "fund", "expense", "buy", "sell", "rich", "poor", "wealth", "profit"),
        ("錢", "花費", "支付", "節省", "存錢", "負債", "價格", "價值", "費用", "買", "賣", "富", "窮", "利潤"),
        "thinking",
        "holding",
    ),
    (
        "work_study",
        ("work", "study", "write", "read", "note", "book", "learn", "prepare", "practice", "homework", "review", "brush up", "school", "office", "paper", "write", "pen", "make", "craft"),
        ("工作", "學習", "讀書", "寫", "筆記", "準備", "練習", "複習", "學校", "辦公室", "書", "文章"),
        "determined",
        "normal",
    ),
    (
        "conflict_anger",
        ("argue", "quarrel", "fight", "angry", "mad", "conflict", "clash", "fall out", "hostile", "against", "blame", "scold", "criticize", "discord", "ill will", "confront", "repel", "beat", "bruise", "strike", "interrupt", "hit", "attack", "enemy", "hate", "annoy"),
        ("爭吵", "吵架", "生氣", "反對", "衝突", "責備", "罵", "對立", "翻臉", "不和", "恩怨", "打", "擊退", "對抗", "打斷", "討厭", "惱怒"),
        "frustrated",
        "arms_crossed",
    ),
    (
        "danger_warning",
        ("danger", "warn", "beware", "watch out", "look out", "caution", "careful", "risk", "hazard", "accident", "alert", "crash", "armed", "threat", "fear", "panic", "crisis", "emergency"),
        ("危險", "小心", "警告", "注意", "提防", "風險", "意外", "碰撞", "武裝", "威脅", "害怕", "緊急"),
        "surprised",
        "hands_up",
    ),
    (
        "protect_guard",
        ("protect", "guard", "defend", "shield", "safe", "shelter", "preserve", "watch over", "look after", "take care", "cover", "shelter", "keep", "hold"),
        ("保護", "守護", "防衛", "照顧", "照料", "安全", "遮蔽", "保存", "守衛", "維持"),
        "calm",
        "holding",
    ),
    (
        "give_share",
        ("give", "share", "offer", "hand", "pass", "donate", "distribute", "deliver", "present", "treat", "reward", "dine", "eat", "feed", "meal", "drink", "serve", "receive", "take", "get"),
        ("給", "分享", "贈送", "分發", "遞給", "提供", "款待", "獎勵", "吃", "喝", "餐", "收到", "拿"),
        "happy",
        "holding",
    ),
    (
        "throw_discard",
        ("throw", "discard", "rid", "dispose", "dump", "trash", "waste", "cast", "do away with", "get rid", "drop", "cut", "remove", "cancel", "eliminate"),
        ("丟棄", "拋棄", "擺脫", "消除", "浪費", "丟掉", "處理掉", "刪除", "取消", "剪"),
        "determined",
        "pointing",
    ),
    (
        "connect_bridge",
        ("connect", "link", "bridge", "tie", "relate", "associate", "get across", "communicate", "contact", "touch", "meet", "around", "across", "through", "between"),
        ("連接", "聯繫", "溝通", "橋樑", "關聯", "接觸", "傳達", "見面", "之間", "通過"),
        "happy",
        "waving",
    ),
    (
        "choice_crossroads",
        ("choose", "decide", "select", "pick", "opt", "alternative", "either", "crossroads", "way", "direction", "make up one's mind", "confused", "at a loss", "method", "trick", "puzzle", "question"),
        ("選擇", "決定", "挑選", "抉擇", "方向", "下定決心", "困惑", "不知所措", "方法", "疑問"),
        "puzzled",
        "normal",
    ),
    (
        "win_success",
        ("win", "succeed", "victory", "triumph", "achieve", "pass", "master", "pay off", "pull off", "famous", "glory", "best", "champion", "prize", "honour", "honor"),
        ("成功", "勝利", "贏", "達成", "通過", "奏效", "出名", "成就", "冠軍", "榮譽"),
        "proud",
        "hands_up",
    ),
    (
        "fail_exhausted",
        ("fail", "exhaust", "tired", "wear out", "give in", "collapse", "defeat", "lose", "suffer", "worry", "sad", "disappoint", "sick", "ill", "weak", "pain", "hurt", "cry", "flat"),
        ("失敗", "疲憊", "筋疲力盡", "屈服", "挫折", "失去", "難過", "失望", "擔心", "生病", "痛", "哭", "弱"),
        "sad",
        "normal",
    ),
    (
        "secret_quiet",
        ("secret", "quiet", "silent", "hide", "conceal", "private", "hush", "keep to", "lock", "confidential", "zip", "shut", "mouth"),
        ("秘密", "安靜", "沉默", "隱藏", "隱瞞", "私下", "保守", "閉嘴", "鎖"),
        "sneaky",
        "normal",
    ),
    (
        "vote_choose_group",
        ("vote", "elect", "poll", "ballot", "democracy", "campaign", "approve", "motion", "public", "group", "crowd", "team"),
        ("投票", "選舉", "表決", "贊成票", "反對票", "公眾", "團體", "團隊"),
        "determined",
        "holding",
    ),
    (
        "memory_recall",
        ("remember", "recall", "memory", "remind", "look back", "nostalgia", "forget", "slip one's mind", "name after", "past", "history", "old", "story"),
        ("記得", "回想", "回憶", "提醒", "懷念", "忘記", "命名", "過去", "歷史", "故事"),
        "relieved",
        "holding",
    ),
    (
        "transform_turn",
        ("turn into", "become", "change", "transform", "convert", "develop", "evolve", "shift", "adapt", "make into", "turn", "switch", "alter", "vary"),
        ("變成", "改變", "轉變", "化為", "發展", "適應", "轉換", "變化"),
        "surprised",
        "pointing",
    ),
    (
        "focus_target",
        ("focus", "concentrate", "aim", "target", "zero in", "goal", "purpose", "intend", "stick to", "insist", "zeal", "eager", "keen", "determined", "persist"),
        ("專注", "集中", "瞄準", "目標", "旨在", "堅持", "熱衷", "渴望", "決心"),
        "determined",
        "pointing",
    ),
    (
        "overcome_climb",
        ("overcome", "get over", "pull through", "survive", "endure", "cope", "deal with", "handle", "tackle", "climb", "bear", "tolerate", "stand", "put up", "brave"),
        ("克服", "渡過", "熬過", "應付", "處理", "忍受", "解決", "勇敢", "撐過"),
        "determined",
        "hands_up",
    ),
]


def classify_scene(record: Dict) -> Tuple[str, str, str]:
    """Return (scene_id, emotion, pose) matched to the phrasal verb's meaning."""
    syn = (record.get("syn") or "").lower()
    zh = (record.get("zh") or "").lower()
    phrase = (record.get("phrase") or "").lower()
    caption = (record.get("caption") or "").lower()
    ex = (record.get("example_en") or "").lower()

    best_score = 0
    best_match = None

    for scene_id, en_terms, zh_terms, emotion, pose in SCENE_RULES:
        score = 0
        for term in en_terms:
            if term in syn:
                score += 4
            if term in phrase:
                score += 3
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
            best_match = (scene_id, emotion, pose)

    if best_match and best_score >= 2:
        return best_match

    # Secondary broad matching on Chinese / English cues before fallback
    fallback_scenes = [
        ("work_study", "thinking", "normal"),
        ("explain_clarify", "happy", "pointing"),
        ("connect_bridge", "happy", "waving"),
        ("search_discover", "thinking", "leaning"),
        ("choice_crossroads", "puzzled", "normal"),
    ]
    return fallback_scenes[(int(record.get("num", 1)) - 1) % len(fallback_scenes)]


def draw_face_details(cx: float, cy: float, emotion: str, scale: float = 1.0) -> str:
    """Draw eyes, eyebrows, and mouth inside a character's head."""
    s = scale
    parts: List[str] = []
    ex = 11 * s
    ey = cy - 2 * s

    if emotion in ("happy", "proud", "relieved"):
        if emotion == "proud":
            parts.append(
                f'<path d="M{cx-ex-5*s:.1f} {ey:.1f} Q{cx-ex:.1f} {ey-7*s:.1f} {cx-ex+5*s:.1f} {ey:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
            )
            parts.append(
                f'<path d="M{cx+ex-5*s:.1f} {ey:.1f} Q{cx+ex:.1f} {ey-7*s:.1f} {cx+ex+5*s:.1f} {ey:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
            )
        else:
            parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
            parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{3.2*s:.1f}" fill="{INK}"/>')
            parts.append(f'<circle cx="{cx-ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1*s:.1f}" fill="#fff"/>')
            parts.append(f'<circle cx="{cx+ex+1*s:.1f}" cy="{ey-1*s:.1f}" r="{1*s:.1f}" fill="#fff"/>')
        parts.append(
            f'<path d="M{cx-9*s:.1f} {cy+8*s:.1f} Q{cx:.1f} {cy+16*s:.1f} {cx+9*s:.1f} {cy+8*s:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
        )
        parts.append(f'<ellipse cx="{cx-15*s:.1f}" cy="{cy+6*s:.1f}" rx="{4*s:.1f}" ry="{2.3*s:.1f}" fill="{CORAL}" opacity="0.45"/>')
        parts.append(f'<ellipse cx="{cx+15*s:.1f}" cy="{cy+6*s:.1f}" rx="{4*s:.1f}" ry="{2.3*s:.1f}" fill="{CORAL}" opacity="0.45"/>')
    elif emotion in ("surprised",):
        parts.append(f'<circle cx="{cx-ex:.1f}" cy="{ey:.1f}" r="{4.2*s:.1f}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="{cx+ex:.1f}" cy="{ey:.1f}" r="{4.2*s:.1f}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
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
    else:  # calm / listening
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
) -> str:
    """Draw one of the 16 diverse human/animal characters with pose & emotion."""
    s = scale
    out: List[str] = [f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">']

    # Ground shadow
    out.append(f'<ellipse cx="0" cy="118" rx="54" ry="12" fill="{SAGE_DARK}" opacity="0.16"/>')

    # Animal tail behind body when applicable
    if char_type == "fox":
        out.append(f'<path d="M-26 68 Q-86 58 -78 14 Q-62 -2 -38 28 Q-24 44 -20 62 Z" fill="#D96B43" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M-78 14 Q-65 2 -52 16 Q-62 24 -75 24 Z" fill="#FFF7EB"/>')
    elif char_type == "cat":
        out.append(f'<path d="M-24 72 Q-75 74 -70 32 Q-66 12 -52 18" fill="none" stroke="#E0A46A" stroke-width="11" stroke-linecap="round"/>')
        out.append(f'<path d="M-24 72 Q-75 74 -70 32 Q-66 12 -52 18" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    elif char_type == "dog":
        out.append(f'<path d="M-28 65 Q-64 46 -56 20" fill="none" stroke="#E6B668" stroke-width="12" stroke-linecap="round"/>')
        out.append(f'<path d="M-28 65 Q-64 46 -56 20" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
    elif char_type == "rabbit":
        out.append(f'<circle cx="-32" cy="70" r="12" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')

    # Legs / feet
    if pose == "running":
        out.append(f'<path d="M-14 74 L-34 110 L-44 110" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<path d="M14 74 L38 106 L52 104" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
    else:
        out.append(f'<line x1="-16" y1="74" x2="-18" y2="112" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<line x1="16" y1="74" x2="18" y2="112" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="-20" cy="114" rx="11" ry="6" fill="#2F4F3C" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<ellipse cx="20" cy="114" rx="11" ry="6" fill="#2F4F3C" stroke="{INK}" stroke-width="3"/>')

    # Shirt / torso color by character
    torso_colors = {
        "office_worker": "#4B9369",
        "student": "#57A678",
        "traveler": "#71B48C",
        "chef": "#FFFFFF",
        "artist": "#5E9B79",
        "runner": "#3E885F",
        "grandparent": "#82BA98",
        "teacher": "#367855",
        "fox": "#4B9369",
        "cat": "#62A87D",
        "dog": "#50986E",
        "owl": "#946F4B",
        "panda": "#FFFFFF",
        "rabbit": "#6EB087",
        "bear": "#58956F",
        "penguin": "#2B3F34",
    }
    torso_fill = torso_colors.get(char_type, SAGE_MID)
    out.append(f'<path d="M-34 12 C-38 56 -32 82 -24 84 L24 84 C32 82 38 56 34 12 C24 -2 -24 -2 -34 12 Z" fill="{torso_fill}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')

    # Torso details
    if char_type == "office_worker":
        out.append(f'<polygon points="0,4 -6,28 0,42 6,28" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>')
    elif char_type == "chef":
        out.append(f'<rect x="-22" y="24" width="44" height="58" rx="6" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="2.8"/>')
    elif char_type == "traveler":
        out.append(f'<line x1="-18" y1="6" x2="-14" y2="74" stroke="{WOOD_DARK}" stroke-width="5"/>')
        out.append(f'<line x1="18" y1="6" x2="14" y2="74" stroke="{WOOD_DARK}" stroke-width="5"/>')
    elif char_type == "panda":
        out.append(f'<path d="M-32 10 Q0 28 32 10 L35 28 Q0 42 -35 28 Z" fill="#2B3F34"/>')
        out.append(f'<rect x="-18" y="2" width="36" height="12" rx="6" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
    elif char_type == "penguin":
        out.append(f'<ellipse cx="0" cy="46" rx="22" ry="34" fill="#FFFDF8"/>')
        out.append(f'<polygon points="-10,6 0,12 10,6 10,16 0,10 -10,16" fill="{CORAL}" stroke="{INK}" stroke-width="2"/>')
    elif char_type == "owl":
        out.append(f'<ellipse cx="0" cy="46" rx="22" ry="30" fill="#EAD6B7" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<path d="M-10 38 Q-5 44 0 38 Q5 44 10 38" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    elif char_type == "teacher":
        out.append(f'<polygon points="-14,4 0,20 14,4" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')

    # Arms according to pose
    skin_colors = {
        "office_worker": "#FAD8B8",
        "student": "#F7CFAF",
        "traveler": "#E8B78E",
        "chef": "#FAD8B8",
        "artist": "#F5CA9F",
        "runner": "#D99F73",
        "grandparent": "#FAD8B8",
        "teacher": "#F4C9A4",
        "fox": "#D96B43",
        "cat": "#E8B178",
        "dog": "#E6B668",
        "owl": "#946F4B",
        "panda": "#2B3F34",
        "rabbit": "#FFFDF8",
        "bear": "#A6734B",
        "penguin": "#2B3F34",
    }
    hand_fill = skin_colors.get(char_type, "#FAD8B8")

    if pose == "hands_up":
        out.append(f'<path d="M-32 16 Q-58 -6 -52 -32" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 16 Q-58 -6 -52 -32" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="-52" cy="-35" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<path d="M32 16 Q58 -6 52 -32" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 16 Q58 -6 52 -32" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="52" cy="-35" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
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
    else:  # normal / holding
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M-32 18 Q-46 42 -36 56" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="-35" cy="58" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<path d="M32 18 Q48 40 46 52" fill="none" stroke="{torso_fill}" stroke-width="14" stroke-linecap="round"/>')
        out.append(f'<path d="M32 18 Q48 40 46 52" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>')
        out.append(f'<circle cx="46" cy="54" r="8" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')

    # Head by character type
    hy = -32
    if char_type in ("office_worker", "student", "traveler", "chef", "artist", "runner", "grandparent", "teacher"):
        # Human ears + head
        out.append(f'<circle cx="-33" cy="{hy+4}" r="7" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="33" cy="{hy+4}" r="7" fill="{hand_fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="0" cy="{hy}" r="33" fill="{hand_fill}" stroke="{INK}" stroke-width="3.5"/>')
        # Hair / hats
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
        out.append(f'<polygon points="-4,{-26} 4,{-26} 0,{-21}" fill="{CORAL}"/>')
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
        out.append(f'<ellipse cx="-13" cy="{hy-2}" rx="10" ry="8" transform="rotate(-16 -13 -34)" fill="#2B3F34"/>')
        out.append(f'<ellipse cx="13" cy="{hy-2}" rx="10" ry="8" transform="rotate(16 13 -34)" fill="#2B3F34"/>')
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

    out.append("</g>")
    return "".join(out)


def draw_scene_props(scene_id: str, char_type: str, emotion: str, pose: str, idx: int) -> str:
    """Compose the meaning-matched foreground/background scene around the character."""
    companion = CHARACTERS[(idx + 5) % len(CHARACTERS)]
    parts: List[str] = []

    if scene_id == "exceed_above":
        # Bar chart soaring above dashed average line + trophy star
        parts.append(f'<rect x="330" y="120" width="390" height="330" rx="22" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="360" y1="310" x2="690" y2="310" stroke="{CORAL}" stroke-width="4" stroke-dasharray="10 8"/>')
        for bx, bh, col in [(380, 70, SAGE_LIGHT), (460, 100, SAGE_LIGHT), (540, 85, SAGE_LIGHT), (620, 220, SAGE_MID)]:
            parts.append(f'<rect x="{bx}" y="{410-bh}" width="52" height="{bh}" rx="8" fill="{col}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="646,126 654,146 675,146 658,159 664,179 646,167 628,179 634,159 617,146 638,146" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(draw_character(char_type, 195, 345, emotion, "pointing", 1.18))

    elif scene_id == "follow_rule_base":
        # Rulebook / blueprint pedestal with big green checkmark + neat boundary line
        parts.append(f'<rect x="420" y="150" width="270" height="300" rx="18" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="455" y="190" width="200" height="28" rx="8" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="455" y="236" width="170" height="16" rx="6" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<rect x="455" y="268" width="190" height="16" rx="6" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<rect x="455" y="300" width="145" height="16" rx="6" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<circle cx="625" cy="380" r="38" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polyline points="607,380 620,394 645,366" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<line x1="90" y1="472" x2="710" y2="472" stroke="{SAGE_MID}" stroke-width="6" stroke-dasharray="14 10"/>')
        parts.append(draw_character(char_type, 230, 340, "calm", "pointing", 1.18))

    elif scene_id == "depend_balance":
        # Large brass balance scale tipping clearly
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

    elif scene_id == "match_agree":
        # Two characters shaking hands / interlocking puzzle pieces above
        parts.append(f'<path d="M335 130 H395 V158 A16 16 0 1 1 395 190 V218 H335 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M405 130 H465 V218 H405 V190 A16 16 0 1 0 405 158 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "waving", 1.12))
        parts.append(draw_character(companion, 565, 345, "happy", "waving", 1.12))

    elif scene_id == "explain_clarify":
        # Easel board with diagram + bright glowing lightbulb
        parts.append(f'<line x1="470" y1="450" x2="500" y2="360" stroke="{WOOD_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<line x1="650" y1="450" x2="620" y2="360" stroke="{WOOD_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<rect x="415" y="145" width="285" height="215" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="485" cy="220" r="24" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="515" y1="220" x2="575" y2="220" stroke="{INK}" stroke-width="4" marker-end="none"/>')
        parts.append(f'<polygon points="565,210 585,220 565,230" fill="{INK}"/>')
        parts.append(f'<rect x="595" y="196" width="60" height="48" rx="10" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="555" cy="300" r="22" fill="{GOLD}" opacity="0.3"/>')
        parts.append(f'<circle cx="555" cy="296" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "happy", "pointing", 1.18))

    elif scene_id == "consider_think":
        # Thought bubble with gears + scale inside
        parts.append(f'<circle cx="345" cy="255" r="10" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="380" cy="225" r="16" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M430 165 C420 120 475 95 520 118 C555 85 630 105 635 152 C680 162 680 225 630 238 C600 265 510 265 470 242 C415 245 395 190 430 165 Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="515" cy="175" r="24" fill="{SAGE_LIGHT}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="515" cy="175" r="9" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="575" cy="190" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="575" cy="190" r="6" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 225, 345, "thinking", "normal", 1.18))

    elif scene_id == "forbid_never":
        # Bold red prohibition sign + raised stop posture
        parts.append(f'<circle cx="550" cy="250" r="92" fill="#FFF0ED" stroke="{CORAL}" stroke-width="16"/>')
        parts.append(f'<line x1="485" y1="185" x2="615" y2="315" stroke="{CORAL}" stroke-width="16" stroke-linecap="round"/>')
        parts.append(f'<rect x="440" y="380" width="220" height="44" rx="10" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "hands_up", 1.18))

    elif scene_id == "for_sake_help":
        # Character holding umbrella over companion in gentle rain + heart glow
        parts.append(f'<path d="M270 190 Q400 85 530 190 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="400" y1="190" x2="400" y2="315" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
        for rx, ry in [(120, 140), (150, 210), (630, 130), (670, 200), (610, 250)]:
            parts.append(f'<line x1="{rx}" y1="{ry}" x2="{rx-8}" y2="{ry+24}" stroke="{SKY}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<path d="M400 118 C392 104 374 108 378 122 C382 132 400 142 400 142 C400 142 418 132 422 122 C426 108 408 104 400 118 Z" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 315, 350, "relieved", "holding", 1.08))
        parts.append(draw_character(companion, 485, 360, "happy", "normal", 0.96))

    elif scene_id == "role_serve":
        # Podium + gold badge + clipboard
        parts.append(f'<rect x="445" y="290" width="210" height="175" rx="12" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="430" y="270" width="240" height="28" rx="8" fill="{WOOD_DARK}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="550" cy="365" r="34" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polygon points="550,342 557,358 574,358 560,368 565,384 550,374 535,384 540,368 526,358 543,358" fill="#fff"/>')
        parts.append(draw_character(char_type, 240, 345, "proud", "normal", 1.18))

    elif scene_id == "action_execute":
        # Interlocked turning gears + checkmarked clipboard
        parts.append(f'<circle cx="485" cy="230" r="56" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5" stroke-dasharray="16 10"/>')
        parts.append(f'<circle cx="485" cy="230" r="24" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="595" cy="300" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="3.5" stroke-dasharray="12 8"/>')
        parts.append(f'<circle cx="595" cy="300" r="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="440" y="365" width="220" height="90" rx="14" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polyline points="480,410 500,430 540,390" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 220, 345, "determined", "pointing", 1.18))

    elif scene_id == "misbehave_malfunction":
        # Sputtering gadget with smoke clouds, bolts, and sparks
        parts.append(f'<rect x="445" y="255" width="200" height="160" rx="18" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="505" cy="315" r="22" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="580" cy="345" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="515" cy="175" r="26" fill="#E3EAE5" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="565" cy="145" r="32" fill="#E3EAE5" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polyline points="620,210 645,180 632,180 658,148" fill="none" stroke="{CORAL}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 220, 345, "frustrated", "hands_up", 1.18))

    elif scene_id == "pretend_mask":
        # Stage curtain + smiling mask held in front of sneaky character
        parts.append(f'<path d="M80 60 Q200 130 80 300 Z" fill="{CORAL}" opacity="0.75" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M720 60 Q600 130 720 300 Z" fill="{CORAL}" opacity="0.75" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<ellipse cx="525" cy="255" rx="68" ry="82" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M488 238 Q500 225 512 238" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<path d="M538 238 Q550 225 562 238" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<path d="M495 275 Q525 305 555 275" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>')
        parts.append(f'<line x1="525" y1="337" x2="525" y2="450" stroke="{WOOD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 275, 345, "sneaky", "holding", 1.18))

    elif scene_id == "add_combine":
        # Mixing bowl + bold '+' symbol dropping ingredients in
        parts.append(f'<path d="M415 310 Q540 310 665 310 Q650 435 540 435 Q430 435 415 310 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="540" cy="185" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="540" y1="163" x2="540" y2="207" stroke="#fff" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<line x1="518" y1="185" x2="562" y2="185" stroke="#fff" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<circle cx="495" cy="275" r="16" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="585" cy="270" r="18" fill="{SKY}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 220, 345, "happy", "holding", 1.18))

    elif scene_id == "increase_grow":
        # Rising potted plant / staircase + upward arrow
        for i in range(4):
            h = 55 + i * 45
            parts.append(f'<rect x="{375 + i*72}" y="{455-h}" width="58" height="{h}" rx="8" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M395 360 Q510 265 630 155" fill="none" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<polygon points="602,150 648,140 638,186" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 200, 345, "proud", "hands_up", 1.18))

    elif scene_id == "calculate_sum":
        # Stacked coin/block columns summing into tall stack + '=' glow
        for x, n in [(385, 2), (465, 3), (585, 5)]:
            for k in range(n):
                parts.append(f'<ellipse cx="{x}" cy="{430 - k*28}" rx="28" ry="12" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="518" y1="380" x2="542" y2="380" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<line x1="518" y1="396" x2="542" y2="396" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 210, 345, "happy", "pointing", 1.18))

    elif scene_id == "repeat_daily":
        # Circular cycle arrows around bright sun
        parts.append(f'<circle cx="545" cy="270" r="95" fill="none" stroke="{SAGE_MID}" stroke-width="14" stroke-dasharray="190 45"/>')
        parts.append(f'<circle cx="545" cy="270" r="46" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="630,220 656,250 618,255" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<polygon points="460,320 434,290 472,285" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "normal", 1.18))

    elif scene_id == "sequence_chain":
        # Stepping stones / domino blocks in sequence 1-2-3-4
        for i in range(4):
            bx = 355 + i * 86
            by = 320 - i * 24
            parts.append(f'<rect x="{bx}" y="{by}" width="54" height="{135 + i*24}" rx="12" fill="{SAGE_LIGHT if i<3 else GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 195, 345, "calm", "pointing", 1.18))

    elif scene_id == "occasionally_time":
        # Wall calendar grid with occasional highlighted dots + clock
        parts.append(f'<rect x="380" y="150" width="240" height="220" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="380" y="150" width="240" height="48" rx="16" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        for r in range(3):
            for c in range(4):
                col = GOLD if (r, c) in [(0, 2), (1, 1), (2, 3)] else SAGE_PALE
                parts.append(f'<circle cx="{420+c*52}" cy="{235+r*45}" r="14" fill="{col}" stroke="{INK}" stroke-width="2.2"/>')
        parts.append(f'<circle cx="660" cy="200" r="46" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="660" y1="200" x2="660" y2="172" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="660" y1="200" x2="682" y2="212" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 200, 345, "calm", "normal", 1.18))

    elif scene_id == "age_growth":
        # Height chart ruler + growing sprout to tall milestone
        parts.append(f'<rect x="440" y="120" width="44" height="340" rx="8" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        for ty in range(150, 440, 35):
            parts.append(f'<line x1="440" y1="{ty}" x2="464" y2="{ty}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<path d="M590 460 L590 250" stroke="{SAGE_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<ellipse cx="560" cy="340" rx="28" ry="14" transform="rotate(-25 560 340)" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<ellipse cx="620" cy="295" rx="28" ry="14" transform="rotate(25 620 295)" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="590" cy="225" r="28" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "normal", 1.18))

    elif scene_id == "daydream_cloud":
        # Floating castle on fluffy cloud above gazing character
        parts.append(f'<path d="M405 225 C385 180 440 155 480 175 C515 140 590 155 600 190 C650 190 660 245 615 255 L425 255 C385 255 375 228 405 225 Z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="465" y="135" width="90" height="65" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="455,135 485,95 515,135" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<polygon points="505,135 535,95 565,135" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 350, "puzzled", "normal", 1.18))

    elif scene_id == "joy_celebrate":
        # Confetti ribbons, stars, and cheerful celebration
        for sx, sy, col in [(150, 120, GOLD), (640, 140, CORAL), (580, 220, GOLD), (220, 180, SKY), (480, 110, SAGE_MID)]:
            parts.append(f'<circle cx="{sx}" cy="{sy}" r="11" fill="{col}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<path d="M120 190 Q170 150 200 205" fill="none" stroke="{CORAL}" stroke-width="5" stroke-linecap="round"/>')
        parts.append(f'<path d="M580 160 Q630 120 675 180" fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 400, 325, "happy", "hands_up", 1.25))

    elif scene_id == "listen_attention":
        # Concentric sound waves flowing into leaning character's ear
        for r in [40, 75, 110]:
            parts.append(f'<path d="M{530-r*0.3:.1f} {250-r:.1f} A{r} {r} 0 0 0 {530-r*0.3:.1f} {250+r:.1f}" fill="none" stroke="{SAGE_MID}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="560,220 645,175 645,325 560,280" fill="{GOLD}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 250, 345, "listening", "leaning", 1.18))

    elif scene_id == "vanish_disappear":
        # Dashed empty silhouette + swirling mist puffs
        parts.append(f'<ellipse cx="550" cy="240" rx="52" ry="60" fill="none" stroke="{SAGE_DARK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<rect x="500" y="308" width="100" height="120" rx="28" fill="none" stroke="{SAGE_DARK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<path d="M475 210 Q540 165 620 205" fill="none" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<path d="M460 280 Q545 245 635 280" fill="none" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 225, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "broadcast_spread":
        # Megaphone / broadcast tower + expanding concentric waves
        for r in [50, 90, 130]:
            parts.append(f'<path d="M{530+r*0.4:.1f} {250-r*0.8:.1f} A{r} {r} 0 0 1 {530+r*0.4:.1f} {250+r*0.8:.1f}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="415,230 515,180 515,320 415,270" fill="{CORAL}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<rect x="435" y="270" width="22" height="55" rx="6" fill="{WOOD_DARK}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 235, 345, "happy", "holding", 1.18))

    elif scene_id == "clean_clear":
        # Bright sun emerging as broom sweeps away dark cloud
        parts.append(f'<circle cx="575" cy="175" r="56" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M390 250 C370 215 415 190 450 210 C480 185 535 205 530 242 C555 255 540 285 505 282 L405 282 C370 282 365 255 390 250 Z" fill="#CFDAD2" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="415" y1="300" x2="545" y2="430" stroke="{WOOD_DARK}" stroke-width="8" stroke-linecap="round"/>')
        parts.append(f'<polygon points="525,410 565,385 600,455 540,468" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 225, 345, "relieved", "waving", 1.18))

    elif scene_id == "alive_energy":
        # Lush blooming flowers, butterflies, energy arcs
        for fx, fy, col in [(450, 410, CORAL), (550, 390, GOLD), (640, 420, SKY)]:
            parts.append(f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="475" stroke="{SAGE_DARK}" stroke-width="5"/>')
            parts.append(f'<circle cx="{fx}" cy="{fy}" r="20" fill="{col}" stroke="{INK}" stroke-width="3"/>')
            parts.append(f'<circle cx="{fx}" cy="{fy}" r="7" fill="#fff"/>')
        parts.append(f'<ellipse cx="525" cy="190" rx="18" ry="12" transform="rotate(-25 525 190)" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<ellipse cx="555" cy="190" rx="18" ry="12" transform="rotate(25 555 190)" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 235, 340, "happy", "hands_up", 1.18))

    elif scene_id == "wait_delay":
        # Large hourglass + clock showing waiting
        parts.append(f'<rect x="470" y="155" width="140" height="18" rx="6" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<rect x="470" y="405" width="140" height="18" rx="6" fill="{WOOD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<path d="M485 173 L595 173 L548 288 L595 405 L485 405 L532 288 Z" fill="#FFFDF8" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="502,402 578,402 540,342" fill="{GOLD}"/>')
        parts.append(draw_character(char_type, 235, 345, "puzzled", "normal", 1.18))

    elif scene_id == "hurry_run":
        # Speed streaks + stopwatch
        for sy in [230, 285, 340]:
            parts.append(f'<line x1="90" y1="{sy}" x2="220" y2="{sy}" stroke="{SAGE_MID}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<circle cx="600" cy="215" r="58" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="588" y="142" width="24" height="15" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="600" y1="215" x2="600" y2="178" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="600" y1="215" x2="632" y2="232" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 370, 340, "determined", "running", 1.18))

    elif scene_id == "search_discover":
        # Magnifying glass + glowing footprints / hidden gem
        parts.append(f'<circle cx="535" cy="245" r="68" fill="#EBF8FF" stroke="{INK}" stroke-width="8"/>')
        parts.append(f'<line x1="585" y1="295" x2="655" y2="365" stroke="{WOOD_DARK}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(f'<polygon points="535,205 562,240 535,280 508,240" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 240, 345, "thinking", "leaning", 1.18))

    elif scene_id == "escape_leave":
        # Open doorway with suitcase & path toward bright horizon
        parts.append(f'<rect x="470" y="135" width="175" height="310" rx="10" fill="{SAGE_DARK}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="470,135 555,165 555,415 470,445" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="360" y="375" width="76" height="58" rx="10" fill="{CORAL}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "running", 1.15))

    elif scene_id == "arrive_return":
        # Cozy cottage doorway + warm welcome sun
        parts.append(f'<rect x="445" y="215" width="230" height="230" rx="12" fill="#FFF7EB" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polygon points="425,215 560,120 695,215" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="525" y="315" width="70" height="130" rx="35" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(draw_character(char_type, 245, 345, "happy", "waving", 1.18))

    elif scene_id == "money_cost":
        # Piggy bank + stacks of gold coins
        parts.append(f'<ellipse cx="555" cy="340" rx="85" ry="62" fill="#F4B6B2" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="640" cy="335" r="18" fill="#F4B6B2" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="530" y="274" width="42" height="8" rx="4" fill="{INK}"/>')
        for cy in [415, 392, 369]:
            parts.append(f'<ellipse cx="425" cy="{cy}" rx="28" ry="11" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
        parts.append(draw_character(char_type, 220, 345, "thinking", "holding", 1.18))

    elif scene_id == "work_study":
        # Study desk + open book + warm desk lamp
        parts.append(f'<rect x="375" y="340" width="320" height="24" rx="8" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<line x1="400" y1="364" x2="400" y2="465" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<line x1="670" y1="364" x2="670" y2="465" stroke="{WOOD_DARK}" stroke-width="10"/>')
        parts.append(f'<path d="M430 338 L495 322 L560 338 L560 285 L495 270 L430 285 Z" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="635" y1="340" x2="635" y2="230" stroke="{INK}" stroke-width="6"/>')
        parts.append(f'<polygon points="595,230 665,230 645,190 615,190" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "normal", 1.18))

    elif scene_id == "conflict_anger":
        # Storm cloud + lightning bolt between two upset characters
        parts.append(f'<path d="M340 165 C325 130 365 105 400 122 C430 98 485 118 475 155 C495 168 480 198 450 195 L355 195 C325 195 320 168 340 165 Z" fill="#C7D3CA" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polyline points="405,205 385,245 412,245 390,290" fill="none" stroke="{CORAL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 220, 350, "frustrated", "arms_crossed", 1.10))
        parts.append(draw_character(companion, 580, 350, "frustrated", "arms_crossed", 1.10))

    elif scene_id == "danger_warning":
        # Yellow warning triangle + caution barrier
        parts.append(f'<polygon points="550,150 660,340 440,340" fill="{GOLD}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        parts.append(f'<line x1="550" y1="215" x2="550" y2="278" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<circle cx="550" cy="306" r="7" fill="{INK}"/>')
        parts.append(draw_character(char_type, 225, 345, "surprised", "hands_up", 1.18))

    elif scene_id == "protect_guard":
        # Large protective sage shield covering a small sprout
        parts.append(f'<path d="M460 155 L630 155 L630 285 C630 375 545 430 545 430 C545 430 460 375 460 285 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="4"/>')
        parts.append(f'<path d="M485 180 L605 180 L605 280 C605 348 545 392 545 392 C545 392 485 348 485 280 Z" fill="{SAGE_LIGHT}"/>')
        parts.append(f'<polyline points="518,280 538,302 578,255" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 230, 345, "calm", "holding", 1.18))

    elif scene_id == "give_share":
        # Ribboned gift box shared between characters
        parts.append(f'<rect x="345" y="295" width="110" height="90" rx="12" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="388" y="295" width="24" height="90" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="345" y="328" width="110" height="22" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 200, 345, "happy", "waving", 1.10))
        parts.append(draw_character(companion, 600, 345, "happy", "hands_up", 1.10))

    elif scene_id == "throw_discard":
        # Crumpled paper arcing into waste bin
        parts.append(f'<polygon points="505,280 615,280 595,450 525,450" fill="{SAGE_PALE}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M310 250 Q445 110 555 245" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="10 8"/>')
        parts.append(f'<circle cx="485" cy="185" r="22" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "pointing", 1.18))

    elif scene_id == "connect_bridge":
        # Arched wooden bridge linking two sides over blue stream
        parts.append(f'<rect x="80" y="420" width="640" height="65" rx="20" fill="{SKY}" opacity="0.65"/>')
        parts.append(f'<path d="M300 420 Q495 270 690 420" fill="none" stroke="{WOOD}" stroke-width="26" stroke-linecap="round"/>')
        parts.append(f'<path d="M300 420 Q495 270 690 420" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(draw_character(char_type, 210, 340, "happy", "waving", 1.15))

    elif scene_id == "choice_crossroads":
        # Two-way signpost at fork in the road
        parts.append(f'<line x1="540" y1="150" x2="540" y2="465" stroke="{WOOD_DARK}" stroke-width="12" stroke-linecap="round"/>')
        parts.append(f'<polygon points="405,190 540,190 540,235 405,235 380,212" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(f'<polygon points="540,255 675,255 700,278 675,300 540,300" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.2"/>')
        parts.append(draw_character(char_type, 230, 345, "puzzled", "normal", 1.18))

    elif scene_id == "win_success":
        # Golden trophy cup on podium + stars
        parts.append(f'<rect x="465" y="340" width="160" height="120" rx="14" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M495 170 H595 L575 265 Q545 290 515 265 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="532" y="275" width="26" height="45" fill="{GOLD_DARK}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<rect x="505" y="318" width="80" height="22" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 235, 345, "proud", "hands_up", 1.18))

    elif scene_id == "fail_exhausted":
        # Low battery bar + drooping flower
        parts.append(f'<rect x="425" y="190" width="210" height="90" rx="16" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="635" y="216" width="16" height="38" rx="4" fill="{INK}"/>')
        parts.append(f'<rect x="442" y="207" width="42" height="56" rx="8" fill="{CORAL}"/>')
        parts.append(f'<path d="M540 460 Q540 365 595 360" fill="none" stroke="{SAGE_DARK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<circle cx="605" cy="368" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 230, 355, "sad", "normal", 1.15))

    elif scene_id == "secret_quiet":
        # Padlock + key icon
        parts.append(f'<path d="M495 250 V210 A50 50 0 0 1 595 210 V250" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>')
        parts.append(f'<rect x="465" y="245" width="160" height="145" rx="20" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="545" cy="308" r="16" fill="{INK}"/>')
        parts.append(f'<polygon points="537,315 553,315 558,350 532,350" fill="{INK}"/>')
        parts.append(draw_character(char_type, 230, 345, "sneaky", "normal", 1.18))

    elif scene_id == "vote_choose_group":
        # Ballot box + checkmark card dropping into slot
        parts.append(f'<rect x="440" y="275" width="210" height="175" rx="16" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="485" y="295" width="120" height="14" rx="6" fill="{INK}"/>')
        parts.append(f'<rect x="500" y="165" width="90" height="125" rx="10" fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<polyline points="525,220 542,238 572,202" fill="none" stroke="{SAGE_DARK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(draw_character(char_type, 230, 345, "determined", "holding", 1.18))

    elif scene_id == "memory_recall":
        # Open photo album with framed landscape & glowing star
        parts.append(f'<rect x="405" y="195" width="280" height="200" rx="16" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<rect x="425" y="215" width="110" height="160" rx="8" fill="#FFFDF8" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<rect x="555" y="215" width="110" height="160" rx="8" fill="#FFFDF8" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="480" cy="275" r="24" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<polygon points="570,335 610,275 650,335" fill="{SAGE_MID}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 225, 345, "relieved", "holding", 1.18))

    elif scene_id == "transform_turn":
        # Seed -> arrow -> blooming flower / butterfly
        parts.append(f'<ellipse cx="420" cy="330" rx="28" ry="38" fill="{WOOD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M465 300 Q525 230 585 275" fill="none" stroke="{SAGE_DARK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<polygon points="575,245 602,282 558,288" fill="{SAGE_DARK}"/>')
        parts.append(f'<circle cx="635" cy="245" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="635" cy="245" r="18" fill="{CORAL}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(draw_character(char_type, 215, 345, "surprised", "pointing", 1.18))

    elif scene_id == "focus_target":
        # Bullseye target + arrow hitting dead center
        parts.append(f'<circle cx="555" cy="275" r="105" fill="{CORAL}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="555" cy="275" r="70" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<circle cx="555" cy="275" r="35" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
        parts.append(f'<line x1="405" y1="220" x2="555" y2="275" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        parts.append(f'<polygon points="542,262 562,277 536,282" fill="{INK}"/>')
        parts.append(draw_character(char_type, 225, 345, "determined", "pointing", 1.18))

    else:  # overcome_climb
        # Steep hill hurdle + bright sunrise at summit
        parts.append(f'<circle cx="620" cy="155" r="46" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>')
        parts.append(f'<path d="M290 475 L465 305 L690 475 Z" fill="{SAGE_MID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="465,305 465,245 510,265 465,285" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>')
        parts.append(draw_character(char_type, 215, 345, "determined", "hands_up", 1.18))

    return "".join(parts)


def render_vector_scene(record: Dict) -> Tuple[str, str]:
    """Build a complete self-contained 800x600 SVG illustration for one phrasal verb."""
    num = int(record["num"])
    char_type = CHARACTERS[(num - 1) % len(CHARACTERS)]
    scene_id, emotion, pose = classify_scene(record)

    bg = (
        '<defs>'
        '<linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#F4FBF5"/>'
        '<stop offset="100%" stop-color="#E2F4E7"/>'
        '</linearGradient>'
        '</defs>'
        '<rect width="800" height="600" fill="url(#bgGrad)"/>'
        '<circle cx="115" cy="95" r="55" fill="#FFFFFF" opacity="0.55"/>'
        '<path d="M0 470 Q210 415 440 465 T800 445 L800 600 L0 600 Z" fill="#CBEBD4" opacity="0.72"/>'
        '<path d="M0 515 Q260 475 530 515 T800 500 L800 600 L0 600 Z" fill="#B4E1C1" opacity="0.8"/>'
    )
    fg = draw_scene_props(scene_id, char_type, emotion, pose, num)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" '
        'width="800" height="600">'
        + bg
        + fg
        + "</svg>"
    )
    return svg, scene_id


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate custom meaning-matched flat-vector SVG scenes for phrasal verbs."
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
        if os.path.exists(scene_path) and not args.overwrite:
            _, scene_id = render_vector_scene(rec)
            scene_counts[scene_id] += 1
            continue

        svg, scene_id = render_vector_scene(rec)
        scene_counts[scene_id] += 1
        with open(scene_path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        generated += 1

    print(
        f"Generated {generated} vector scenes (skipped {skipped_png} existing PNGs). "
        f"Distinct scenes used: {len(scene_counts)}"
    )
    print("Top 10 scenes:", scene_counts.most_common(10))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
