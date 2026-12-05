# 10_use_helper.be - use kaj from another file with anao

anao "09_helper.be"

dhoro marks = [70, 85, 90, 64]
dekhao "Average: {gor(marks)}"
protiti m marks theke {
    dekhao "{m}  {tara(gol(m / 10))}"
}
