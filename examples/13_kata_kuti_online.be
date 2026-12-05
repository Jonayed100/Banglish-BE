# 13_kata_kuti_online.be - Kata-Kuti (tic-tac-toe) for 2 players online
#
# Run:   ./be run examples/13_kata_kuti_online.be
# Play:  you open http://localhost:8000
#        your friend on the same Wi-Fi opens the address BE prints
#        ("Others on your Wi-Fi can open: ...")
# The page refreshes by itself, so you see your friend's move.

dhoro site = website()

# ---------------------------------------------------------------- the game
dhoro ghor = ["", "", "", "", "", "", "", "", ""]      # the 9 boxes
dhoro pala = "X"                                       # whose turn it is
dhoro jitlo = ""                                       # "X", "O", "draw" or ""
dhoro khelowar = {"X": "", "O": ""}                    # player names
dhoro score = {"X": 0, "O": 0, "draw": 0}

dhoro line_gulo = [[0, 1, 2], [3, 4, 5], [6, 7, 8],
                   [0, 3, 6], [1, 4, 7], [2, 5, 8],
                   [0, 4, 8], [2, 4, 6]]

kaj bijoyi_khojo() {
    protiti l line_gulo theke {
        dhoro a = ghor[l[0]]
        jodi a != "" ebong a == ghor[l[1]] ebong a == ghor[l[2]] {
            ferot a
        }
    }
    jodi na ("" moddhe ghor) {
        ferot "draw"
    }
    ferot ""
}

kaj onno(chinho) {
    jodi chinho == "X" { ferot "O" }
    ferot "X"
}

kaj notun_khela() {
    ghor = ["", "", "", "", "", "", "", "", ""]
    jitlo = ""
    pala = "X"
}

# ----------------------------------------------------------- the web pages
kaj rong(chinho) {
    jodi chinho == "X" { ferot "#f42a41" }
    ferot "#1fbf75"
}

kaj page(title, body, refresh) {
    dhoro meta = ""
    jodi refresh != "" {
        meta = "<meta http-equiv='refresh' content='" + refresh + "'>"
    }
    ferot "<!doctype html><html><head><meta charset='utf-8'>"
        + "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        + meta + "<title>" + title + "</title></head>"
        + "<body style='font-family:sans-serif;background:#0d1411;color:#e6efe9;text-align:center;padding:20px'>"
        + body + "</body></html>"
}

kaj jao(thikana) {
    ferot page("Kata-Kuti", "<p>Loading...</p>", "0; url=" + thikana)
}

kaj board_html(ami) {
    dhoro html = "<table style='margin:20px auto;border-collapse:collapse'>"
    ghuro row = 0 theke 2 {
        html += "<tr>"
        ghuro col = 0 theke 2 {
            dhoro i = row * 3 + col
            dhoro chinho = ghor[i]
            dhoro style = "width:90px;height:90px;border:3px solid #2c4a3a;font-size:56px;font-weight:bold;text-align:center"
            jodi chinho == "" ebong ami == pala ebong jitlo == "" {
                html += "<td style='" + style + "'><a href='/chal?ami=" + ami + "&ghor=" + i
                    + "' style='display:block;height:90px;text-decoration:none'>&nbsp;</a></td>"
            } nahole {
                html += "<td style='" + style + ";color:" + rong(chinho) + "'>" + chinho + "</td>"
            }
        }
        html += "</tr>"
    }
    ferot html + "</table>"
}

kaj score_html() {
    ferot "<p>" + khelowar["X"] + " (X): <b>" + score["X"] + "</b> &nbsp; "
        + khelowar["O"] + " (O): <b>" + score["O"] + "</b> &nbsp; Draw: <b>" + score["draw"] + "</b></p>"
}

