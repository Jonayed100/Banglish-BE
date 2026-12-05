# Lesson 9: jotokkhon - repeat while something is true

How to loop when you don't know how many times, and how to stop with thamo.

**Shohoj kothay:** jotokkhon mane 'joto khon'. Shorto thik thaka porjonto ghurte thakbe.

## Example

```be
dhoro taka = 100
jotokkhon taka > 0 {
    dekhao "Taka left: {taka}"
    taka = taka - 30
}

dhoro n = 1
jotokkhon sotti {
    jodi n * n > 50 {
        thamo          # stop the loop now
    }
    n = n + 1
}
dekhao n
```

## Remember

- The loop runs again and again while the condition is sotti.
- Change something inside the loop, or it never ends!
- thamo stops the loop. agao skips to the next round.

## Your task

You save 500 taka every month. Use jotokkhon to print each month until you have 2000. Then find the first number that can be divided by both 5 and 7 (use jotokkhon sotti and thamo).

Your program must print exactly:

    Month 1: 500
    Month 2: 1000
    Month 3: 1500
    Month 4: 2000
    Saved 2000 in 4 months.
    First number divisible by 5 and 7: 35

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 9
```
