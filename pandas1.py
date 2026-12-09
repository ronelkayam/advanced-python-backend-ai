import pandas as pd

#יצירת DataFrame - מתוך מילון כל מפתח הופך לשם עמודה
data = {
    "employee":["Dana","Noam","Maya","Itay","David","Shira"],
    "department":["Sales","Sales","Engineering","Engineering","Marketing","Sales"],
    "base_salary":[11000,125000,22000,24000,14000,15000],
    "bonus":[2500,3000,4000,None,1500,2000],
    "years_at_company":[2,4,3,6,2,1]
}

df = pd.DataFrame(data)


# הצגה וחקירה ראשונית של הטבלה
print("-----כל הטבלה-----")
print(df)


print("\n----- 3 שורות ראשונות ------")
print(df.head(3))

print("\n----מימדים (שורות, עמודות), שמות עמודות, טיפוסים--------")
print(f"Shape:{df.shape}")
print(f"Columns:{df.columns.tolist()}")
print(df.dtypes)


print("------סיכום סטטיסטי לעמודות מספריות ------")
print(df.describe())

print(df["bonus"])
df["bonus"] = df["bonus"].fillna(0)
print(df["bonus"])

print("---- create new columns ------")
df["total_salary"] = df["base_salary"] + df["bonus"]
df["annual_cost"] = df["total_salary"] * 12

print(f"After adding new columns:\n\n{df}")


print("---- conditional calculation -----")
df["seniority_level"]=df["years_at_company"].apply(
    lambda yrs : "Senior" if yrs>=4 else "Mid/Junior"
)
print(f"After adding new columns:\n\n{df}")


print("----Get specific Column---")
print(df["total_salary"])

print(df.loc[2,["employee","department","total_salary"]])


print("\n\n---- filter (boolean index) ------")
high_earners = df[(df["total_salary"]>15000)&(df["department"]=="Engineering")]
print("Engineers with over 15000 salary:")
print(high_earners[["employee","total_salary"]])


print("\n\n-----sorting-----")
sorted_df = df.sort_values(by="total_salary", ascending=False)
print("----sorted by descending total salary----")
print(sorted_df[["employee","total_salary"]])


print("----aggregation (GROUP BY) ------")
dept_summary= df.groupby("department").agg(
    employees_count=("employee","count"),
    avg_total_salary=("total_salary","mean"),
    max_total_salary=("total_salary","max"),
    total_annual_cost=("annual_cost","sum"),
)

print(f"\n\n{dept_summary}")