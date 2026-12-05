"""Every BE word in one place: keywords, built-in functions and English hints.

BE code is written with Bangla words in English letters. Each word has one
spelling only, always lowercase. Everything BE prints to the user is English.
"""

# keyword -> (token kind, English meaning, example)
KEYWORDS = {
    "dhoro":     ("LET",      "make a new variable",            'dhoro naam = "Rahim"'),
    "dekhao":    ("PRINT",    "show something on the screen",   'dekhao "Hello"'),
    "jodi":      ("IF",       "if (make a decision)",           "jodi boyosh >= 18 { ... }"),
    "tahole":    ("THEN",     "then (optional, after jodi)",    "jodi x > 5 tahole { ... }"),
    "nahole":    ("ELSE",     "otherwise / else",               "} nahole { ... }"),
    "jotokkhon": ("WHILE",    "repeat while something is true", "jotokkhon x < 10 { ... }"),
    "ghuro":     ("FOR",      "loop (repeat)",                  "ghuro 3 bar { ... }"),
    "bar":       ("TIMES",    "times (used with ghuro)",        "ghuro 3 bar { ... }"),
    "theke":     ("FROM",     "from",                           "ghuro i = 1 theke 10 { ... }"),
    "porjonto":  ("UNTIL",    "up to (optional, after theke)",  "ghuro i = 1 theke 10 porjonto { ... }"),
    "dhap":      ("STEP",     "step size of a loop",            "ghuro i = 0 theke 10 dhap 2 { ... }"),
    "protiti":   ("EACH",     "for each item",                  "protiti fol fruits theke { ... }"),
    "thamo":     ("BREAK",    "stop the loop now",              "thamo"),
    "agao":      ("CONTINUE", "skip to the next round",         "agao"),
    "kaj":       ("FUNC",     "make a function",                "kaj jog(a, b) { ferot a + b }"),
    "ferot":     ("RETURN",   "give a value back",              "ferot a + b"),
    "shreni":    ("CLASS",    "make a class",                   "shreni Manush { ... }"),
    "ei":        ("THIS",     "this object (inside a class)",   "ei.naam = naam"),
    "upor":      ("SUPER",    "the parent class",               "upor.shuru(naam)"),
    "anao":      ("IMPORT",   "use another .be file",           'anao "helper.be"'),
    "chesta":    ("TRY",      "try something that may fail",    "chesta { ... } nahole bhul { ... }"),
    "chhuro":    ("THROW",    "raise your own error",           'chhuro "Not allowed"'),
    "sotti":     ("TRUE",     "true / yes",                     "dhoro pass = sotti"),
    "mittha":    ("FALSE",    "false / no",                     "dhoro pass = mittha"),
    "kichuna":   ("NULL",     "nothing / empty value",          "dhoro result = kichuna"),
    "ebong":     ("AND",      "and",                            "jodi x > 0 ebong x < 10 { ... }"),
    "othoba":    ("OR",       "or",                             'jodi din == "Shuk" othoba din == "Shoni" { ... }'),
    "na":        ("NOT",      "not",                            "jodi na pass { ... }"),
    "moddhe":    ("IN",       "is inside",                      'jodi "aam" moddhe fruits { ... }'),
}

KIND_TO_WORD = {kind: word for word, (kind, _m, _e) in KEYWORDS.items()}

# The method a class runs when you make a new object.
INIT_METHOD = "shuru"

