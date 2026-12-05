# BE cheat sheet

Every BE word on one page. In the terminal: `./be words` or `./be words <word>`.

## Keywords

One spelling each, always small letters.

### Basics

| BE | Meaning | Example |
|---|---|---|
| `dhoro` | make a new variable | `dhoro naam = "Rahim"` |
| `dekhao` | show something on the screen | `dekhao "Hello"` |

### Decisions

| BE | Meaning | Example |
|---|---|---|
| `jodi` | if (make a decision) | `jodi boyosh >= 18 { ... }` |
| `tahole` | then (optional, after jodi) | `jodi x > 5 tahole { ... }` |
| `nahole` | otherwise / else | `} nahole { ... }` |
| `ebong` | and | `jodi x > 0 ebong x < 10 { ... }` |
| `othoba` | or | `jodi din == "Shuk" othoba din == "Shoni" { ... }` |
| `na` | not | `jodi na pass { ... }` |
| `moddhe` | is inside | `jodi "aam" moddhe fruits { ... }` |

### Loops

| BE | Meaning | Example |
|---|---|---|
| `ghuro` | loop (repeat) | `ghuro 3 bar { ... }` |
| `bar` | times (used with ghuro) | `ghuro 3 bar { ... }` |
| `theke` | from | `ghuro i = 1 theke 10 { ... }` |
| `porjonto` | up to (optional, after theke) | `ghuro i = 1 theke 10 porjonto { ... }` |
| `dhap` | step size of a loop | `ghuro i = 0 theke 10 dhap 2 { ... }` |
| `protiti` | for each item | `protiti fol fruits theke { ... }` |
| `jotokkhon` | repeat while something is true | `jotokkhon x < 10 { ... }` |
| `thamo` | stop the loop now | `thamo` |
| `agao` | skip to the next round | `agao` |

### Functions

| BE | Meaning | Example |
|---|---|---|
| `kaj` | make a function | `kaj jog(a, b) { ferot a + b }` |
| `ferot` | give a value back | `ferot a + b` |

### Classes

| BE | Meaning | Example |
|---|---|---|
| `shreni` | make a class | `shreni Manush { ... }` |
| `ei` | this object (inside a class) | `ei.naam = naam` |
| `upor` | the parent class | `upor.shuru(naam)` |

### Values

| BE | Meaning | Example |
|---|---|---|
| `sotti` | true / yes | `dhoro pass = sotti` |
| `mittha` | false / no | `dhoro pass = mittha` |
| `kichuna` | nothing / empty value | `dhoro result = kichuna` |

### Files and errors

| BE | Meaning | Example |
|---|---|---|
| `anao` | use another .be file | `anao "helper.be"` |
| `chesta` | try something that may fail | `chesta { ... } nahole bhul { ... }` |
| `chhuro` | raise your own error | `chhuro "Not allowed"` |

## Built-in functions

For lists and text you can also write them as methods: `fruits.jukto("aam")` is the same as `jukto(fruits, "aam")`.

### Core

| BE | English | Example | What it does |
|---|---|---|---|
| `lomba` | len | `lomba(x)` | how many items / letters |
| `jiggesh` | input | `jiggesh("Question? ")` | ask the user to type something |
| `shonkha` | number | `shonkha("42")` | turn text into a number |
| `lekha` | text | `lekha(42)` | turn anything into text |
| `dhoron` | type | `dhoron(x)` | what kind of value x is |
| `ache` | contains | `ache(fruits, "aam")` | sotti if the item is inside |
| `shomoy` | now | `shomoy()` | today's date and time as text |

### Lists and text

| BE | English | Example | What it does |
|---|---|---|---|
| `jukto` | append | `jukto(fruits, "kola")` | add an item to the end of a list |
| `bad_dao` | pop/remove | `bad_dao(fruits)` | remove an item (last one, or at a position) |
| `jogfol` | sum | `jogfol([1, 2, 3])` | add all numbers in a list |
| `shajao` | sort | `shajao(numbers)` | a sorted copy (add sotti for big-to-small) |
| `ulta` | reverse | `ulta(x)` | a reversed copy of a list or text |
| `bhag` | split | `bhag("a,b", ",")` | cut text into a list |
| `jora` | join | `jora(list, ", ")` | join a list into one text |
| `bodlao` | replace | `bodlao(text, "a", "b")` | replace part of a text |
| `boro_hater` | upper | `boro_hater("hi")` | CAPITAL LETTERS |
| `choto_hater` | lower | `choto_hater("HI")` | small letters |
| `parishkar` | strip | `parishkar("  hi  ")` | remove spaces at both ends |
| `kothay` | find | `kothay(fruits, "aam")` | position of an item (-1 if not found) |

### Math

| BE | English | Example | What it does |
|---|---|---|---|
| `elomelo` | random | `elomelo(1, 6)` | a random whole number between two numbers |
| `gol` | round | `gol(3.567, 1)` | round a number |
| `boro` | max | `boro(3, 9, 2)` | the biggest value |
| `choto` | min | `choto(3, 9, 2)` | the smallest value |
| `borgomul` | sqrt | `borgomul(16)` | square root |
| `poromman` | abs | `poromman(-5)` | value without the minus sign |

