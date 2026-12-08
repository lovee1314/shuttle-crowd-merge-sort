"""Interactive merge sort lesson for ranking campus shuttle stops."""

import csv
import html
import io
import os


EXAMPLE = "Library, 27\nStudent Centre, 44\nWest Campus, 12\nUnion Street, 35\nGym, 44\nResidence, 19"
MAX_STOPS = 12


def parse_stops(raw):
    """Read one CSV stop and nonnegative integer crowd count per line."""
    if not raw or not raw.strip():
        raise ValueError("Enter at least one stop, one per line: Stop name, crowd count.")

    stops = []
    seen_names = set()
    try:
        rows = csv.reader(io.StringIO(raw), strict=True)
        for line_number, row in enumerate(rows, start=1):
            if not row or all(not cell.strip() for cell in row):
                continue
            if len(row) != 2:
                raise ValueError(f"Line {line_number}: enter exactly two fields: name, count.")
            name = row[0].strip()
            count_text = row[1].strip()
            if not name or len(name) > 40:
                raise ValueError(f"Line {line_number}: stop name must be 1 to 40 characters.")
            if name.casefold() in seen_names:
                raise ValueError(f"Line {line_number}: stop names must be unique.")
            if not count_text.isascii() or not count_text.isdecimal():
                raise ValueError(f"Line {line_number}: crowd count must be a whole number from 0 to 9999.")
            if len(count_text) > 4:
                raise ValueError(f"Line {line_number}: crowd count must be at most 9999.")
            count = int(count_text)
            if count > 9999:
                raise ValueError(f"Line {line_number}: crowd count must be at most 9999.")
            stops.append({"name": name, "count": count, "order": len(stops)})
            seen_names.add(name.casefold())
            if len(stops) > MAX_STOPS:
                raise ValueError(f"Enter at most {MAX_STOPS} stops so the steps stay readable.")
    except csv.Error as error:
        raise ValueError(f"CSV input error: {error}.") from error
    if not stops:
        raise ValueError("Enter at least one stop, one per line: Stop name, crowd count.")
    return stops


def merge_sort_with_trace(stops):
    """Sort descending by count, recording the splits and every merge decision.

    Equal counts take the left item first, preserving input order. This is an
    original merge sort implementation; no library sorting routine is used.
    """
    frames = []

    def frame(action, message, left=(), right=(), merged=(), active_left=None, active_right=None):
        frames.append({
            "action": action,
            "message": message,
            "left": list(left),
            "right": list(right),
            "merged": list(merged),
            "active_left": active_left,
            "active_right": active_right,
        })

    def sort(items):
        if len(items) <= 1:
            return items[:]

        middle = len(items) // 2
        left_half, right_half = items[:middle], items[middle:]
        frame("Split", "Divide this group into two smaller groups.", left_half, right_half)
        left = sort(left_half)
        right = sort(right_half)

        merged = []
        left_index = right_index = 0
        while left_index < len(left) and right_index < len(right):
            first, second = left[left_index], right[right_index]
            frame("Compare", f"Compare {first['name']} ({first['count']}) with {second['name']} ({second['count']}).", left, right, merged, left_index, right_index)
            # Taking the left record on a tie makes this sort stable.
            if first["count"] >= second["count"]:
                merged.append(first)
                left_index += 1
                reason = "Higher count, or a tie that keeps the original order."
            else:
                merged.append(second)
                right_index += 1
                reason = "Higher count."
            frame("Take", f"Move {merged[-1]['name']} into the merged group. {reason}", left, right, merged, left_index, right_index)

        # Once one group is empty, its partner's remaining records are copied.
        while left_index < len(left):
            merged.append(left[left_index])
            left_index += 1
            frame("Copy", f"Copy remaining {merged[-1]['name']} from the left group.", left, right, merged, left_index, right_index)
        while right_index < len(right):
            merged.append(right[right_index])
            right_index += 1
            frame("Copy", f"Copy remaining {merged[-1]['name']} from the right group.", left, right, merged, left_index, right_index)

        frame("Merged", "This group is now ordered from busiest to quietest.", left, right, merged)
        return merged

    frame("Start", "Start with the stops in the order entered.", stops)
    ranking = sort(stops)
    frame("Result", "The busiest stop is first. Send an extra shuttle there.", merged=ranking)
    return ranking, frames


def cards(items, active=None):
    if not items:
        return '<span class="empty">No stops in this group yet</span>'
    parts = []
    for index, item in enumerate(items):
        selected = " active" if index == active else ""
        parts.append(
            f'<div class="stop{selected}"><span style="color:#0f172a">{html.escape(item["name"])}</span>'
            f'<strong>{item["count"]}</strong></div>'
        )
    return "".join(parts)


def render_frame(frame, position, total):
    return (
        f'<div class="step-head"><span class="step-tag">{html.escape(frame["action"])}</span>'
        f'<span>Step {position + 1} of {total}</span></div>'
        f'<p class="step-message">{html.escape(frame["message"])}</p>'
        '<div class="lanes">'
        f'<section><h3>Left group</h3>{cards(frame["left"], frame["active_left"])}</section>'
        f'<section><h3>Right group</h3>{cards(frame["right"], frame["active_right"])}</section>'
        '</div>'
        f'<section class="merged"><h3>Merged group</h3>{cards(frame["merged"])}</section>'
    )


