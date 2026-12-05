# Lesson 5: jiggesh - ask the user a question

How to read what the user types.

**Shohoj kothay:** jiggesh mane jiggesh kora. User ja type kore, ta tomar variable e ashe.

## Example

```be
dhoro naam = jiggesh("What is your name? ")
dekhao "Hello {naam}!"
dhoro boyosh = jiggesh("How old are you? ")
dekhao "In 10 years you will be {boyosh + 10}."
```

## Remember

- jiggesh shows the question and waits for the user to type and press Enter.
- If the user types a number, you get a number, so you can do math with it.
- If the user types words, you get text.

## Your task

Ask for the name and the birth year, then print the two lines below. (When you check, BE types "Rina" and "2005" for you.)

Your program must print exactly:

    Your name? Rina
    Birth year? 2005
    Hello Rina!
    In 2026 you will be 21.

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 5
```

When checking, BE types these answers for you (from `input.txt`):

    Rina
    2005
