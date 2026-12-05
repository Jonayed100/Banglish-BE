shreni BankHisab {
    kaj shuru(malik, taka) {
        ei.malik = malik
        ei.taka = taka
    }
    kaj joma(poriman) {
        ei.taka = ei.taka + poriman
    }
    kaj tolo(poriman) {
        jodi poriman > ei.taka {
            dekhao "Not enough money"
            ferot
        }
        ei.taka = ei.taka - poriman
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
