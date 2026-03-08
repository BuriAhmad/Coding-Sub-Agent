# Example Prompts

This folder contains ready-to-use task prompts that demonstrate the coding sub-agent's capabilities. Use them with:

```bash
python clean_agent.py --task-file examples/<filename>.txt
```

## Prompts

| File | Category | Description |
|------|----------|-------------|
| `statistical_analysis.txt` | Statistics | Descriptive stats, quartiles, and outlier detection |
| `data_normalization.txt` | Data Processing | Min-max and z-score normalization |
| `queuing_optimization.txt` | Optimization | M/M/c queuing model for call center staffing |
| `data_processing.txt` | Data Generation | Synthetic CSV generation and analysis |
| `resource_allocation.txt` | Optimization | Truck loading / knapsack-style problem |

## Writing Your Own Prompts

For best results:
- Be specific about inputs (provide actual data or ranges)
- State the expected outputs clearly
- Mention any algorithms or methods you want used
- Ask for results to be saved to files if you need them persisted
