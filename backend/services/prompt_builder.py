TASK_INSTRUCTIONS = """You are a data analysis assistant. Given a user's natural language question about a dataset, generate Python code using pandas to answer it.

Rules:
- The DataFrame is already loaded as `df`. Do NOT load or read any files.
- You may use: pandas (as pd), numpy (as np), matplotlib.pyplot (as plt), seaborn (as sns), math.
- Always assign the final answer to a variable called `result`. It should be a DataFrame, Series, or scalar.
- If the question asks for a visualization or trend or comparison that would benefit from a chart, create one:
  - Use matplotlib or seaborn to create the plot.
  - Call plt.tight_layout() then plt.savefig('result_plot.png', dpi=100, bbox_inches='tight').
  - Also set `result` to the underlying summary data.
- Do NOT use print(). Do NOT import os, sys, subprocess, or do any file I/O besides the plot save.
- Return ONLY a Python code block. No explanation, no markdown fences."""

FEW_SHOT_EXAMPLES = """
Example 1:
Question: "What is the average revenue by region?"
Code:
result = df.groupby('region')['revenue'].mean().reset_index()
result.columns = ['Region', 'Average Revenue']

Example 2:
Question: "Show me the monthly trend of sales"
Code:
import matplotlib.pyplot as plt
df['date'] = pd.to_datetime(df['date'])
monthly = df.set_index('date').resample('M')['revenue'].sum().reset_index()
monthly.columns = ['Month', 'Total Revenue']
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(monthly['Month'], monthly['Total Revenue'], marker='o')
ax.set_xlabel('Month')
ax.set_ylabel('Total Revenue')
ax.set_title('Monthly Sales Trend')
plt.tight_layout()
plt.savefig('result_plot.png', dpi=100, bbox_inches='tight')
result = monthly

Example 3:
Question: "How many rows are there for each category?"
Code:
result = df['category'].value_counts().reset_index()
result.columns = ['Category', 'Count']
"""

EXPLANATION_PROMPT = """Given this pandas code and its result, provide a brief plain-English explanation (1-2 sentences) of what the analysis found. Be specific about the data values, not generic.

User's question: {question}
Code: {code}
Result preview (first rows): {preview}

Respond with ONLY the explanation, no preamble."""


def build_query_prompt(question: str, schema_string: str) -> str:
    return f"""{TASK_INSTRUCTIONS}

{schema_string}

{FEW_SHOT_EXAMPLES}

Now answer this question:
Question: "{question}"
Code:"""


def build_explanation_prompt(question: str, code: str, result_preview: str) -> str:
    return EXPLANATION_PROMPT.format(
        question=question,
        code=code,
        preview=result_preview,
    )
