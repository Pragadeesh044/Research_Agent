from graph import graph
import os
import sys

query = input(
    "Research topic: "
)

result = graph.invoke(
    {
        "query": query
    }
)

print(result["final_output"])