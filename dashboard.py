import streamlit as st
from filewatch import parse_log

st.set_page_title("FileWatch Dashboard")
st.title("FileWatch - Integrity Dashboard")

events = parse_log("filewatch.log")

added = len([e for e in events if e["type"] == "ADDED"])
modified = len([e for e in events if e["type"] == "MODIFIED"])
deleted = len([e for e in events if e["type"] == "DELETED"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Events", len(events))
c2.metric("ADDED", added)
c3.metric("MODIFIED", modified)
c4.metric("DELETED", deleted)

st.subheader("Latest Changes")
if events:
    st.table(events[-20:][::-1])
else:
    st.info("No events yet. Run watch mode first.")

if st.button("Generate Integrity Report"):
    from filewatch import generate_report
    out = generate_report()
    st.success(f"Report generated: {out}")
python3 filewatch.py report
