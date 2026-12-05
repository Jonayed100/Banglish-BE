# Lesson 6: jodi / nahole - make decisions

How to run code only when something is true.

**Shohoj kothay:** jodi mane 'if'. Shorto thik hole { } er bhitor cholbe, na hole nahole er bhitor.

## Example

```be
dhoro taka = 300
jodi taka >= 500 {
    dekhao "Pizza khabo"
} nahole jodi taka >= 200 {
    dekhao "Burger khabo"
} nahole {
    dekhao "Bari giye khabo"
}
```

## Remember

- Compare with == (equal), != (not equal), < > <= >=.
- One = gives a value. Two == compares. jodi x == 5 { ... }
- nahole jodi checks another condition. nahole (alone) runs if nothing else matched.
- Code inside { } is pushed in with 4 spaces so it is easy to read.

## Your task

marks is 72. Print the grade: 80 or more is A+, 70 or more is A, 60 or more is B, otherwise C. Then, in a second jodi, print Pass if marks is 33 or more.

Your program must print exactly:

    Grade: A
    Pass

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 6
```
