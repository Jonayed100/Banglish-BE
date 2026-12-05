# Lesson 14: chesta / chhuro - handle errors
# Read README.md in this folder first.
# Check your answer:  ./be check 14

kaj bhag_koro(a, b) {
    # TODO: jodi b == 0 { chhuro "Can't divide by zero" }
    ferot a / b
}

# TODO: put the next 3 lines inside chesta { } nahole bhul { dekhao "Problem: {bhul}" }
dekhao bhag_koro(10, 2)
dekhao bhag_koro(5, 0)
dekhao "never printed"

# TODO: also catch this one the same way
dekhao shonkha("abc")

dekhao "Program keeps running!"
