# 05_guess_game.be - guess the secret number

dhoro gopon = elomelo(1, 20)
dhoro chesta_bar = 0
dekhao "I am thinking of a number from 1 to 20."

jotokkhon sotti {
    dhoro guess = jiggesh("Your guess: ")
    chesta_bar += 1
    jodi guess == gopon {
        dekhao "Correct! You found it in {chesta_bar} tries."
        thamo
    } nahole jodi guess < gopon {
        dekhao "Bigger!"
    } nahole {
        dekhao "Smaller!"
    }
}
