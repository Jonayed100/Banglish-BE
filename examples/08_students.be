# 08_students.be - classes: students and their results

shreni Manush {
    kaj shuru(naam) {
        ei.naam = naam
    }
    kaj porichoy() {
        ferot "Ami {ei.naam}"
    }
}

shreni Chhatro theke Manush {
    kaj shuru(naam, marks) {
        upor.shuru(naam)
        ei.marks = marks
    }
    kaj grade() {
        jodi ei.marks >= 80 { ferot "A+" }
        jodi ei.marks >= 70 { ferot "A" }
        jodi ei.marks >= 60 { ferot "B" }
        ferot "C"
    }
    kaj porichoy() {
        ferot upor.porichoy() + ", grade {ei.grade()}"
    }
}

dhoro class_list = [Chhatro("Rina", 88), Chhatro("Karim", 72), Chhatro("Sumi", 65)]
protiti c class_list theke {
    dekhao c.porichoy()
}
