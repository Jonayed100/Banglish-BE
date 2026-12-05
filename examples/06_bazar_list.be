# 06_bazar_list.be - a shopping list with prices

dhoro bazar = {"chal": 80, "dal": 120, "tel": 190, "alu": 40}
dhoro total = 0

protiti jinish bazar theke {
    dhoro dam = bazar[jinish]
    dekhao "{jinish}: {dam} taka"
    total += dam
}
dekhao "Total: {total} taka"
dekhao "Most expensive: {boro(man(bazar))} taka"
