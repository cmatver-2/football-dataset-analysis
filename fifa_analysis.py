"""
FIFA Players Dataset - Basic Data Analysis & Visualization
============================================================
Mini Project: loads a Kaggle CSV, explores it, and produces a set
of visualizations covering distributions, relationships, and
comparisons across categories.

Run with:  python fifa_analysis.py
Requires:  pandas, matplotlib, seaborn
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# ---------------------------------------------------------------
# 0. Setup
# ---------------------------------------------------------------
sns.set_theme(style="whitegrid")
OUT = "charts"
os.makedirs(OUT, exist_ok=True)

CSV_PATH = "fifa_players.csv"  # update this path if your CSV is elsewhere
df = pd.read_csv(CSV_PATH, encoding="utf-8")

print("Dataset shape:", df.shape)
print(df.dtypes.value_counts())

# ---------------------------------------------------------------
# 1. Cleaning / feature engineering
# ---------------------------------------------------------------
# Primary position = first listed position in the comma-separated list
df["primary_position"] = df["positions"].str.split(",").str[0]

# Group granular positions into broad role buckets for cleaner comparisons
position_groups = {
    "GK": "Goalkeeper",
    "CB": "Defender", "LB": "Defender", "RB": "Defender",
    "LWB": "Defender", "RWB": "Defender",
    "CDM": "Midfielder", "CM": "Midfielder", "CAM": "Midfielder",
    "LM": "Midfielder", "RM": "Midfielder",
    "LW": "Forward", "RW": "Forward", "CF": "Forward", "ST": "Forward",
}
df["position_group"] = df["primary_position"].map(position_groups)

# --- Data quality fix: height_cm ---
# The raw data contains physically impossible heights (e.g. real pro players
# like Mbappe/Dybala listed at 152-155cm, the height of a small child).
# These exact values (152.40cm = 5'0", 154.94cm = 5'1") look like leftover
# placeholder/default values from a feet-inches conversion gone wrong upstream
# in the source file, not real measurements. We flag and exclude anything
# below a plausible professional footballer minimum (160cm) from height-based
# analysis, rather than guessing a "corrected" number.
implausible_height = df["height_cm"] < 160
print(f"\nFlagged {implausible_height.sum()} rows ({implausible_height.mean()*100:.1f}%) "
      f"with implausible height_cm values (<160cm) - excluded from height analysis.")
df_height_clean = df[~implausible_height].copy()

# Drop rows where value_euro / wage_euro are missing for the analyses that need them
df_value = df.dropna(subset=["value_euro"])

# Value in millions for readability
df_value["value_million_euro"] = df_value["value_euro"] / 1_000_000

# ---------------------------------------------------------------
# 2. Summary statistics
# ---------------------------------------------------------------
summary_cols = ["age", "height_cm", "weight_kgs", "overall_rating",
                 "potential", "value_euro", "wage_euro"]
summary_df = df.copy()
summary_df["height_cm"] = df_height_clean["height_cm"]  # NaN for implausible rows, excluded by describe()
summary = summary_df[summary_cols].describe().T
summary.to_csv(f"{OUT}/summary_statistics.csv")
print("\nSummary statistics saved to summary_statistics.csv")
print(summary)

# ---------------------------------------------------------------
# 3. Distribution charts (histograms)
# ---------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(12, 9))

sns.histplot(df["age"], bins=20, kde=True, ax=axes[0, 0], color="#4C72B0")
axes[0, 0].set_title("Distribution of Player Age")
axes[0, 0].set_xlabel("Age")

sns.histplot(df["overall_rating"], bins=20, kde=True, ax=axes[0, 1], color="#55A868")
axes[0, 1].set_title("Distribution of Overall Rating")
axes[0, 1].set_xlabel("Overall Rating")

sns.histplot(df_height_clean["height_cm"], bins=20, kde=True, ax=axes[1, 0], color="#C44E52")
axes[1, 0].set_title("Distribution of Height (cm)\n(rows <160cm excluded - data quality issue)")
axes[1, 0].set_xlabel("Height (cm)")

sns.histplot(np.log10(df_value["value_euro"]), bins=20, kde=True, ax=axes[1, 1], color="#8172B2")
axes[1, 1].set_title("Distribution of Market Value (log10 scale)")
axes[1, 1].set_xlabel("log10(Value in Euros)")

plt.tight_layout()
plt.savefig(f"{OUT}/01_distributions.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 4. Top players & countries (bar charts)
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

top_nat = df["nationality"].value_counts().head(10)
sns.barplot(x=top_nat.values, y=top_nat.index, ax=axes[0], hue=top_nat.index,
            palette="viridis", legend=False)
axes[0].set_title("Top 10 Nationalities by Player Count")
axes[0].set_xlabel("Number of Players")

top_value = df_value.nlargest(10, "value_euro")[["name", "value_million_euro"]]
sns.barplot(x=top_value["value_million_euro"], y=top_value["name"], ax=axes[1],
            hue=top_value["name"], palette="rocket", legend=False)
axes[1].set_title("Top 10 Most Valuable Players")
axes[1].set_xlabel("Market Value (€ millions)")

plt.tight_layout()
plt.savefig(f"{OUT}/02_top_nationalities_and_players.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 5. Relationship: Age vs Overall Rating (scatter)
# ---------------------------------------------------------------
plt.figure(figsize=(9, 6))
sns.scatterplot(data=df, x="age", y="overall_rating", alpha=0.3, s=20, color="#4C72B0")
sns.lineplot(data=df.groupby("age")["overall_rating"].mean().reset_index(),
             x="age", y="overall_rating", color="red", linewidth=2, label="Average rating")
plt.title("Age vs Overall Rating")
plt.xlabel("Age")
plt.ylabel("Overall Rating")
plt.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/03_age_vs_rating.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 6. Overall Rating vs Potential, colored by age (scatter)
# ---------------------------------------------------------------
plt.figure(figsize=(9, 7))
scatter = plt.scatter(df["overall_rating"], df["potential"], c=df["age"],
                       cmap="coolwarm", alpha=0.5, s=20)
plt.colorbar(scatter, label="Age")
plt.plot([40, 95], [40, 95], "k--", linewidth=1, label="Rating = Potential")
plt.title("Overall Rating vs Potential (colored by Age)")
plt.xlabel("Overall Rating")
plt.ylabel("Potential")
plt.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/04_rating_vs_potential.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 7. Height & Weight by Position Group (boxplots)
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
order = ["Goalkeeper", "Defender", "Midfielder", "Forward"]

sns.boxplot(data=df_height_clean, x="position_group", y="height_cm", order=order, ax=axes[0],
            hue="position_group", palette="Set2", legend=False)
axes[0].set_title("Height by Position\n(rows <160cm excluded)")
axes[0].set_xlabel("Position Group")
axes[0].set_ylabel("Height (cm)")

sns.boxplot(data=df, x="position_group", y="weight_kgs", order=order, ax=axes[1],
            hue="position_group", palette="Set2", legend=False)
axes[1].set_title("Weight by Position")
axes[1].set_xlabel("Position Group")
axes[1].set_ylabel("Weight (kg)")

plt.tight_layout()
plt.savefig(f"{OUT}/05_height_weight_by_position.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 8. Correlation heatmap of skill attributes
# ---------------------------------------------------------------
skill_cols = ["crossing", "finishing", "heading_accuracy", "short_passing",
              "volleys", "dribbling", "curve", "freekick_accuracy", "long_passing",
              "ball_control", "acceleration", "sprint_speed", "agility", "reactions",
              "balance", "shot_power", "jumping", "stamina", "strength", "long_shots",
              "aggression", "interceptions", "positioning", "vision", "penalties",
              "composure", "marking", "standing_tackle", "sliding_tackle"]

corr = df[skill_cols].corr()
plt.figure(figsize=(14, 12))
sns.heatmap(corr, cmap="coolwarm", center=0, square=True,
            cbar_kws={"shrink": 0.7}, xticklabels=True, yticklabels=True)
plt.title("Correlation Heatmap of Player Skill Attributes")
plt.tight_layout()
plt.savefig(f"{OUT}/06_skill_correlation_heatmap.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 9. Average key skills by position group (grouped bar chart)
# ---------------------------------------------------------------
key_skills = ["finishing", "sprint_speed", "short_passing", "standing_tackle", "stamina"]
avg_skills = df.groupby("position_group")[key_skills].mean().reindex(order)

avg_skills.plot(kind="bar", figsize=(11, 6), colormap="tab10")
plt.title("Average Key Skills by Position Group")
plt.xlabel("Position Group")
plt.ylabel("Average Skill Rating (0-100)")
plt.xticks(rotation=0)
plt.legend(title="Skill", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig(f"{OUT}/07_avg_skills_by_position.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 10. Preferred foot & skill moves (simple categorical breakdown)
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

foot_counts = df["preferred_foot"].value_counts()
axes[0].pie(foot_counts.values, labels=foot_counts.index, autopct="%1.1f%%",
            colors=["#4C72B0", "#DD8452"], startangle=90)
axes[0].set_title("Preferred Foot")

sns.countplot(data=df, x="skill_moves(1-5)", ax=axes[1], hue="skill_moves(1-5)",
              palette="mako", legend=False)
axes[1].set_title("Skill Moves Rating (1-5)")
axes[1].set_xlabel("Skill Moves Rating")

plt.tight_layout()
plt.savefig(f"{OUT}/08_foot_and_skillmoves.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 11. Average overall rating by top 10 nationalities (bar)
# ---------------------------------------------------------------
top10_countries = df["nationality"].value_counts().head(10).index
avg_rating_country = (df[df["nationality"].isin(top10_countries)]
                       .groupby("nationality")["overall_rating"]
                       .mean().sort_values(ascending=False))

plt.figure(figsize=(9, 6))
sns.barplot(x=avg_rating_country.values, y=avg_rating_country.index,
            hue=avg_rating_country.index, palette="crest", legend=False)
plt.title("Average Overall Rating - Top 10 Nationalities (by player count)")
plt.xlabel("Average Overall Rating")
plt.tight_layout()
plt.savefig(f"{OUT}/09_avg_rating_by_country.png", dpi=150)
plt.close()

print("\nAll charts saved to the 'charts' folder.")
print(os.listdir(OUT))
