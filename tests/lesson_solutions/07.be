dhoro boyosh = 20
dhoro ticket = sotti
dhoro din = "Shukrobar"
dhoro brishti = mittha
jodi boyosh >= 18 ebong ticket {
    dekhao "You can enter."
}
jodi din == "Shukrobar" othoba din == "Shonibar" {
    dekhao "Weekend!"
}
jodi na brishti {
    dekhao "Let's play outside."
}
