import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

url = "http://quotes.toscrape.com"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

quote_blocks = soup.find_all("div", class_="quote")
quotes, authors, tags = [], [], []

for block in quote_blocks:
    quotes.append(block.find("span", class_="text").text.strip())
    authors.append(block.find("small", class_="author").text.strip())
    tags.append(", ".join([t.text for t in block.find_all("a", class_="tag")]))

df = pd.DataFrame({"Quote": quotes, "Author": authors, "Tags": tags})
df.drop_duplicates(inplace=True)
df.dropna(inplace=True)
df["Quote"] = df["Quote"].str.replace("“|”", "", regex=True).str.strip()
df["Author"] = df["Author"].str.title().str.strip()
df["Tags"] = df["Tags"].str.replace(r"\s+", " ", regex=True).str.strip()

# Export Excel
df.to_excel("quotes_scraped_cleaned.xlsx", index=False)
print("✅ Excel cleaned berhasil dibuat.")

# SQLite export (opsional)
conn = sqlite3.connect("quotes_kutipan.db")
df.to_sql("quotes", conn, if_exists="replace", index=False)
print("✅ Data telah disimpan ke database quotes_kutipan.db")

# Visualisasi
author_counts = df["Author"].value_counts()
author_counts.plot(kind="bar", title="Jumlah Quote per Penulis", xlabel="Penulis", ylabel="Jumlah")
plt.tight_layout()
plt.savefig("chart_quotes_per_author.png")
plt.show()
