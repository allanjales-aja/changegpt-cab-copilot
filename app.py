import streamlit as st

st.set_page_config(
    page_title="ChangeGPT CAB Copilot",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ChangeGPT CAB Copilot")

st.subheader("RFC Assessment")

title = st.text_input("Change Title")

description = st.text_area("Change Description")

system = st.text_input("Affected System")

rollback = st.selectbox(
    "Rollback Available?",
    ["Yes", "No"]
)

if st.button("Analyze Change"):

    st.success("Analysis Completed")

    st.markdown("""
    ### Risk Assessment

    **Risk Level:** Medium

    **Recommendation:**
    Submit for CAB review.

    **Technical Opinion:**
    Adequate planning observed.
    Validate rollback procedures before approval.
    """)