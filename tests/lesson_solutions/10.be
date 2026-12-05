dhoro bazar = ["chal", "dal", "tel"]
bazar.jukto("alu")
dekhao "Items: {lomba(bazar)}"
dekhao "First: {bazar[0]}"
dekhao "Last: {bazar[-1]}"
dhoro n = 1
protiti item bazar theke {
    dekhao "{n}. {item}"
    n = n + 1
}
