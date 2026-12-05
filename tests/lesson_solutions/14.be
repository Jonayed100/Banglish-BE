kaj bhag_koro(a, b) {
    jodi b == 0 {
        chhuro "Can't divide by zero"
    }
    ferot a / b
}

chesta {
    dekhao bhag_koro(10, 2)
    dekhao bhag_koro(5, 0)
    dekhao "never printed"
} nahole bhul {
    dekhao "Problem: {bhul}"
}

chesta {
    dekhao shonkha("abc")
} nahole bhul {
    dekhao "Problem: {bhul}"
}

dekhao "Program keeps running!"
