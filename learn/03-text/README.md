# Lesson 3: Text with { } - put values inside text

How to build sentences from variables.

**Shohoj kothay:** Lekhar moddhe { } dile, tar bhitorer value boshe jay.

## Example

```be
dhoro naam = "Karim"
dhoro taka = 500
dekhao "Amar naam {naam}."
dekhao "Ami {taka} taka pelam."
dekhao "Double hole {taka * 2} taka."
dekhao "Or join with +: " + naam
```

## Remember

- Inside text, {name} is replaced by the value of name.
- You can do math inside { }: {taka * 2}.
- + also joins text: "Hi " + naam.
- To show a real { in text, write \{.

## Your task

Use the variables to print the 3 lines below. Use { } inside the text.

Your program must print exactly:

    Amar naam Rina.
    Ami Dhaka te thaki.
    Next year I will be 22.

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 3
```
