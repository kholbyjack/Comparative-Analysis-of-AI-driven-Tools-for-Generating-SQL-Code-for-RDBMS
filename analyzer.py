import csv
import sys
import matplotlib.pyplot as plt

# Run with --weighted to get weighted scores; default is unweighted
weighted = "--weighted" in sys.argv

# Map each reporting category to the task names used in scores.csv
categories = {
    "Basic Query Generation": ["Basic 1", "Basic 2"],
    "WHERE Predicates": ["Where"],
    "Aggregate Functions": ["Aggregate"],
    "Nested Queries": ["Nested"],
    "Index Generation": ["Index"],
    "Trigger Generation": ["Trigger"],
    "Stored Procedures": ["Stored Procedure"],
    "SQL Functions": ["Function"]
}

results = []

# Read scores.csv from the current working directory and use its headers as keys.
with open("scores.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        execution = float(row["execution"])
        accuracy = float(row["accuracy"])
        compliance = float(row["compliance"])
        efficiency = float(row["efficiency"])

        if weighted:
            total = (execution * 0.25 + accuracy * 0.35 + compliance * 0.30 + efficiency * 0.10) * 4
        else:
            total = execution + accuracy + compliance + efficiency

        total = round(total, 2)

        results.append({
            "model": row["model"],
            "task": row["task"],
            "prompt": row["prompt"],
            "total": total
        })

# Index scores by prompt version, then model, then task
prompt_scores = {}

for result in results:
    model = result["model"]
    task = result["task"]
    prompt = result["prompt"]
    total = result["total"]

    if prompt not in prompt_scores:
        prompt_scores[prompt] = {}

    if model not in prompt_scores[prompt]:
        prompt_scores[prompt][model] = {}

    prompt_scores[prompt][model][task] = total

# Use revised scores for these three tasks and original scores for all other tasks
revised_tasks = ["Trigger", "Stored Procedure", "Function"]

model_scores = {}

for prompt, models in prompt_scores.items():
    for model, scores in models.items():
        if model not in model_scores:
            model_scores[model] = {}

        for task, score in scores.items():
            if task in revised_tasks:
                if prompt == "Revised":
                    model_scores[model][task] = score
            else:
                if prompt == "Original":
                    model_scores[model][task] = score


# Average a category only when the model has scores for every task it requires
category_scores = {}

for model, scores in model_scores.items():
    category_scores[model] = {}

    for category, tasks in categories.items():

        if all(task in scores for task in tasks):
            total = sum(scores[task] for task in tasks)
            average = round(total / len(tasks), 2)

            category_scores[model][category] = average




print("AI SQL EVALUATION ANALYZER")

method = "Weighted" if weighted else "Equal Weights"

print(f"Scoring Method: {method}")

print("\nCATEGORY WINNERS")
print("=" * 60)

for category in categories:

    candidates = {}

    for model, scores in category_scores.items():
        if category in scores:
            candidates[model] = scores[category]

    # Skip categories without eligible scores so max() always has a value to compare
    if not candidates:
        print(f"{category}: No results available")
        continue

    highest_score = max(candidates.values())

    # Include every model tied for highest category score
    winners = []

    for model, score in candidates.items():
        if score == highest_score:
            winners.append(model)

    print(f"\n{category} ({highest_score:.2f}/8)")
    print(f"  {', '.join(winners)}")

def plot_rankings(title, selected_categories, filename):

    rankings = []

    max_score = len(selected_categories) * 8

    # Calculate total scores for eligible models
    for model, scores in category_scores.items():

        if all(category in scores for category in selected_categories):

            total = sum(
                scores[category]
                for category in selected_categories
            )

            rankings.append((model, round(total, 2)))

    # Sort from highest to lowest
    rankings.sort(key=lambda item: item[1], reverse=True)

    # Prepare data for the graph
    models = [model for model, score in rankings]

    percentages = [
        score / max_score * 100
        for model, score in rankings
    ]

    # Highlight the winning model(s)
    colors = [
        "#C99B43" if score == rankings[0][1] else "#94A3B8"
        for model, score in rankings
    ]

    # Create graph
    fig, ax = plt.subplots(figsize=(10, 4))

    bars = ax.barh(models, percentages, color=colors)

    # Put the highest-scoring model at the top of the horizontal chart
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Score (%)")

    ax.set_title(f"{title}\n{method}")

    ax.bar_label(bars, fmt="%.2f%%", padding=4)

    plt.tight_layout()

    # Save graph
    plt.savefig(filename, dpi=300, bbox_inches="tight")


# Use separate filenames for the two scoring modes.
suffix = "weighted" if weighted else "equal"

# Overall performance
plot_rankings(
    "Overall Model Performance (8 Categories)",
    list(categories.keys()),
    f"overall_{suffix}.png"
)

# Common query generation performance
plot_rankings(
    "Common Query Generation (3 Categories)",
    [
        "Basic Query Generation",
        "WHERE Predicates",
        "Aggregate Functions"
    ],
    f"common_queries_{suffix}.png"
)

# Revised prompt performance
plot_rankings(
    "Revised Prompt Performance (3 Categories)",
    [
        "Trigger Generation",
        "Stored Procedures",
        "SQL Functions"
    ],
    f"revised_prompt_{suffix}.png"
)

# Display the charts after saving the PNG files.
plt.show()