import streamlit as st
import uuid

from services.history_service import (
    save_assessment
)
from services.parser_service import (
    parse_assessment
)
from datetime import datetime
from services.history_analysis_service import (
    calculate_metrics
)
from services.benchmark_service import (
    evaluate_scenario,
    load_scenarios
)
from services.benchmark_history_service import (
    save_benchmark_results
)
from services.framework_validation_service import (
    validate_framework
)
from services.risk_service import (
    prepare_change_analysis
)
from services.puter_component_service import (
    render_puter_component
)
from services.puter_model_catalog import (
    PUTER_MODEL_LABELS,
    choose_random_puter_model
)
from services.ollama_service import (
    OllamaError,
    choose_random_ollama_model,
    generate_ollama_content,
    list_ollama_models
)
from services.groq_model_catalog import (
    GROQ_MODEL_LABELS,
    choose_random_groq_model
)
from services.groq_service import (
    GroqError,
    generate_groq_content,
    is_groq_api_key_configured
)
from services.gemini_model_catalog import (
    GEMINI_MODEL_LABELS,
    choose_random_gemini_model
)
from services.gemini_service import (
    GeminiError,
    generate_gemini_content,
    is_gemini_api_key_configured
)

st.set_page_config(
    page_title="ChangeGPT CAB Copilot",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ChangeGPT CAB Copilot")

metrics = calculate_metrics()

st.subheader(
    "Historical Analysis"
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total RFCs",
        metrics["total"]
    )

with col2:
    st.metric(
        "Average Score",
        metrics["average_score"]
    )

with col3:
    st.metric(
        "Critical RFCs",
        metrics["critical"]
    )

with col4:
    st.metric(
        "Production RFCs",
        metrics["production"]
    )

st.subheader("Model Connection")

connection = st.selectbox(
    "Connect through",
    ["Gemini", "Groq", "Ollama", "Puter"],
    disabled=(
        st.session_state.get("puter_benchmark_running", False)
        or st.session_state.get("puter_assessment_pending", False)
    ),
    key="model_connection"
)
connection_id = {
    "Puter": "puter",
    "Ollama": "ollama",
    "Groq": "groq",
    "Gemini": "gemini"
}[connection]

if st.session_state.get("active_model_connection") != connection:
    st.session_state["active_model_connection"] = connection
    st.session_state.pop("active_model", None)
    if connection == "Ollama":
        st.session_state.pop("ollama_models", None)

active_model = None
if connection == "Puter":
    if st.session_state.get("active_model") not in PUTER_MODEL_LABELS:
        st.session_state["active_model"] = choose_random_puter_model()
    active_model = st.session_state["active_model"]

    auth_result = render_puter_component(
        "",
        "",
        "puter-auth-check",
        action="auth"
    )
    if isinstance(auth_result, dict):
        st.session_state["puter_signed_in"] = auth_result.get(
            "signed_in",
            False
        )
elif connection == "Ollama":
    refresh_ollama_models = st.button(
        "Refresh local Ollama models",
        disabled=st.session_state.get("puter_benchmark_running", False)
    )
    if refresh_ollama_models or "ollama_models" not in st.session_state:
        try:
            st.session_state["ollama_models"] = list_ollama_models()
            st.session_state.pop("ollama_model_error", None)
        except OllamaError as error:
            st.session_state["ollama_models"] = []
            st.session_state["ollama_model_error"] = str(error)

    ollama_models = st.session_state["ollama_models"]
    if ollama_models:
        if st.session_state.get("active_model") not in ollama_models:
            st.session_state["active_model"] = choose_random_ollama_model(
                ollama_models
            )
        active_model = st.session_state["active_model"]
    else:
        st.error(
            st.session_state.get(
                "ollama_model_error",
                "No local Ollama models are available."
            )
        )
elif connection == "Groq":
    if not is_groq_api_key_configured():
        st.error(
            "Set GROQ_API_KEY in your environment or .env file to use Groq."
        )
    else:
        if st.session_state.get("active_model") not in GROQ_MODEL_LABELS:
            st.session_state["active_model"] = choose_random_groq_model()
        active_model = st.session_state["active_model"]
else:
    if not is_gemini_api_key_configured():
        st.error(
            "Set GOOGLE_API_KEY in your environment or .env file to use Gemini."
        )
    else:
        if st.session_state.get("active_model") not in GEMINI_MODEL_LABELS:
            st.session_state["active_model"] = choose_random_gemini_model()
        active_model = st.session_state["active_model"]

st.subheader(
    "Assessment Engine Benchmark"
)

if active_model:
    model_label = (
        f"{PUTER_MODEL_LABELS[active_model]} ({active_model})"
        if connection == "Puter"
        else (
            f"{GROQ_MODEL_LABELS[active_model]} ({active_model})"
            if connection == "Groq"
            else (
                f"{GEMINI_MODEL_LABELS[active_model]} ({active_model})"
                if connection == "Gemini"
                else active_model
            )
        )
    )
    st.caption(
        f"Connection: {connection} | Model: {model_label}. "
        "Randomly selected once per session and reused for assessments and benchmarks; "
        "knowledge retrieval uses Gemini embeddings."
    )

if st.button(
    "Run Benchmark",
    disabled=(
        active_model is None
        or st.session_state.get("puter_benchmark_running", False)
    )
):
    if connection == "Puter" and not st.session_state.get(
        "puter_signed_in",
        False
    ):
        st.warning("Sign in to Puter.js before running the benchmark.")
    else:
        scenarios = load_scenarios()
        if not scenarios:
            st.warning("No benchmark scenarios were found.")
        else:
            st.session_state.pop("benchmark_results", None)
            if connection in ("Ollama", "Groq", "Gemini"):
                results = []
                generate_content = {
                    "Ollama": generate_ollama_content,
                    "Groq": generate_groq_content,
                    "Gemini": generate_gemini_content
                }[connection]
                try:
                    with st.spinner(
                        f"Running benchmark with {connection} model {active_model}..."
                    ):
                        progress = st.progress(0)
                        for index, scenario in enumerate(scenarios):
                            prompt, _ = prepare_change_analysis(
                                scenario["title"],
                                scenario["description"],
                                scenario["system"],
                                scenario["environment"],
                                scenario["downtime"],
                                scenario["rollback"]
                            )
                            assessment = generate_content(
                                prompt,
                                active_model
                            )
                            results.append(
                                evaluate_scenario(
                                    scenario,
                                    assessment,
                                    provider=connection_id,
                                    model=active_model
                                )
                            )
                            progress.progress(
                                (index + 1) / len(scenarios)
                            )
                    save_benchmark_results(results)
                    st.session_state["benchmark_results"] = results
                    st.rerun()
                except (OllamaError, GroqError, GeminiError) as error:
                    st.error(f"{connection} benchmark failed: {error}")
            else:
                st.session_state["puter_benchmark_scenarios"] = scenarios
                st.session_state["puter_benchmark_results"] = []
                st.session_state["puter_benchmark_index"] = 0
                st.session_state["puter_benchmark_prompt"] = None
                st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
                st.session_state["puter_benchmark_model"] = active_model
                st.session_state["puter_benchmark_running"] = True
                st.session_state["puter_benchmark_error"] = None
                st.rerun()

if (
    connection == "Puter"
    and st.session_state.get("puter_benchmark_running", False)
):
    scenarios = st.session_state["puter_benchmark_scenarios"]
    index = st.session_state["puter_benchmark_index"]
    results = st.session_state["puter_benchmark_results"]
    scenario = scenarios[index]

    if st.session_state["puter_benchmark_prompt"] is None:
        prompt, _ = prepare_change_analysis(
            scenario["title"],
            scenario["description"],
            scenario["system"],
            scenario["environment"],
            scenario["downtime"],
            scenario["rollback"]
        )
        st.session_state["puter_benchmark_prompt"] = prompt

    st.progress(
        index / len(scenarios),
        text=f"Benchmark scenario {index + 1} of {len(scenarios)}"
    )
    benchmark_response = render_puter_component(
        st.session_state["puter_benchmark_prompt"],
        st.session_state["puter_benchmark_model"],
        st.session_state["puter_benchmark_request_id"]
    )

    if isinstance(benchmark_response, dict):
        if benchmark_response.get("error"):
            st.session_state["puter_benchmark_running"] = False
            st.session_state["puter_benchmark_error"] = benchmark_response["error"]
        else:
            results.append(
                evaluate_scenario(
                    scenario,
                    benchmark_response["text"],
                    provider="puter",
                    model=st.session_state["puter_benchmark_model"]
                )
            )
            st.session_state["puter_benchmark_index"] = index + 1
            st.session_state["puter_benchmark_prompt"] = None
            if index + 1 == len(scenarios):
                save_benchmark_results(results)
                st.session_state["puter_benchmark_running"] = False
                st.session_state["benchmark_results"] = results
            else:
                st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
            st.rerun()

if st.session_state.get("puter_benchmark_error"):
    st.error(
        f"Puter.js benchmark failed: {st.session_state['puter_benchmark_error']}"
    )
    if st.button("Retry failed benchmark scenario"):
        st.session_state["puter_benchmark_error"] = None
        st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
        st.session_state["puter_benchmark_running"] = True
        st.rerun()

results_to_display = st.session_state.get("benchmark_results")
if results_to_display:
    passed = sum(
        result["benchmark_pass"]
        for result in results_to_display
    )
    total = len(results_to_display)
    framework_passed = sum(
        result.get("framework_pass", False)
        for result in results_to_display
    )
    success_rate = passed / total * 100

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Passed", passed)
    with col2:
        st.metric("Total", total)
    with col3:
        st.metric("Success Rate", f"{success_rate:.0f}%")
    with col4:
        st.metric("Framework", framework_passed)

    st.dataframe(results_to_display)
    st.success("Benchmark completed.")
    st.info("Benchmark results saved.")

st.subheader("RFC Assessment")

if active_model:
    model_label = (
        f"{PUTER_MODEL_LABELS[active_model]} ({active_model})"
        if connection == "Puter"
        else (
            f"{GROQ_MODEL_LABELS[active_model]} ({active_model})"
            if connection == "Groq"
            else (
                f"{GEMINI_MODEL_LABELS[active_model]} ({active_model})"
                if connection == "Gemini"
                else active_model
            )
        )
    )
    st.caption(f"Connection: {connection} | Model: {model_label}")

if connection == "Puter":
    st.info(
        "Puter.js runs in your browser. The AI request will use your "
        "Puter account and usage allowance."
    )
elif connection == "Groq":
    st.info("Groq requests use the API key configured as GROQ_API_KEY.")
elif connection == "Gemini":
    st.info("Gemini requests use the Google API key configured as GOOGLE_API_KEY.")
else:
    st.info("Ollama runs locally at the Ollama service on this machine.")

title = st.text_input("Change Title")

description = st.text_area("Change Description")

system = st.text_input("Affected System")

environment = st.selectbox(
    "Environment",
    [
        "Production",
        "UAT",
        "QA",
        "Development"
    ]
)

downtime = st.text_input(
    "Expected Downtime"
)

rollback = st.selectbox(
    "Rollback Available?",
    ["Yes", "No"]
)

def display_assessment(
    result,
    title,
    description,
    system,
    environment,
    downtime,
    rollback,
    knowledge,
    model,
    provider
):
    with st.expander(
        "Knowledge Retrieved"
    ):
        st.text_area(
            "Knowledge Retrieved",
            knowledge,
            height=300,
            label_visibility="collapsed"
        )

    st.success("Analysis Completed")

    with st.expander(
        "Retrieved Knowledge",
        expanded=False
    ):
        st.write(
            f"Retrieved Characters: {len(knowledge)}"
        )
        st.text(knowledge)

    st.markdown(result)

    parsed = parse_assessment(result)

    validation_report = validate_framework(
        result,
        parsed,
        environment,
        rollback
    )

    with st.expander(
        "Framework Validation"
    ):
        st.json(validation_report)

    record = {
        "timestamp": datetime.now().isoformat(),
        "title": title,
        "description": description,
        "system": system,
        "environment": environment,
        "downtime": downtime,
        "rollback": rollback,
        "provider": provider,
        "model": model,
        "risk_score": parsed["risk_score"],
        "risk_level": parsed["risk_level"],
        "business_impact": parsed["business_impact"],
        "cab_opinion": parsed["cab_opinion"],
        "assessment": result
    }

    save_assessment(record)

    st.info("Assessment saved successfully.")


if st.button(
    "Analyze Change",
    disabled=active_model is None
):

    errors = []

    if not title:
        errors.append("Change Title is required")

    if not description:
        errors.append("Change Description is required")

    if not system:
        errors.append("Affected System is required")

    if not downtime:
        errors.append("Expected Downtime is required")

    if errors:
        for error in errors:
            st.warning(error)

        st.stop()

    prompt, knowledge = prepare_change_analysis(
        title,
        description,
        system,
        environment,
        downtime,
        rollback
    )
    if connection in ("Ollama", "Groq", "Gemini"):
        generate_content = {
            "Ollama": generate_ollama_content,
            "Groq": generate_groq_content,
            "Gemini": generate_gemini_content
        }[connection]
        try:
            analysis_location = (
                "locally with Ollama"
                if connection == "Ollama"
                else f"with {connection}"
            )
            with st.spinner(
                f"Analyzing {analysis_location} ({active_model})..."
            ):
                result = generate_content(
                    prompt,
                    active_model
                )
            display_assessment(
                result,
                title,
                description,
                system,
                environment,
                downtime,
                rollback,
                knowledge,
                active_model,
                connection_id
            )
        except (OllamaError, GroqError, GeminiError) as error:
            st.error(f"{connection} assessment failed: {error}")
    else:
        st.session_state["puter_prompt"] = prompt
        st.session_state["puter_knowledge"] = knowledge
        st.session_state["puter_assessment_model"] = active_model
        st.session_state["puter_request_id"] = uuid.uuid4().hex
        st.session_state["puter_assessment_pending"] = True
        st.rerun()

if (
    connection == "Puter"
    and st.session_state.get("puter_assessment_pending", False)
):
    puter_result = render_puter_component(
        st.session_state["puter_prompt"],
        st.session_state["puter_assessment_model"],
        st.session_state["puter_request_id"]
    )

    if isinstance(puter_result, dict):
        st.session_state["puter_assessment_pending"] = False

        if puter_result.get("error"):
            st.error(
                f"Puter.js error: {puter_result['error']}"
            )
        else:
            display_assessment(
                puter_result["text"],
                title,
                description,
                system,
                environment,
                downtime,
                rollback,
                st.session_state["puter_knowledge"],
                st.session_state["puter_assessment_model"],
                connection_id
            )