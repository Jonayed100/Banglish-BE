# Lesson 8: ghuro - repeat with a loop

How to repeat code a number of times, or count from one number to another.

**Shohoj kothay:** ghuro mane ghora. Eki kaj bar bar korte ghuro use koro.

## Example

```be
ghuro 3 bar {
    dekhao "Hip hip hooray!"
}

ghuro i = 1 theke 5 {
    dekhao i            # 1 2 3 4 5 (5 is included)
}

ghuro i = 10 theke 0 dhap -5 {
    dekhao i            # 10 5 0
}
```

## Remember

- ghuro 3 bar { } repeats 3 times.
- ghuro i = 1 theke 5 { } counts 1, 2, 3, 4, 5. Both ends are included.
- dhap sets the step: dhap 2 counts 1, 3, 5 ...

## Your task

Print "Hooray!" 3 times with ghuro ... bar. Then print the times table of 5, from 5 x 1 to 5 x 10.

Your program must print exactly:

    Hooray!
    Hooray!
    Hooray!
    5 x 1 = 5
    5 x 2 = 10
    5 x 3 = 15
    5 x 4 = 20
    5 x 5 = 25
    5 x 6 = 30
    5 x 7 = 35
    5 x 8 = 40
    5 x 9 = 45
    5 x 10 = 50

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 8
```
