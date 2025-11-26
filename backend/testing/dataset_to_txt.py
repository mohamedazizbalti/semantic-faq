import pandas as pd

df = pd.read_json("hf://datasets/MakTek/Customer_support_faqs_dataset/train_expanded.json", lines=True)

print("Dataset loaded with", len(df), "entries.")

# save the df

df.to_csv("faq_dataset.csv", index=False)

# remove duplicate question-answer pairs
df = df.drop_duplicates(subset=['question', 'answer'])

print("Dataset after removing duplicates has", len(df), "entries.")

# corpus is a list of question / answer in one string per question-answer pair
corpus = (df['question'] + " " + df['answer'] + " END_OF_CHUNK ").tolist()

# save the corpus as .txt with all entries concatenated
with open("corpus.txt", "w") as f:
    f.write("".join(corpus))