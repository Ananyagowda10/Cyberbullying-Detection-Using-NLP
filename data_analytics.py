import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

def run_analytics():

    df = pd.read_csv("dataset/final_dataset71.csv")

    df = df.dropna()
    df['clean_text'] = df['clean_text'].astype(str)
    print("Total rows:",len(df))

    plt.figure()
    df['label'].value_counts().plot(kind='bar')
    plt.title("Cyberbullying vs Non-Cyberbullying")
    plt.xlabel("Class (0 = Non-Toxic, 1 = Toxic)")
    plt.ylabel("Count")
    plt.show()

    df['length'] = df['clean_text'].apply(len)

    plt.figure()
    df[df['label'] == 1]['length'].hist(alpha=0.7, label="Toxic")
    df[df['label'] == 0]['length'].hist(alpha=0.7, label="Non-Toxic")
    plt.legend()
    plt.title("Text Length Comparison")
    plt.xlabel("Length")
    plt.ylabel("Frequency")
    plt.show()

    all_words = " ".join(df['clean_text']).split()
    freq_all = Counter(all_words).most_common(10)

    words = [w[0] for w in freq_all]
    counts = [w[1] for w in freq_all]

    plt.figure()
    plt.bar(words, counts)
    plt.title("Top 10 Most Frequent Words")
    plt.xticks(rotation=45)
    plt.show()

    toxic_words = " ".join(df[df['label'] == 1]['clean_text']).split()
    freq_toxic = Counter(toxic_words).most_common(10)

    words_t = [w[0] for w in freq_toxic]
    counts_t = [w[1] for w in freq_toxic]

    plt.figure()
    plt.bar(words_t, counts_t)
    plt.title("Top 10 Toxic Words")
    plt.xticks(rotation=45)
    plt.show()

    normal_words = " ".join(df[df['label'] == 0]['clean_text']).split()
    freq_normal = Counter(normal_words).most_common(10)

    words_n = [w[0] for w in freq_normal]
    counts_n = [w[1] for w in freq_normal]

    plt.figure()
    plt.bar(words_n, counts_n)
    plt.title("Top 10 Non-Toxic Words")
    plt.xticks(rotation=45)
    plt.show()

    print("\nClass Distribution:\n")
    print(df['label'].value_counts())

if __name__ == "__main__":
    run_analytics()