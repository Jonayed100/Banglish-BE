# Lesson 14: chesta / chhuro - handle errors

How to keep your program running when something goes wrong.

**Shohoj kothay:** chesta mane 'cheshta koro'. Bhul hole program na theme nahole er bhitor chole jay.

## Example

```be
chesta {
    dhoro x = shonkha("abc")      # this fails
    dekhao "never printed"
} nahole bhul {
    dekhao "Problem: {bhul}"
}

kaj boyosh_check(b) {
    jodi b < 0 {
        chhuro "Age can't be negative"
    }
    ferot b
}
```

## Remember

- Code that may fail goes inside chesta { }.
- If it fails, BE jumps to nahole bhul { }. bhul holds the error message.
- chhuro "message" makes your own error.

## Your task

Finish bhag_koro so it uses chhuro when b is 0. Then catch the errors so the program prints the lines below and keeps running.

Your program must print exactly:

    5
    Problem: Can't divide by zero
    Problem: Can't turn the text "abc" into a number.
    Program keeps running!

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 14
```
