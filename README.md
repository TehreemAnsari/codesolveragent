# Code-Solver Agent

A full-stack AI-powered coding problem solver that uses LLMs to generate Python solutions, executes them against test cases, and provides detailed scoring and results.

## Features

- **AI Code Generation**: Uses OpenAI to generate Python solutions from problem descriptions
- **Automated Testing**: Executes generated code against test cases with timeout controls
- **Safe Execution**: Sandboxed subprocess execution with basic security checks
- **JSON Logging**: Stores every run with complete details (problem, code, results, score)
- **Web UI**: React-based chat interface for submitting problems and viewing results
- **CLI Interface**: Command-line tool for running the agent
- **API Endpoints**: FastAPI backend with REST endpoints
- **Run History**: Browse past runs and their results

## Project Structure

```
code-solver-agent/
├── backend/
│   ├── app/
│   │   ├── agent.py          # Main agent orchestration logic
│   │   ├── llm.py            # OpenAI client wrapper
│   │   ├── runner.py         # Code execution engine
│   │   ├── storage.py        # JSON file persistence
│   │   ├── models.py         # Pydantic models
│   │   ├── main.py           # FastAPI application
│   │   └── cli.py            # CLI interface
│   ├── runs/                 # Stored run results (JSON)
│   ├── eval_set.json         # Benchmark evaluation set
│   └── evaluate.py           # Evaluation script
└── frontend/
    └── src/
        ├── App.tsx           # Main React component
        ├── api.ts            # API client
        └── main.tsx          # Entry point
```

## Setup

1. **Environment Variables**: Your OpenAI API key is already configured in Replit Secrets.

2. **Install Dependencies**: Dependencies are automatically installed via Replit workflows.

3. **Run the Application**: Both backend and frontend are running automatically.

## Usage

### Web Interface

The web UI is available at the main Replit URL. You can:
- Enter a coding problem description
- Provide test cases in JSON format: `[[[args...], expected], ...]`
- Click "Generate Solution" to get AI-generated code
- View test results and score
- Browse run history

### CLI Interface

Run the agent from the command line:

```bash
python backend/cli.py \
  --problem "Write a function that returns the sum of two numbers" \
  --test-cases '[[[1, 2], 3], [[10, 20], 30]]'
```

With self-reflection:
```bash
python backend/cli.py \
  --problem "Your problem here" \
  --test-cases '[[[inputs], expected], ...]' \
  --reflection \
  --retries 2
```

### API Endpoints

- `POST /generate_solution` - Generate and test a solution
- `GET /results/{run_id}` - Retrieve a specific run
- `GET /runs` - List recent runs

### Evaluation

Run the evaluation suite to test the agent on benchmark problems:

```bash
python backend/evaluate.py
```

This will:
- Run the agent on all problems in `eval_set.json`
- Calculate overall score (passed tests / total tests)
- Save results to `runs/eval_history.json`

## Test Case Format

Test cases must be provided as a JSON array where each item is:
```json
[
  [
    [input_arg1, input_arg2, ...],  // Input arguments
    expected_output                  // Expected result
  ]
]
```

Example:
```json
[
  [[5, 3], 8],
  [[10, 20], 30],
  [[-5, 5], 0]
]
```

## How It Works

1. **Problem Submission**: User provides a problem description and test cases
2. **LLM Generation**: OpenAI generates a Python solution with a `solve()` function
3. **Code Wrapping**: Solution is wrapped in a CLI-friendly script
4. **Execution**: Each test case runs in a subprocess with timeout controls
5. **Scoring**: Results are compared with expected outputs
6. **Storage**: Complete run details saved to JSON file
7. **Response**: Code, results, and score returned to user

## Security Features

- Subprocess execution with timeout limits (6 seconds per test)
- Import allowlist restricting code to safe standard library modules only
- Static analysis blocking dangerous operations (file I/O, eval, exec, etc.)
- Isolated temporary directories for code execution
- Pattern-based validation to prevent common exploits

**Note**: While this provides basic safety, it is NOT a complete sandbox. For production use, consider:
- Running in Docker containers with network isolation
- Using resource limits (CPU, memory)
- Employing proper sandboxing solutions like Firejail or gVisor

## Optional Enhancements (Future)

- Self-reflection loop for automatic solution fixing
- Docker-based sandboxing for improved security
- Training dataset builder from failed cases
- Adaptive prompt optimization
- Enhanced evaluation dashboards
