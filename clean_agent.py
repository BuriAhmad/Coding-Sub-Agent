#!/usr/bin/env python3
"""Clean entry point that suppresses third-party library warnings.

Use this instead of agent.py directly for cleaner terminal output.
"""

import warnings
import os
import sys

# Suppress all warnings from third-party libraries
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings if present

# Now import and run the agent
if __name__ == "__main__":
    from agent import main
    main()
