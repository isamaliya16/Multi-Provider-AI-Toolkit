"""
json_tool.py - Tool 2: JSON Generator.
"""

from core.schemas import JsonDataset
from tools.helpers import ask


def json_generator(provider, description, n_rows):
    system = "[task: dataset]\nYou create realistic but FAKE sample data. Never use real people."
    user = f"Dataset: {description}\nNumber of rows: {n_rows}"

    def check_count(data):
        if len(data.rows) != n_rows:
            raise ValueError(f"I asked for {n_rows} rows but got {len(data.rows)}")

    return ask(JsonDataset, system, user, provider, "json_generator", check=check_count)
