# BE dynamic runtime: one variable can hold different value types.
dhoro value = 42
dekhao value, dhoron(value)
value = "Banglish"
dekhao value, dhoron(value)
value = sotti
dekhao value, dhoron(value)

# Safe runtime inspection
dhoro profile = {"name": "Ari", "score": 95}
dekhao ache(profile, "name")
dekhao ache(profile, "email")
dekhao ache(["BE", "Python"], 1)
dekhao ache("Banglish", 3)
