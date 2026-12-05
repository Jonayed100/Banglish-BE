# Lesson 7: ebong, othoba, na - combine conditions

How to check two things at once.

**Shohoj kothay:** ebong = duto-i thik hote hobe. othoba = jekono ekta thik holei hobe. na = ulta.

## Example

```be
dhoro boyosh = 25
dhoro license = sotti
jodi boyosh >= 18 ebong license {
    dekhao "You can drive"
}
jodi boyosh < 13 othoba boyosh > 60 {
    dekhao "Half price ticket"
}
jodi na license {
    dekhao "Get a license first"
}
```

## Remember

- sotti means true, mittha means false.
- a ebong b: both must be sotti.
- a othoba b: one of them is enough.
- na a: turns sotti into mittha, and mittha into sotti.

## Your task

Use the variables to print the 3 lines below. Use ebong in the first jodi, othoba in the second and na in the third.

Your program must print exactly:

    You can enter.
    Weekend!
    Let's play outside.

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 7
```