# Home: enter your name and pick X or O
site.pata("/", kaj (r) {
    dhoro body = "<h1>Kata-Kuti Online</h1><p>Tic-tac-toe for two players, written in BE.</p>"
    jodi khelowar["X"] != "" ebong khelowar["O"] != "" {
        body += "<p>" + khelowar["X"] + " and " + khelowar["O"] + " are playing.</p>"
            + "<p><a style='color:#1fbf75' href='/khela'>Watch the game</a></p>"
            + "<p><a style='color:#93a89c' href='/reset'>Start over with new players</a></p>"
        ferot page("Kata-Kuti", body, "")
    }
    body += "<form action='/join' style='margin-top:30px'>"
        + "<input name='naam' placeholder='Your name' required maxlength='20' "
        + "style='padding:10px;font-size:18px;border-radius:8px;border:0'><br><br>"
    protiti chinho ["X", "O"] theke {
        jodi khelowar[chinho] == "" {
            body += "<button name='pala' value='" + chinho + "' style='padding:10px 22px;font-size:18px;"
                + "border:0;border-radius:8px;margin:4px;background:" + rong(chinho) + ";color:white'>"
                + "Play as " + chinho + "</button>"
        } nahole {
            body += "<p>" + khelowar[chinho] + " is " + chinho + ".</p>"
        }
    }
    ferot page("Kata-Kuti", body + "</form>", "")
})

# Join the game as X or O
site.pata("/join", kaj (r) {
    jodi na ache(r.prosno, "pala") othoba na ache(r.prosno, "naam") {
        ferot jao("/")
    }
    dhoro chinho = r.prosno["pala"]
    dhoro naam = parishkar(lekha(r.prosno["naam"]))
    jodi chinho != "X" ebong chinho != "O" {
        ferot jao("/")
    }
    jodi naam == "" {
        naam = "Player " + chinho
    }
    jodi khelowar[chinho] != "" {
        ferot page("Taken", "<h2>" + chinho + " is already taken.</h2><p><a style='color:#1fbf75' href='/'>Back</a></p>", "")
    }
    khelowar[chinho] = bodlao(bodlao(naam, "<", ""), ">", "")
    ferot jao("/khela?ami=" + chinho)
})

# The game page (it refreshes every 2 seconds)
site.pata("/khela", kaj (r) {
    dhoro ami = ""
    jodi ache(r.prosno, "ami") {
        ami = r.prosno["ami"]
    }
    dhoro body = "<h1>Kata-Kuti Online</h1>" + score_html() + board_html(ami)
    jodi jitlo == "draw" {
        body += "<h2>It's a draw!</h2>"
    } nahole jodi jitlo != "" {
        body += "<h2 style='color:" + rong(jitlo) + "'>" + khelowar[jitlo] + " (" + jitlo + ") wins!</h2>"
    } nahole jodi khelowar[onno(ami)] == "" ebong ami != "" {
        body += "<h2>Waiting for a second player...</h2><p>Ask your friend to open this website.</p>"
    } nahole jodi ami == pala {
        body += "<h2 style='color:" + rong(ami) + "'>Your turn, " + khelowar[ami] + "!</h2>"
    } nahole {
        body += "<h2>Waiting for " + khelowar[pala] + " (" + pala + ")...</h2>"
    }
    jodi jitlo != "" {
        body += "<p><a style='color:#1fbf75;font-size:20px' href='/notun?ami=" + ami + "'>Play again</a></p>"
    }
    dhoro refresh = "2"
    jodi ami == pala ebong jitlo == "" ebong khelowar[onno(ami)] != "" {
        refresh = ""          # your turn: no need to refresh
    }
    ferot page("Kata-Kuti", body, refresh)
})

# Make a move
site.pata("/chal", kaj (r) {
    jodi na ache(r.prosno, "ami") othoba na ache(r.prosno, "ghor") {
        ferot jao("/khela")
    }
    dhoro ami = r.prosno["ami"]
    dhoro i = r.prosno["ghor"]
    jodi jitlo == "" ebong ami == pala ebong dhoron(i) == "number" ebong i >= 0 ebong i <= 8 {
        jodi ghor[i] == "" {
            ghor[i] = ami
            jitlo = bijoyi_khojo()
            jodi jitlo != "" {
                score[jitlo] += 1
            } nahole {
                pala = onno(ami)
            }
        }
    }
    ferot jao("/khela?ami=" + ami)
})

# Play again with the same players
site.pata("/notun", kaj (r) {
    jodi jitlo != "" {
        notun_khela()
    }
    dhoro ami = ""
    jodi ache(r.prosno, "ami") {
        ami = r.prosno["ami"]
    }
    ferot jao("/khela?ami=" + ami)
})

# Start over with new players
site.pata("/reset", kaj (r) {
    notun_khela()
    khelowar = {"X": "", "O": ""}
    score = {"X": 0, "O": 0, "draw": 0}
    ferot jao("/")
})

# sotti = phones and computers on the same Wi-Fi can join too
site.chalao(8000, sotti)
