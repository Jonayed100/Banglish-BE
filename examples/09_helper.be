# 09_helper.be - functions that other files can use with anao

kaj gor(list) {
    jodi lomba(list) == 0 { ferot 0 }
    ferot jogfol(list) / lomba(list)
}

kaj tara(n) {
    ferot "*" * n
}
