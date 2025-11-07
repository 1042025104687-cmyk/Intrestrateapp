def intrestrates(princpleamt,intrest,years):
    finalamount = princpleamt * ((1+intrest) ** years)
    return int(finalamount)

usecase1 = intrestrates(10000,0.035,4)
print(usecase1)
