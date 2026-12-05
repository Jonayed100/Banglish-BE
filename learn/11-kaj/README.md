# Lesson 11: kaj - make your own functions

How to give a name to some code, give it inputs and get an answer back with ferot.

**Shohoj kothay:** kaj holo nijer banano command. Ekbar likho, bar bar use koro.

## Example

```be
kaj jog(a, b) {
    ferot a + b
}
dekhao jog(2, 3)            # 5

kaj salam(naam, somoy = "shokal") {
    dekhao "Shubho {somoy}, {naam}!"
}
salam("Rina")               # Shubho shokal, Rina!
salam("Karim", "ratri")     # Shubho ratri, Karim!
```

## Remember

- The inputs go inside ( ). Use them like variables.
- ferot gives an answer back to where the kaj was used.
- An input with = has a default value, so you can leave it out.
- You can use a kaj before or after the line where it is written.

## Your task

Write kaj borgo(n) that gives back n * n, and kaj shubhechha(naam, somoy = "shokal") that prints a greeting. Make the output below.

Your program must print exactly:

    25
    144
    Shubho shokal, Rina!
    Shubho ratri, Karim!

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 11
```
