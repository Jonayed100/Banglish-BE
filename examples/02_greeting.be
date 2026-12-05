# 02_greeting.be - ask a question and answer it

dhoro naam = jiggesh("What is your name? ")
dhoro jonmo = jiggesh("Which year were you born? ")
dhoro boyosh = 2026 - jonmo

dekhao "Hello {naam}!"
jodi boyosh >= 18 {
    dekhao "You are {boyosh}. You can vote."
} nahole {
    dekhao "You are {boyosh}. You can vote in {18 - boyosh} years."
}
