# Lesson 13: shreni - make your own kind of object
# Read README.md in this folder first.
# Check your answer:  ./be check 13

shreni BankHisab {
    kaj shuru(malik, taka) {
        ei.malik = malik
        ei.taka = taka
    }
    kaj joma(poriman) {
        # TODO: add poriman to ei.taka
    }
    kaj tolo(poriman) {
        # TODO: if poriman > ei.taka, dekhao "Not enough money" and ferot
        # TODO: otherwise take poriman out of ei.taka
    }
    kaj report() {
        dekhao "{ei.malik} has {ei.taka} taka"
    }
}

dhoro h = BankHisab("Rina", 1000)
h.report()
h.joma(500)
h.report()
h.tolo(5000)
h.tolo(200)
h.report()