### Dictionaries

| BE | English | Example | What it does |
|---|---|---|---|
| `chabi` | keys | `chabi(info)` | list of keys of a dictionary |
| `man` | values | `man(info)` | list of values of a dictionary |

### JSON, files and more

| BE | English | Example | What it does |
|---|---|---|---|
| `json_banao` | to JSON | `json_banao(data)` | turn a value into JSON text |
| `json_porho` | from JSON | `json_porho(text)` | read JSON text into a value |
| `file_porho` | read file | `file_porho("a.txt")` | read a whole file as text |
| `file_lekho` | write file | `file_lekho("a.txt", "hi")` | write text into a file (replaces it) |
| `file_jog` | append file | `file_jog("a.txt", "hi")` | add text at the end of a file |
| `file_ache` | file exists | `file_ache("a.txt")` | sotti if the file exists |
| `ghumao` | sleep | `ghumao(1)` | wait some seconds |
| `python` | python import | `python("math")` | use a Python library |

### Apps and websites

| BE | English | Example | What it does |
|---|---|---|---|
| `janala` | window | `janala("My app", 400, 300)` | open a desktop window |
| `website` | web server | `dhoro site = website()` | make a website (see be words pata) |
| `uttor` | response | `uttor("Not found", 404)` | a page answer with a status number |

## Methods of websites and windows

| Method | Used on | Example | What it does |
|---|---|---|---|
| `pata` | site | `site.pata("/", kaj (r) { ferot "Hi" })` | add a page; the kaj gets the request r |
| `fileguli` | site | `site.fileguli("/static", "public")` | serve the files of a folder |
| `chalao` | site | `site.chalao(8000)` | start the website at http://localhost:8000 (add sotti to let others on your Wi-Fi join) |
| `prosno` | request | `r.prosno["q"]` | query values: /search?q=aam |
| `ghor` | request / window | `r.ghor["naam"]   or   w.ghor("")` | form values sent with POST / a text box in a window |
| `ongsho` | request | `r.ongsho["naam"]` | parts of the path: "/user/:naam" |
| `poddhoti` | request | `r.poddhoti` | "GET" or "POST" |
| `lekha` | window | `w.lekha("Hello")` | add a text label (lekha(x) alone turns x into text) |
| `botam` | window | `w.botam("OK", kaj () { ... })` | add a button that runs a kaj |
| `sari` | window | `dhoro s = w.sari()` | a row: things added to it go side by side |
| `pechon` | window / widget | `w.pechon("#16201b")` | background color |
| `chabi_chap` | window | `w.chabi_chap(kaj (chabi_ti) { ... })` | run a kaj when a key is pressed |
| `pore` | window | `w.pore(2, kaj () { ... })` | run a kaj after some seconds |
| `bondho` | window | `w.bondho()` | close the window |
| `bodlao` | widget | `x.bodlao("new text")` | change the text of a label, button or box |
| `man` | widget | `x.man()` | the text in a box (a number if it is a number) |
| `rong` | widget | `x.rong("red")` | text color |
| `akar` | widget | `x.akar(24)` | text size |
| `dane` | widget | `x.dane()` | move it to the right side |

## Symbols

| Symbol | Meaning |
|---|---|
| `+ - * / %` | add, subtract, multiply, divide, remainder |
| `== !=` | equal, not equal |
| `< > <= >=` | smaller, bigger, smaller or equal, bigger or equal |
| `= += -= *= /=` | give a value, add to, take from, multiply by, divide by |
| `{ }` | a block of code, or a dictionary |
| `[ ]` | a list, or a position in a list |
| `"Hi {naam}"` | put a value inside text |
| `#` | a comment (BE ignores the rest of the line) |

## Error codes

Run `./be explain <code>` for a wrong and a right example.

| Code | Meaning |
|---|---|
| E01 | Not a BE word |
| E02 | A block is not closed |
| E03 | Text is not closed |
| E04 | Extra } |
| E05 | Name does not exist yet |
| E06 | Use dhoro for a new variable |
| E07 | thamo or agao outside a loop |
| E08 | ferot outside a kaj |
| E09 | Wrong number of inputs |
| E10 | Wrong kind of value |
| E11 | Position is outside the list |
| E12 | Key not found in the dictionary |
| E13 | Dividing by zero |
| E14 | This is not a function |
| E15 | Unknown field or method |
| E16 | Something is missing here |
| E17 | Compare one thing at a time |
| E18 | Use == to compare |
| E19 | File not found |
| E20 | Error raised with chhuro |
| E21 | A function called itself too many times |
| E22 | BE uses { } for blocks |
| E23 | No more input |
| E24 | Text is not a number |
| E25 | This name is a BE keyword |
| E26 | The program ran too long |
