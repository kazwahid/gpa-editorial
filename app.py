# GPA / CGPA Planner — Editorial Step Wizard )

import streamlit as st
import pandas as pd
import io
import csv
from math import isfinite

# Page
st.set_page_config(page_title="GPA - Editorial", layout="wide")

# ---------- CSS Styling ----------
CSS = """
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">

<style>
:root{--bg-light:#ffffff;--text-light:#0b0b0b;--muted:#5a5a5a;--accent:#000000;}
body {background:var(--bg-light);color:var(--text-light);font-family:Inter,system-ui,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
h1,h2,h3{font-family:'Playfair Display',serif;margin:0}
.header {display:flex;align-items:center;justify-content:space-between;padding:28px 12px 6px}
.brand-title {font-size:20px;font-weight:700}
.subtitle {color:var(--muted);font-size:13px}
.container {max-width:980px;margin:0 auto;padding:10px}
.card {background:transparent;border-radius:10px;padding:18px 6px}
.stepbar {display:flex;gap:12px;align-items:center;margin-bottom:18px}
.step {width:36px;height:8px;background:#e9e9e9;border-radius:999px}
.step.active {background:var(--accent)}
.step-labels {display:flex;justify-content:space-between;color:var(--muted);font-size:13px;margin-top:8px}
.editor-note {color:var(--muted);font-size:13px;margin-bottom:12px}
.controls {display:flex;gap:10px;justify-content:flex-end;margin-top:16px}
button.primary {background:#000;color:#fff;padding:10px 14px;border-radius:8px;border:none;font-weight:600}
button.ghost {background:transparent;border:1px solid #e6e6e6;padding:8px 12px;border-radius:8px}
.small {font-size:13px;color:var(--muted)}
.result-hero {display:flex;gap:24px;align-items:center}
.metric {font-size:40px;font-weight:700}
.helper {color:var(--muted);font-size:14px}
[data-testid="stDataFrame"] .row_heading, [data-testid="stDataFrame"] .blank {display:none}
/* clean table look - thin separators on hover */
[data-testid="stDataFrame"] .css-1q8dd3e {border:none}

@media (max-width:760px){.header{flex-direction:column;align-items:flex-start;gap:8px}}

</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# ---------- Helpers ----------
def compute_from_df(df):
    df = df.copy()
    df['Credits'] = pd.to_numeric(df['Credits'], errors='coerce').fillna(0)
    df['Grade'] = pd.to_numeric(df['Grade'], errors='coerce').fillna(0)
    df['Points'] = df['Credits'] * df['Grade']
    total_points = df['Points'].sum()
    total_credits = df['Credits'].sum()
    gpa = total_points / total_credits if total_credits > 0 else 0.0
    return df, total_points, total_credits, gpa

def fmt(x, p=2):
    try:
        return f"{x:.{p}f}"
    except:
        return str(x)

# ---------- Session defaults ----------
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'rows' not in st.session_state:
    st.session_state.rows = 5
if 'cur_df' not in st.session_state:
    st.session_state.cur_df = pd.DataFrame({'Course':['' for _ in range(st.session_state.rows)], 'Credits':[3.0]*st.session_state.rows, 'Grade':[3.0]*st.session_state.rows})
if 'prev_df' not in st.session_state:
    st.session_state.prev_df = pd.DataFrame({'Semester':['Sem 1'], 'Credits':[15.0], 'GPA':[3.0]})
if 'total_credits' not in st.session_state:
    st.session_state.total_credits = 130.0
if 'target_cgpa' not in st.session_state:
    st.session_state.target_cgpa = 3.5

# ---------- Header ----------
st.markdown('<div class="header container">', unsafe_allow_html=True)
st.markdown('<div><div class="brand-title">GPA - Editoroial Wizard</div><div class="subtitle">Editorial — Simple, Focused, Value </div></div>', unsafe_allow_html=True)
# small theme toggle - light/dark
col1, col2 = st.columns([1,1])
with col2:
    with st.expander('Display options', expanded=False):
        # simple toggle for compact spacing and light/dark preference saved in session
        compact = st.checkbox('Compact spacing', value=False, key='compact')
        dark = st.checkbox('Enable dark background', value=False, key='dark')
        if dark:
            st.markdown("<style>body{background:#0b0b0b;color:#fff}</style>", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ---------- Step bar (segmented) ----------
steps = ['Current Semester','Previous Semesters','Target CGPA','Results']
step_index = st.session_state.step - 1
st.markdown('<div class="container">', unsafe_allow_html=True)
st.markdown('<div class="stepbar">' + ''.join([f"<div class='step {'active' if i<=step_index else ''}'></div>" for i in range(len(steps))]) + '</div>', unsafe_allow_html=True)
labels_html = '<div class="step-labels">' + ''.join([f"<div>{s}</div>" for s in steps]) + '</div>'
st.markdown(labels_html, unsafe_allow_html=True)

# ---------- Step content ----------
# Step 1: Current semester 
if st.session_state.step == 1:
    st.markdown('<div class="card container">', unsafe_allow_html=True)
    st.markdown('<h2 style="margin-bottom:6px">Step 1 — Current semester</h2>', unsafe_allow_html=True)
    st.markdown('<div class="editor-note">Editable table — click a cell to edit. Add or remove rows using the controls below.</div>', unsafe_allow_html=True)

    cols = st.columns([3,1,1])
    with cols[0]:
        rows = st.number_input('Rows (courses)', min_value=1, max_value=15, value=st.session_state.rows, key='rows_input')
        if rows != st.session_state.rows:
            # resize current df
            cur = st.session_state.cur_df
            if rows > len(cur):
                extra = pd.DataFrame({'Course':['']*(rows-len(cur)),'Credits':[3.0]*(rows-len(cur)),'Grade':[3.0]*(rows-len(cur))})
                st.session_state.cur_df = pd.concat([cur, extra], ignore_index=True)
            else:
                st.session_state.cur_df = cur.head(rows).copy()
            st.session_state.rows = rows

    # editable grid
    ed = st.data_editor(st.session_state.cur_df, key='cur_editor', use_container_width=True)
    df_clean, tp, tc, gpa = compute_from_df(ed)
    st.session_state.cur_df = df_clean[['Course','Credits','Grade']]

    st.markdown(f"<div style='display:flex;justify-content:space-between;align-items:center;margin-top:12px'>"
                f"<div class='small'>Total credits: <strong>{fmt(tc,1)}</strong> — Points: <strong>{fmt(tp,2)}</strong></div>"
                f"<div class='metric'>{fmt(gpa,2)}</div></div>", unsafe_allow_html=True)

    # navigation
    c1, c2 = st.columns([1,1])
    with c1:
        if st.button('Next →', key='to_prev'):
            st.session_state.step = 2
    with c2:
        if st.button('Reset', key='reset1'):
            st.session_state.cur_df = pd.DataFrame({'Course':['' for _ in range(5)],'Credits':[3.0]*5,'Grade':[3.0]*5})

    st.markdown('</div>', unsafe_allow_html=True)

# Step 2: Previous semesters
elif st.session_state.step == 2:
    st.markdown('<div class="card container">', unsafe_allow_html=True)
    st.markdown('<h2 style="margin-bottom:6px">Step 2 — Previous semesters</h2>', unsafe_allow_html=True)
    st.markdown('<div class="editor-note">Enter each completed semester as a row. Use the GPA and credits to compute cumulative progress.</div>', unsafe_allow_html=True)

    prev = st.data_editor(st.session_state.prev_df, key='prev_editor', use_container_width=True)
    # ensure numeric
    prev['Credits'] = pd.to_numeric(prev['Credits'], errors='coerce').fillna(0)
    prev['GPA'] = pd.to_numeric(prev['GPA'], errors='coerce').fillna(0)
    st.session_state.prev_df = prev[['Semester','Credits','GPA']]

    # show cumulative
    prev_points = (prev['Credits'] * prev['GPA']).sum()
    prev_credits = prev['Credits'].sum()
    st.markdown(f"<div style='display:flex;justify-content:space-between;align-items:center;margin-top:12px'>"
                f"<div class='small'>Previous credits: <strong>{fmt(prev_credits,1)}</strong></div>"
                f"<div class='small'>Previous points: <strong>{fmt(prev_points,2)}</strong></div>"
                f"</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1,1])
    with c1:
        if st.button('← Back', key='back_to_cur'):
            st.session_state.step = 1
    with c2:
        if st.button('Next →', key='to_target'):
            st.session_state.step = 3

    st.markdown('</div>', unsafe_allow_html=True)

# Step 3: Target CGPA
elif st.session_state.step == 3:
    st.markdown('<div class="card container">', unsafe_allow_html=True)
    st.markdown('<h2 style="margin-bottom:6px">Step 3 — Goal & Parameters</h2>', unsafe_allow_html=True)
    st.markdown('<div class="editor-note">Set your target CGPA and total planned credits for your degree.</div>', unsafe_allow_html=True)

    cols = st.columns([1,1,1])
    with cols[0]:
        total = st.number_input('Total credits planned', min_value=1.0, max_value=800.0, value=float(st.session_state.total_credits), step=1.0, key='total_input')
        st.session_state.total_credits = float(total)
    with cols[1]:
        target = st.number_input('Target CGPA', min_value=0.0, max_value=4.0, value=float(st.session_state.target_cgpa), step=0.01, key='target_input')
        st.session_state.target_cgpa = float(target)
    with cols[2]:
        # preview current semester GPA
        _, _, _, cur_gpa = compute_from_df(st.session_state.cur_df)
        st.markdown(f"<div style='text-align:right'><div class='small'>This sem. GPA</div><div class='metric'>{fmt(cur_gpa,2)}</div></div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1,1])
    with c1:
        if st.button('← Back', key='back_to_prev'):
            st.session_state.step = 2
    with c2:
        if st.button('Next →', key='to_results'):
            st.session_state.step = 4

    st.markdown('</div>', unsafe_allow_html=True)

# Step 4: Results
elif st.session_state.step == 4:
    st.markdown('<div class="card container">', unsafe_allow_html=True)
    st.markdown('<h2 style="margin-bottom:6px">Step 4 — Results & Guidance</h2>', unsafe_allow_html=True)

    # collect all values
    cur_df = st.session_state.cur_df.copy()
    cur_df, cur_tp, cur_tc, cur_gpa = compute_from_df(cur_df)
    prev = st.session_state.prev_df.copy()
    prev['Credits'] = pd.to_numeric(prev['Credits'], errors='coerce').fillna(0)
    prev['GPA'] = pd.to_numeric(prev['GPA'], errors='coerce').fillna(0)
    prev_tp = (prev['Credits'] * prev['GPA']).sum()
    prev_tc = prev['Credits'].sum()

    cumulative_points = prev_tp + cur_tp
    cumulative_credits = prev_tc + cur_tc
    target_total = float(st.session_state.total_credits)
    required_total_points = st.session_state.target_cgpa * target_total
    remaining_credits = target_total - cumulative_credits
    required_points_remaining = required_total_points - cumulative_points

    if remaining_credits <= 0:
        req_gpa = None
    else:
        req_gpa = required_points_remaining / remaining_credits

    # left: big number, right: breakdown
    left, right = st.columns([1,1])
    with left:
        if req_gpa is None:
            st.markdown('<div class="metric">—</div>', unsafe_allow_html=True)
            st.markdown('<div class="helper">No remaining credits — check your totals.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="metric">{fmt(req_gpa,2)}</div>', unsafe_allow_html=True)
            st.markdown('<div class="small">Required GPA across remaining credits</div>', unsafe_allow_html=True)
    with right:
        st.markdown(f"<div class='small'>Completed semesters credits: <strong>{fmt(prev_tc+cur_tc,1)}</strong></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='small'>Completed points: <strong>{fmt(cumulative_points,2)}</strong></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='small'>Target total credits: <strong>{fmt(target_total,1)}</strong></div>", unsafe_allow_html=True)
        st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)

        # feasibility
        if req_gpa is None:
            st.markdown('<div class="helper">No remaining credits to compute — adjust your parameters.</div>', unsafe_allow_html=True)
        elif not isfinite(req_gpa):
            st.markdown('<div class="helper">Invalid calculation. Please verify input values.</div>', unsafe_allow_html=True)
        elif req_gpa > 4.0:
            st.markdown('<div class="helper" style="color:#b02a37">Impossible — you would need GPA &gt; 4.0. Consider retakes or adjust target.</div>', unsafe_allow_html=True)
        elif req_gpa >= 3.7:
            st.markdown('<div class="helper" style="color:#b59f5b">Ambitious — prioritise high-credit courses and consistent top grades.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="helper" style="color:#2d6a4f">Achievable — maintain steady performance to reach your target.</div>', unsafe_allow_html=True)

    # export plan
    if st.button('Download detailed plan (CSV)'):
        buffer = io.StringIO()
        w = csv.writer(buffer)
        w.writerow(['metric','value'])
        w.writerow(['completed_credits', fmt(cumulative_credits,1)])
        w.writerow(['completed_points', fmt(cumulative_points,2)])
        w.writerow(['target_total_credits', fmt(target_total,1)])
        w.writerow(['remaining_credits', fmt(remaining_credits,1)])
        w.writerow(['required_gpa_remaining', fmt(req_gpa if req_gpa is not None else 0.0,3)])
        st.download_button('Download CSV', buffer.getvalue().encode('utf-8'), file_name='gpa_plan.csv', mime='text/csv')

    # small actionable checklist
    st.markdown('<div style="margin-top:14px" class="small"><strong>Actionable tips</strong>: Prioritise high-credit courses, consider retakes for low grades, consult your advisor for credit load changes.</div>', unsafe_allow_html=True)

    # navigation
    c1, c2 = st.columns([1,1])
    with c1:
        if st.button('← Back', key='back_from_results'):
            st.session_state.step = 3
    with c2:
        if st.button('Start over', key='start_over'):
            st.session_state.step = 1
            st.session_state.cur_df = pd.DataFrame({'Course':['' for _ in range(5)],'Credits':[3.0]*5,'Grade':[3.0]*5})
            st.session_state.prev_df = pd.DataFrame({'Semester':['Sem 1'], 'Credits':[15.0], 'GPA':[3.0]})

    st.markdown('</div>', unsafe_allow_html=True)

# close container
st.markdown('</div>', unsafe_allow_html=True)


