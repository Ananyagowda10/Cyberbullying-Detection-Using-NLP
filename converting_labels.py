import pandas as pd

df1 = pd.read_csv("dataset/final_dataset71.csv")
df2 = pd.read_csv("dataset/1000_new_unique_positive_comments.csv")

df_final = pd.concat([df1, df2])

df_final = df_final.drop_duplicates(subset=["clean_text"])

df_final=df_final.sample(frac=1,random_state=42).reset_index(drop=True)

print("Final size:", len(df_final))

df_final.to_csv("dataset/final_dataset701.csv", index=False)