# Lesson 12: Dictionaries - values with names

How to keep information as key: value pairs.

**Shohoj kothay:** Dictionary te protiti value er ekta naam (key) thake, jemon ekta form.

## Example

```be
dhoro manush = {"naam": "Karim", "boyosh": 30}
dekhao manush["naam"]           # Karim
manush["boyosh"] = 31           # change a value
manush["shohor"] = "Khulna"     # add a new key
protiti key manush theke {
    dekhao "{key}: {manush[key]}"
}
```

## Remember

- Make a dictionary with { key: value, key: value }.
- Get a value with dict["key"]. Set one the same way.
- protiti goes through the keys. chabi(d) gives the keys, man(d) the values.

## Your task

Change the marks to 90, add "school": "NSU", then print the lines below.

Your program must print exactly:

    Naam: Rina
    Marks: 90
    naam = Rina
    roll = 7
    marks = 90
    school = NSU

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 12
```
