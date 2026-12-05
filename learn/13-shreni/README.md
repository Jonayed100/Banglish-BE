# Lesson 13: shreni - make your own kind of object

How to group data and kaj together in a class.

**Shohoj kothay:** shreni holo ekta chhach (template). Tar theke onek object banano jay.

## Example

```be
shreni Biral {
    kaj shuru(naam) {          # runs when you make a new Biral
        ei.naam = naam         # ei means "this object"
        ei.khushi = 5
    }
    kaj khao() {
        ei.khushi = ei.khushi + 1
        dekhao "{ei.naam} is happy: {ei.khushi}"
    }
}
dhoro mini = Biral("Mini")
mini.khao()                    # Mini is happy: 6
```

## Remember

- shreni Name { } makes a class. Class names usually start with a capital letter.
- kaj shuru(...) runs when you make an object: Biral("Mini").
- ei.field is a value inside the object.
- A class can grow from another: shreni Bagh theke Biral { }  (upor.shuru(...) calls the parent).

## Your task

Finish the BankHisab class so the program prints the lines below. tolo (withdraw) must print "Not enough money" and change nothing when the amount is too big.

Your program must print exactly:

    Rina has 1000 taka
    Rina has 1500 taka
    Not enough money
    Rina has 1300 taka

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 13
```
