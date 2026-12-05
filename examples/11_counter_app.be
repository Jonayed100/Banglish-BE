# 11_counter_app.be - a desktop app with a window, buttons and a text box
# Run:  ./be run examples/11_counter_app.be   (a window opens)

dhoro w = janala("BE Counter", 360, 260)
w.pechon("#16201b")

dhoro shonkha_lekha = w.lekha("0")
shonkha_lekha.akar(40)
shonkha_lekha.rong("#7CFC9A")

dhoro gona = 0
kaj dekhao_gona() {
    shonkha_lekha.bodlao(gona)
}

dhoro sari_ti = w.sari()
sari_ti.botam("+1", kaj () {
    gona += 1
    dekhao_gona()
})
sari_ti.botam("-1", kaj () {
    gona -= 1
    dekhao_gona()
})
sari_ti.botam("Reset", kaj () {
    gona = 0
    dekhao_gona()
})

dhoro naam_ghor = w.ghor("Your name")
dhoro salam = w.lekha("")
w.botam("Say hello", kaj () {
    salam.bodlao("Hello, {naam_ghor.man()}!")
})

# arrow keys work too
w.chabi_chap(kaj (chabi_ti) {
    jodi chabi_ti == "up" { gona += 1 }
    jodi chabi_ti == "down" { gona -= 1 }
    dekhao_gona()
})
