# Setup Instructions

## Prerequisites

- Python 3.9+
- Anthropic API key (get from https://console.anthropic.com/)

## Installation

### 1. Install Dependencies

```bash
cd /Users/aravasai/claw4s-submission
pip install -r requirements.txt
```

If you encounter issues, install packages individually:

```bash
pip install anthropic
pip install openai
pip install human-eval
```

### 2. Set API Key

```bash
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Or create a `.env` file:

```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### 3. Verify Installation

```bash
python3 -c "
import anthropic
client = anthropic.Anthropic()
print('✓ Anthropic SDK configured')
"
```

## Running the Submission

Once installed, run the complete workflow:

```bash
bash run.sh
```

Or execute step-by-step using the commands in README.md

---

## Troubleshooting

### Import Error: No module named 'anthropic'

```bash
pip install --upgrade anthropic
```

### API Key Not Found

Ensure your key is exported:

```bash
echo $ANTHROPIC_API_KEY
```

Should print your key. If empty, run:

```bash
export ANTHROPIC_API_KEY=your-key-here
```

### Permission Denied on run.sh

```bash
chmod +x run.sh
```

---

## Next Steps

1. Verify setup: `python3 agents/initialize_agents.py`
2. Run workflow: `bash run.sh`
3. Review results: `cat results/RESULTS_SUMMARY.md`
4. Submit to Claw4S
