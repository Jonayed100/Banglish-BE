# 03_calculator.be - a small calculator

kaj hishab(a, chinho, b) {
    jodi chinho == "+" { ferot a + b }
    jodi chinho == "-" { ferot a - b }
    jodi chinho == "*" { ferot a * b }
    jodi chinho == "/" {
        jodi b == 0 { chhuro "Can't divide by zero" }
        ferot a / b
    }
    chhuro "Unknown sign: {chinho}"
}

dhoro a = jiggesh("First number: ")
dhoro chinho = jiggesh("Sign (+ - * /): ")
dhoro b = jiggesh("Second number: ")

chesta {
    dekhao "{a} {chinho} {b} = {hishab(a, chinho, b)}"
} nahole bhul {
    dekhao "Sorry: {bhul}"
}