# built-in function -> (English name, usage, what it does)
BUILTINS_DOC = {
    # Core
    "lomba":       ("len",       "lomba(x)",              "how many items / letters"),
    "jiggesh":     ("input",     'jiggesh("Question? ")', "ask the user to type something"),
    "shonkha":     ("number",    'shonkha("42")',         "turn text into a number"),
    "lekha":       ("text",      "lekha(42)",             "turn anything into text"),
    "dhoron":      ("type",      "dhoron(x)",             "what kind of value x is"),
    "ache":        ("contains",  'ache(fruits, "aam")',   "sotti if the item is inside"),
    "shomoy":      ("now",       "shomoy()",              "today's date and time as text"),
    # Lists and text
    "jukto":       ("append",    'jukto(fruits, "kola")', "add an item to the end of a list"),
    "bad_dao":     ("pop/remove", "bad_dao(fruits)",      "remove an item (last one, or at a position)"),
    "jogfol":      ("sum",       "jogfol([1, 2, 3])",     "add all numbers in a list"),
    "shajao":      ("sort",      "shajao(numbers)",       "a sorted copy (add sotti for big-to-small)"),
    "ulta":        ("reverse",   "ulta(x)",               "a reversed copy of a list or text"),
    "bhag":        ("split",     'bhag("a,b", ",")',      "cut text into a list"),
    "jora":        ("join",      'jora(list, ", ")',      "join a list into one text"),
    "bodlao":      ("replace",   'bodlao(text, "a", "b")', "replace part of a text"),
    "boro_hater":  ("upper",     'boro_hater("hi")',      "CAPITAL LETTERS"),
    "choto_hater": ("lower",     'choto_hater("HI")',     "small letters"),
    "parishkar":   ("strip",     'parishkar("  hi  ")',   "remove spaces at both ends"),
    "kothay":      ("find",      'kothay(fruits, "aam")', "position of an item (-1 if not found)"),
    # Math
    "elomelo":     ("random",    "elomelo(1, 6)",         "a random whole number between two numbers"),
    "gol":         ("round",     "gol(3.567, 1)",         "round a number"),
    "boro":        ("max",       "boro(3, 9, 2)",         "the biggest value"),
    "choto":       ("min",       "choto(3, 9, 2)",        "the smallest value"),
    "borgomul":    ("sqrt",      "borgomul(16)",          "square root"),
    "poromman":    ("abs",       "poromman(-5)",          "value without the minus sign"),
    # Dictionaries
    "chabi":       ("keys",      "chabi(info)",           "list of keys of a dictionary"),
    "man":         ("values",    "man(info)",             "list of values of a dictionary"),
    # JSON and files
    "json_banao":  ("to JSON",   "json_banao(data)",      "turn a value into JSON text"),
    "json_porho":  ("from JSON", "json_porho(text)",      "read JSON text into a value"),
    "file_porho":  ("read file", 'file_porho("a.txt")',   "read a whole file as text"),
    "file_lekho":  ("write file", 'file_lekho("a.txt", "hi")', "write text into a file (replaces it)"),
    "file_jog":    ("append file", 'file_jog("a.txt", "hi")', "add text at the end of a file"),
    "file_ache":   ("file exists", 'file_ache("a.txt")',  "sotti if the file exists"),
    "ghumao":      ("sleep",     "ghumao(1)",             "wait some seconds"),
    "python":      ("python import", 'python("math")',    "use a Python library"),
    # Apps and websites
    "website":     ("web server", "dhoro site = website()",  "make a website (see be words pata)"),
    "uttor":       ("response",  'uttor("Not found", 404)', "a page answer with a status number"),
    "janala":      ("window",    'janala("My app", 400, 300)', "open a desktop window"),
}

# Methods of the things BE makes: x.method(...)
METHODS_DOC = {
    # website
    "pata":       ("site", 'site.pata("/", kaj (r) { ferot "Hi" })', "add a page; the kaj gets the request r"),
    "fileguli":   ("site", 'site.fileguli("/static", "public")', "serve the files of a folder"),
    "chalao":     ("site", "site.chalao(8000)", "start the website at http://localhost:8000 (add sotti to let others on your Wi-Fi join)"),
    "prosno":     ("request", 'r.prosno["q"]', "query values: /search?q=aam"),
    "ghor":       ("request / window", 'r.ghor["naam"]   or   w.ghor("")', "form values sent with POST / a text box in a window"),
    "ongsho":     ("request", 'r.ongsho["naam"]', 'parts of the path: "/user/:naam"'),
    "poddhoti":   ("request", "r.poddhoti", '"GET" or "POST"'),
    # window
    "lekha":      ("window", 'w.lekha("Hello")', "add a text label (lekha(x) alone turns x into text)"),
    "botam":      ("window", 'w.botam("OK", kaj () { ... })', "add a button that runs a kaj"),
    "sari":       ("window", "dhoro s = w.sari()", "a row: things added to it go side by side"),
    "pechon":     ("window / widget", 'w.pechon("#16201b")', "background color"),
    "chabi_chap": ("window", "w.chabi_chap(kaj (chabi_ti) { ... })", "run a kaj when a key is pressed"),
    "pore":       ("window", "w.pore(2, kaj () { ... })", "run a kaj after some seconds"),
    "bondho":     ("window", "w.bondho()", "close the window"),
    "bodlao":     ("widget", 'x.bodlao("new text")', "change the text of a label, button or box"),
    "man":        ("widget", "x.man()", "the text in a box (a number if it is a number)"),
    "rong":       ("widget", 'x.rong("red")', "text color"),
    "akar":       ("widget", "x.akar(24)", "text size"),
    "dane":       ("widget", "x.dane()", "move it to the right side"),
}

