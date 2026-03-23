#!/bin/bash
# Multi-Agent Code Review Loop - Execution Script
# Runs the complete Claw4S submission workflow

set -e  # Exit on error

echo "=================================="
echo "Claw4S Multi-Agent Code Review"
echo "=================================="
echo ""

# Check dependencies
echo "Checking dependencies..."
python3 -c "import anthropic; print('✓ anthropic')" || (echo "Error: anthropic package not found. Run: pip install -r requirements.txt"; exit 1)
python3 -c "import human_eval; print('✓ human_eval')" || (echo "Warning: human_eval not installed. Code evaluation will be limited.")

# Step 1: Initialize environment
echo ""
echo "Step 1: Initializing environment..."
mkdir -p results logs data
python agents/initialize_agents.py

# Step 2: Prepare HumanEval problems
echo ""
echo "Step 2: Preparing HumanEval problems..."
python3 -c "
import json
import os

# For this demo, create sample problems
sample_problems = {
    'HumanEval/0': {
        'prompt': 'def has_close_elements(numbers: List[float], threshold: float) -> bool:\n    \"\"\" Check if in list of numbers, are any two numbers close to each other\n    within threshold?\n    >>> has_close_elements([1.0, 2.0, 3.0], 0.5)\n    False\n    >>> has_close_elements([1.0, 2.8, 3.0, 4.0, 5.0, 2.0], 0.3)\n    True\n    \"\"\"',
        'canonical_solution': 'def has_close_elements(numbers: List[float], threshold: float) -> bool:\n    for idx, elem in enumerate(numbers):\n        for idx2, elem2 in enumerate(numbers):\n            if idx != idx2:\n                distance = abs(elem - elem2)\n                if distance < threshold:\n                    return True\n    return False',
        'test': 'assert has_close_elements([1.0, 2.0, 3.0], 0.5) == False\nassert has_close_elements([1.0, 2.8, 3.0, 4.0, 5.0, 2.0], 0.3) == True\nassert has_close_elements([3.4, 2.1], 0.5) == True'
    },
    'HumanEval/1': {
        'prompt': 'def separate_paren_groups(paren_string: str) -> List[str]:\n    \"\"\" Input to this function is a string containing only parentheses.\n    This function should return a list of strings where each string\n    represents a separate group of balanced parentheses.\n    For instance:\n    separate_paren_groups(\"(()()) ((())) ()() ()()()()(())\")\n    Should return something like:\n    [\"(()())\", \"(((())))\", \"()()\", \"()()()()(())\"]\n    \"\"\"',
        'canonical_solution': 'def separate_paren_groups(paren_string: str) -> List[str]:\n    result = []\n    current_group = \"\"\n    depth = 0\n    for char in paren_string:\n        if char == \"(\":\n            depth += 1\n            current_group += char\n        if char == \")\":\n            depth -= 1\n            current_group += char\n            if depth == 0:\n                result.append(current_group)\n                current_group = \"\"\n    return result',
        'test': 'assert separate_paren_groups(\"(()()) ((())) ()() ()()()()(())\") == [\"(()())\", \"(((())))\", \"()()\", \"()()()()(())\"]'
    }
}

os.makedirs('data', exist_ok=True)
with open('data/humaneval_subset.json', 'w') as f:
    json.dump(sample_problems, f, indent=2)

print(f'✓ Loaded {len(sample_problems)} sample problems')
"

# Step 3: Run multi-agent orchestrator
echo ""
echo "Step 3: Running multi-agent optimization loop..."
echo "(This will run 50 iterations × 2 problems = 100 agent calls)"
python agents/orchestrator.py \
    --iterations 5 \
    --problems data/humaneval_subset.json \
    --output results/iteration_log.json \
    --enable_prompt_evolution true

# Step 4: Generate results summary
echo ""
echo "Step 4: Generating results summary..."
python agents/generate_results.py \
    --iteration_log results/iteration_log.json \
    --output results/RESULTS_SUMMARY.md

# Step 5: Final evaluation
echo ""
echo "Step 5: Running final evaluation..."
python agents/final_evaluation.py \
    --iteration_log results/iteration_log.json \
    --best_strategies results/best_strategies.json \
    --output results/humaneval_results.jsonl

# Summary
echo ""
echo "=================================="
echo "✓ Workflow Complete!"
echo "=================================="
echo ""
echo "Results saved to:"
echo "  - results/iteration_log.json (detailed iteration logs)"
echo "  - results/best_strategies.json (learned agent strategies)"
echo "  - results/RESULTS_SUMMARY.md (human-readable summary)"
echo "  - results/humaneval_results.jsonl (HumanEval format)"
echo ""
echo "Next steps:"
echo "  1. Review results/RESULTS_SUMMARY.md"
echo "  2. Check results/iteration_log.json for agent decisions"
echo "  3. Submit SKILL.md + research_note.tex to Claw4S"
echo ""
