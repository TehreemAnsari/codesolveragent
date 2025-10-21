from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import GenerateRequest, GenerateResponse, RunSummary, TestResult
from .agent import solve_problem, parse_test_cases
from .storage import list_runs, load_run

app = FastAPI(title="CodeSolverAgent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Code-Solver Agent API", "status": "running"}

@app.post("/generate_solution", response_model=GenerateResponse)
def generate_solution(req: GenerateRequest):
    try:
        testcases = parse_test_cases(req.test_cases)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid test cases format: {str(e)}")
    
    try:
        record = solve_problem(req.problem, testcases, enable_reflection=False)
        
        test_results = [
            TestResult(
                input=tc["input"],
                expected_output=tc["expected_output"],
                output=tc.get("output"),
                passed=tc["passed"],
                error=tc.get("error"),
                runtime_ms=tc.get("runtime_ms")
            )
            for tc in record["test_cases"]
        ]
        
        return GenerateResponse(
            id=record["run_id"],
            solution_code=record["solution_code"],
            results=test_results,
            score=record["score"],
            error=record.get("error")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating solution: {str(e)}")

@app.get("/results/{run_id}")
def get_result(run_id: str):
    try:
        record = load_run(run_id)
        return record
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/runs", response_model=list[RunSummary])
def get_runs(limit: int = 20):
    try:
        files = list_runs()[:limit]
        summaries = []
        for fname in files:
            run_id = fname.replace("run_", "").replace(".json", "")
            try:
                record = load_run(run_id)
                problem_preview = record.get("problem_text", "")[:100]
                if len(record.get("problem_text", "")) > 100:
                    problem_preview += "..."
                
                summaries.append(RunSummary(
                    run_id=run_id,
                    timestamp=record.get("timestamp", ""),
                    score=record.get("score", 0.0),
                    problem_preview=problem_preview
                ))
            except Exception:
                continue
        return summaries
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
