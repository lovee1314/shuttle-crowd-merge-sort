# Shuttle Crowd Ranking with Merge Sort

## Chosen Problem

A campus dispatcher has crowd estimates for several shuttle stops and needs to know where to send an extra shuttle. Enter each stop and the number of people waiting. The app ranks stops from busiest to quietest and recommends the first stop. This project solves only the **Shuttle Stop Crowd Ranking** problem.

## Chosen Algorithm

The app implements **merge sort** in `app.py`. It repeatedly divides the stop list, sorts each half, and merges the halves by comparing crowd counts. The greater count moves first. On equal counts, the stop from the left half moves first, so ties preserve the order entered. This is useful when a dispatcher wants a predictable ranking for equal estimates. Merge sort takes O(n log n) comparisons and O(n) extra list space. The app limits input to 12 stops so every step remains readable.

No prior ordering is required. Each input row must have a unique stop name and a whole-number crowd count from 0 to 9999; the app checks these conditions before starting. The core algorithm uses no built-in sorting function.

## Demo

![Shuttle ranking app showing the final recommendation](screenshots/final-ranking.png)

![A comparison step with the two candidate stops highlighted](screenshots/compare-step.png)

The included example ranks **Student Centre (44)** first, followed by **Gym (44)**. Their tie follows the input order. Select **Load stops and start**, then use **Next step** to watch the sort or **Show final ranking** to jump to the recommendation.

## Problem Breakdown & Computational Thinking

- **Decomposition:** Read and validate input, split the list, recursively sort each half, merge by crowd count, then display the ranking and recommendation.
- **Pattern recognition:** Every merge compares the next stop in each half and moves one into the merged group. When one half is exhausted, the remaining stops are copied.
- **Abstraction:** The visualization shows the two groups, compared stops in yellow, and the growing merged group in blue. It hides recursion bookkeeping and memory details that do not help a beginner follow the ranking.
- **Algorithm design:** The Gradio text box accepts CSV-style `name, count` lines. The **Load** button validates and creates the trace. Navigation buttons move through the recorded steps; the final step displays the ordered table and recommended stop.

```mermaid
flowchart TD
    A[Enter stop names and crowd counts] --> B{Valid input?}
    B -- No --> C[Show a helpful error]
    B -- Yes --> D[Split list into halves]
    D --> E[Sort each half recursively]
    E --> F[Compare and merge by crowd count]
    F --> G[Show steps and final ranking]
    G --> H[Recommend busiest stop]
```

Input is a string containing CSV-style lines; each parsed stop is a dictionary with a string `name`, integer `count`, and input `order`. The output is a list of those stop records, ranked by `count` in descending order, plus an explanation of the first rank. All sample data is generated in `app.py`; no external dataset is needed.

## Steps to Run

Use Python 3.10 or newer. From the project directory:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open the local URL printed by Gradio. The default example is ready to try. For a stop name containing a comma, quote the name, for example `"North, Gate", 8`.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

The application in `app.py` uses **Gradio** locally and is configured for Render. The previous Hugging Face HTML preview is not the course deployment because it does not run the Gradio interface.

## Render Deployment

**Live Gradio app:** https://shuttle-crowd-merge-sort.onrender.com/

The course's December 2 update directs students without a working Gradio deployment on Hugging Face to submit a Render Web Service link. This GitHub repository is connected to a free Render **Web Service** with the following settings:

| Setting | Value |
| --- | --- |
| Language | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `python app.py` |

`app.py` binds Gradio to `0.0.0.0` and the port supplied by Render's `PORT` environment variable. When `PORT` is absent, it uses port 7860 for local runs. Free Render instances may take extra time to start after inactivity.

## GitHub Repository

https://github.com/lovee1314/shuttle-crowd-merge-sort

## Testing

The automated tests in `tests/test_app.py` cover these cases. Run `python -m unittest discover -s tests -v` to reproduce the results.

| Input or case | Expected | Actual |
| --- | --- | --- |
| Six sample stops | 44, 44, 35, 27, 19, 12; Student Centre first | 44, 44, 35, 27, 19, 12; Student Centre first |
| Three equal counts | Preserve A, B, C input order | A, B, C |
| 260 seeded lists of lengths 0–12 | Match a reference stable sort | All rankings matched |
| One stop with count 0 | Rank that stop first | Only stop (0) ranked first |
| Already ranked and reverse ranked | 9, 5, 1 in both cases | 9, 5, 1 in both cases |
| Empty algorithm list | Return an empty ranking | Empty ranking returned |
| Missing or malformed line, negative or decimal count, count above 9999, duplicate name | Show a helpful validation error | Each case returned a specific error |
| More than 12 stops | Reject with a readable limit message | `Enter at most 12 stops` |
| Previous/next at either end of the trace | Stay within the valid step range | Stayed at first or last step |
| Quoted comma and HTML-like stop name | Parse comma correctly and escape displayed HTML | Name retained comma; HTML escaped |

The screenshots above record the local Gradio app. The same `app.py` is the entry point for the Render deployment.

## Author & AI Acknowledgment

Author: **Austin Liu** (GitHub: lovee1314). I used OpenAI Codex to help draft and revise the Python code, identify and fix errors, prepare edge-case tests, and organize the project explanations in this README. Codex also helped publish the GitHub repository and prepare the deployment. I am responsible for reviewing and understanding the final project before submission. The example data is generated in the app; no external dataset was used.