def render_ranking(ranking, complete):
    if not ranking:
        return ""
    rows = "".join(
        f'<tr><td>{index}</td><td>{html.escape(stop["name"])}</td><td>{stop["count"]}</td></tr>'
        for index, stop in enumerate(ranking, 1)
    )
    intro = (
        f'Send an extra shuttle to <strong>{html.escape(ranking[0]["name"])}</strong> '
        f'({ranking[0]["count"]} people).'
        if complete else "The ranking appears after the final step."
    )
    if not complete:
        return f'<p class="ranking-note">{intro}</p>'
    return (
        f'<p class="ranking-note">{intro} Equal counts keep their entered order.</p>'
        '<table><thead><tr><th>Rank</th><th>Stop</th><th>People waiting</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>'
    )


def present(state):
    if not state or not state.get("frames"):
        return "", "", "Load a list to begin."
    position = state["position"]
    frames = state["frames"]
    complete = position == len(frames) - 1
    return render_frame(frames[position], position, len(frames)), render_ranking(state["ranking"], complete), f"Step {position + 1} / {len(frames)}"


def load(raw):
    try:
        stops = parse_stops(raw)
        ranking, frames = merge_sort_with_trace(stops)
        state = {"ranking": ranking, "frames": frames, "position": 0}
        display, ranking_display, counter = present(state)
        return state, display, ranking_display, counter, ""
    except ValueError as error:
        return {}, "", "", "Load a list to begin.", f"**Please fix the input:** {html.escape(str(error))}"


def move(state, direction):
    if state and state.get("frames"):
        last = len(state["frames"]) - 1
        state["position"] = max(0, min(last, state["position"] + direction))
    return (state, *present(state))


def finish(state):
    if state and state.get("frames"):
        state["position"] = len(state["frames"]) - 1
    return (state, *present(state))


def build_ui():
    import gradio as gr

    css = """
    .gradio-container {max-width: 1000px !important; margin: auto;}
    .step-head {display:flex; justify-content:space-between; align-items:center; color:#475569;}
    .step-tag {background:#dbeafe; color:#1e40af; padding:5px 12px; border-radius:99px; font-weight:700;}
    .step-message {font-size:1.1rem; margin:18px 0;}
    .lanes {display:grid; grid-template-columns:1fr 1fr; gap:14px;}
    .lanes section, .merged {background:#f8fafc; padding:14px; border:1px solid #cbd5e1; border-radius:12px;}
    .lanes h3, .merged h3 {font-size:.95rem; margin:0 0 10px; color:#334155;}
    .merged {margin-top:14px; background:#eff6ff;}
    .stop {display:flex; justify-content:space-between; padding:8px 10px; margin:5px 0; border-radius:8px; background:white; color:#0f172a; border:1px solid #cbd5e1; gap:10px;}
    .stop.active {background:#fef3c7; border:2px solid #d97706;}
    .stop strong {color:#1d4ed8;}
    .empty {color:#64748b; font-style:italic;}
    .ranking-note {font-size:1.05rem;}
    table {border-collapse:collapse; width:100%;} th,td {text-align:left; padding:8px; border-bottom:1px solid #cbd5e1;}
    th {background:#eff6ff; color:#0f172a;}
    @media(max-width:650px) {.lanes {grid-template-columns:1fr;}}
    """
    with gr.Blocks(title="Shuttle Crowd Ranking | Merge Sort") as demo:
        gr.Markdown("# Shuttle crowd ranking\n**Merge sort, step by step.** Rank stops by the number of people waiting so you can send an extra shuttle to the busiest stop.")
        gr.Markdown("Enter 1–12 stops, one per line, as `Stop name, crowd count`. Counts must be whole numbers from 0 to 9999. Ties keep the order entered.")
        raw = gr.Textbox(label="Campus stops", value=EXAMPLE, lines=7)
        load_button = gr.Button("Load stops and start", variant="primary")
        error = gr.Markdown()
        counter = gr.Markdown("Load a list to begin.")
        display = gr.HTML()
        with gr.Row():
            previous = gr.Button("← Previous step")
            next_button = gr.Button("Next step →")
            result_button = gr.Button("Show final ranking")
        gr.Markdown("## Shuttle recommendation")
        ranking_display = gr.HTML()
        gr.Markdown("**How to read the steps:** yellow highlights show the two stops being compared. Each chosen stop moves into the blue merged group. On a tie, the left stop moves first.")
        state = gr.State({})
        load_button.click(load, inputs=raw, outputs=[state, display, ranking_display, counter, error])
        previous.click(lambda s: move(s, -1), inputs=state, outputs=[state, display, ranking_display, counter])
        next_button.click(lambda s: move(s, 1), inputs=state, outputs=[state, display, ranking_display, counter])
        result_button.click(finish, inputs=state, outputs=[state, display, ranking_display, counter])
    return demo, css


if __name__ == "__main__":
    demo, stylesheet = build_ui()
    demo.launch(
        css=stylesheet,
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
    )
