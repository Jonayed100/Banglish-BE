dhoro joma = 0
dhoro mash = 0
jotokkhon joma < 2000 {
    mash = mash + 1
    joma = joma + 500
    dekhao "Month {mash}: {joma}"
}
dekhao "Saved {joma} in {mash} months."
dhoro n = 1
jotokkhon sotti {
    jodi n % 5 == 0 ebong n % 7 == 0 {
        thamo
    }
    n = n + 1
}
dekhao "First number divisible by 5 and 7: {n}"