# Words people often type from other languages -> the BE word to use.
ENGLISH_HINTS = {
    "print": "dekhao", "echo": "dekhao", "printf": "dekhao", "println": "dekhao",
    "console": "dekhao", "cout": "dekhao", "puts": "dekhao", "show": "dekhao",
    "let": "dhoro", "var": "dhoro", "const": "dhoro",
    "if": "jodi", "then": "tahole",
    "else": "nahole", "elif": "nahole jodi", "elseif": "nahole jodi",
    "except": "nahole", "catch": "nahole",
    "while": "jotokkhon", "for": "ghuro", "loop": "ghuro", "repeat": "ghuro",
    "times": "bar", "each": "protiti", "foreach": "protiti",
    "to": "theke ... porjonto", "until": "porjonto", "step": "dhap", "range": "ghuro i = 1 theke 10",
    "break": "thamo", "continue": "agao",
    "def": "kaj", "function": "kaj", "func": "kaj", "fn": "kaj",
    "return": "ferot", "class": "shreni", "self": "ei", "this": "ei",
    "super": "upor", "import": "anao", "require": "anao", "include": "anao",
    "try": "chesta", "raise": "chhuro", "throw": "chhuro",
    "True": "sotti", "true": "sotti", "False": "mittha", "false": "mittha",
    "None": "kichuna", "null": "kichuna", "nil": "kichuna", "undefined": "kichuna",
    "and": "ebong", "or": "othoba", "not": "na", "in": "moddhe",
    "input": "jiggesh", "len": "lomba", "length": "lomba", "size": "lomba", "count": "lomba",
    "int": "shonkha", "float": "shonkha", "number": "shonkha", "parseInt": "shonkha",
    "str": "lekha", "string": "lekha", "type": "dhoron", "typeof": "dhoron",
    "append": "jukto", "push": "jukto", "add": "jukto", "pop": "bad_dao", "remove": "bad_dao",
    "max": "boro", "min": "choto", "sum": "jogfol", "sorted": "shajao", "sort": "shajao",
    "reversed": "ulta", "reverse": "ulta", "round": "gol", "sqrt": "borgomul", "abs": "poromman",
    "random": "elomelo", "randint": "elomelo", "sleep": "ghumao", "split": "bhag",
    "join": "jora", "replace": "bodlao", "upper": "boro_hater", "lower": "choto_hater",
    "strip": "parishkar", "trim": "parishkar", "keys": "chabi", "values": "man",
    "index": "kothay", "find": "kothay", "contains": "ache", "has": "ache", "now": "shomoy",
    "time": "shomoy", "open": "file_porho", "read": "file_porho", "write": "file_lekho",
    "server": "website", "route": "pata", "path": "pata", "static": "fileguli", "listen": "chalao",
    "params": "ongsho", "query": "prosno", "form": "ghor", "method": "poddhoti", "body": "lekha",
    "headers": "tottho", "status": "abostha", "response": "uttor", "window": "janala",
    "label": "lekha", "button": "botam", "entry": "ghor", "row": "sari", "color": "rong",
    "background": "pechon", "after": "pore", "close": "bondho", "setText": "bodlao", "value": "man",
}


def english_hint(word):
    """Return the BE word for a common English/Python/JS word, or None."""
    return ENGLISH_HINTS.get(word)
