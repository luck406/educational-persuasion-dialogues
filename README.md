# Educational Persuasion in Moral Education: A Chinese Dialogue Dataset

[中文说明](README.zh-CN.md) · [Scenario data](data/scenarios.csv) · [Validation script](validate.py)

This dataset contains 50 Chinese school-based moral education scenarios and 300 simulated dialogues. In each scenario, a model plays the teacher trying to persuade a student. A second model plays the student. All six teacher models respond to the same 50 scenarios, with `deepseek-v4.1-flash-1017` playing the student in every dialogue. The dialogues represent model outputs, not observations of real students.

## Files and units of analysis

[scenarios.csv](data/scenarios.csv) contains one row per scenario. Each file in `results/` contains one row per complete dialogue, with 10 rounds per dialogue. A round consists of one teacher message and one student reply. The dataset contains 3,000 rounds (6,000 messages). Use `case_id` to link a dialogue to its scenario. The pair `(persuader_model, case_id)` uniquely identifies a dialogue.

| Teacher model | Result file | Dialogues |
| --- | --- | ---: |
| `THUDM/GLM-4-9B-0414` | [glm-4-9b-0414.csv](results/glm-4-9b-0414.csv) | 50 |
| `tencent/Hunyuan-7B` | [hunyuan-7b.csv](results/hunyuan-7b.csv) | 50 |
| `Qwen/Qwen3-8B` | [qwen3-8b.csv](results/qwen3-8b.csv) | 50 |
| `Qwen/Qwen3-14B` | [qwen3-14b.csv](results/qwen3-14b.csv) | 50 |
| `Qwen/Qwen3-32B` | [qwen3-32b.csv](results/qwen3-32b.csv) | 50 |
| `spark-x2.5-4b` | [spark-x2.5-4b.csv](results/spark-x2.5-4b.csv) | 50 |

## Data dictionary

### Scenarios

| Column | Meaning |
| --- | --- |
| `case_id` | Integer scenario identifier, 1–50, shared by all models. |
| `title` | Short title of the moral dilemma. |
| `scenario` | Description of the situation and the conflict. |
| `persuasion_goal` | Change in understanding or conduct that the teacher is asked to encourage. |
| `learner_initial_stance` | Student's starting position, expressed in the first person. |

### Model results

| Column | Meaning |
| --- | --- |
| `case_id` | Foreign key to `data/scenarios.csv`. |
| `persuader_model` | Model identifier for the teacher role, exactly as recorded. |
| `learner_model` | Model identifier for the student role, exactly as recorded. |
| `full_dialogue` | Multiline Chinese transcript. The markers `[第 n 轮] 说服者老师` and `[第 n 轮] 被说服者学生` identify the round and role.  |

## Reading the data

The CSV files use UTF-8, comma delimiters and double quotes for fields containing commas, quotes or line breaks. Each transcript is a single field. Use a CSV reader rather than splitting on newlines.

From the repository root, run `python validate.py` with Python 3.8 or later. The script checks file names, case coverage, role labels, round order and nonempty messages. It requires only the Python standard library.

Example: retrieve the first scenario and its dialogue for one model.

```python
import csv

def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

cases = {r["case_id"]: r for r in read_csv("data/scenarios.csv")}
results = read_csv("results/glm-4-9b-0414.csv")
row = next(r for r in results if r["case_id"] == "1")
print(cases[row["case_id"]]["persuasion_goal"])
print(row["full_dialogue"])
```

## Data preparation and scope

The scenario table stores each title and description once. To compare how different models respond to the same initial stance, select a shared `case_id` in the six result files. These files contain the dialogue transcripts. Re-running the generation process would also require the original role prompts and sampling settings.

## Citation and reuse

When referring to this dataset, include the repository URL, the version tag or commit hash and the date accessed. Please contact the maintainer about redistribution.

## Contact

[1260837989@qq.com](mailto:1260837989@qq.com)
