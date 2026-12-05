# Lesson 10: Lists - many values in one variable

How to keep many values in order, add to them and go through each one.

**Shohoj kothay:** List holo ekta line e onek jinish. Position shuru hoy 0 theke.

## Example

```be
dhoro fol = ["aam", "kola"]
fol.jukto("lichu")          # add to the end (same as jukto(fol, "lichu"))
dekhao fol                  # ["aam", "kola", "lichu"]
dekhao fol[0]               # aam   (first item is position 0)
dekhao lomba(fol)           # 3
protiti f fol theke {
    dekhao "I like {f}"
}
```

## Remember

- Make a list with [ ] and commas.
- list[0] is the first item. list[-1] is the last item.
- jukto adds an item. lomba tells how many items.
- protiti x list theke { } runs once for each item.

## Your task

Add "alu" to the bazar list, then print the lines below. Number the items with a counter.

Your program must print exactly:

    Items: 4
    First: chal
    Last: alu
    1. chal
    2. dal
    3. tel
    4. alu

## Check your answer

Write your code in `exercise.be`, save, then run:

```
./be check 10
```
