import altair as alt
import streamlit as st
import uuid
import time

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
    load_benchmark_history,
    summarize_governance_consistency,
    summarize_benchmark_history,
    summarize_benchmark_execution_metrics,
    summarize_request_rate_metrics,
    save_benchmark_results
)
from services.benchmark_metrics_service import (
    collect_benchmark_metrics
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
    PUTER_MODEL_IDS,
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
    GROQ_MODEL_IDS,
    GROQ_MODEL_LABELS,
    choose_random_groq_model
)
from services.groq_service import (
    GroqError,
    generate_groq_content,
    is_groq_api_key_configured
)
from services.gemini_model_catalog import (
    GEMINI_MODEL_IDS,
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

assessment_tab, benchmark_tab = st.tabs([
    "RFC Assessment",
    "Benchmarks"
])

with assessment_tab:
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

with benchmark_tab:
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
                                started_at = time.perf_counter()
                                generation = generate_content(
                                    prompt,
                                    active_model,
                                    include_metrics=True
                                )
                                latency_ms = (
                                    time.perf_counter() - started_at
                                ) * 1000
                                benchmark_metrics = collect_benchmark_metrics(
                                    prompt,
                                    generation,
                                    latency_ms,
                                    connection_id,
                                    active_model
                                )
                                assessment = benchmark_metrics.pop("text")
                                results.append(
                                    evaluate_scenario(
                                        scenario,
                                        assessment,
                                        provider=connection_id,
                                        model=active_model,
                                        metrics=benchmark_metrics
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
                benchmark_metrics = collect_benchmark_metrics(
                    st.session_state["puter_benchmark_prompt"],
                    benchmark_response,
                    benchmark_response.get("latency_ms"),
                    "puter",
                    st.session_state["puter_benchmark_model"]
                )
                assessment = benchmark_metrics.pop("text")
                results.append(
                    evaluate_scenario(
                        scenario,
                        assessment,
                        provider="puter",
                        model=st.session_state["puter_benchmark_model"],
                        metrics=benchmark_metrics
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

    benchmark_history = load_benchmark_history()
    if benchmark_history:
        benchmark_summary = summarize_benchmark_history(benchmark_history)
        governance_summary = summarize_governance_consistency(benchmark_history)
        benchmark_runs = len({
            row.get("run_id")
            for row in benchmark_history
            if row.get("run_id")
        })
        benchmark_providers = len({
            row.get("provider")
            for row in benchmark_history
            if row.get("provider")
        })
        models_tested = len(benchmark_summary)
        perfect_models = sum(
            item["benchmark_pass_rate_percent"] == 100
            for item in benchmark_summary
        )
        perfect_model_rate = (
            perfect_models / models_tested * 100
            if models_tested
            else 0
        )

        st.markdown("#### Benchmark Comparison Reports")
        st.caption(
            "Historical token counts and timing are unavailable for older runs. "
            "Governance compliance checks also apply only to new runs. "
            "Token estimates use prompt/output characters divided by four when "
            "the provider does not report usage. Configure cloud model rates in "
            "`evaluation/model_pricing.csv`; local Ollama cost excludes hardware "
            "and electricity."
        )
        comparison_cols = st.columns(4)
        with comparison_cols[0]:
            st.metric("Benchmark Runs", benchmark_runs)
        with comparison_cols[1]:
            st.metric("Providers Compared", benchmark_providers)
        with comparison_cols[2]:
            st.metric("Models Tested", models_tested)
        with comparison_cols[3]:
            st.metric(
                "Models with 100% Pass Rate",
                f"{perfect_model_rate:.1f}%"
            )

        chart_cols = st.columns([1.5, 1])
        active_model_ids = {
            "puter": set(PUTER_MODEL_IDS),
            "ollama": set(st.session_state.get("ollama_models", [])),
            "groq": set(GROQ_MODEL_IDS),
            "gemini": set(GEMINI_MODEL_IDS)
        }
        comparison_chart = [
            {
                "Provider / Model": f"{item['provider']} / {item['model']}",
                "Pass Rate (%)": item["benchmark_pass_rate_percent"]
            }
            for item in benchmark_summary
            if item["model"] in active_model_ids.get(item["provider"], set())
            if item["benchmark_pass_rate_percent"] is not None
        ]
        with chart_cols[0]:
            st.caption("Benchmark pass rate by provider and model")
            if comparison_chart:
                comparison_spec = alt.Chart(
                    alt.Data(values=comparison_chart)
                ).mark_bar().encode(
                    x=alt.X(
                        "Pass Rate (%):Q",
                        scale=alt.Scale(domain=[60, 100], clamp=True),
                        axis=alt.Axis(
                            title="Pass Rate (%)",
                            values=[60, 70, 80, 90, 100]
                        )
                    ),
                    y=alt.Y(
                        "Provider / Model:N",
                        sort="-x",
                        axis=alt.Axis(
                            labelLimit=600,
                            labelFontSize=12,
                            title=None
                        )
                    ),
                    tooltip=[
                        alt.Tooltip("Provider / Model:N"),
                        alt.Tooltip("Pass Rate (%):Q", format=".1f")
                    ]
                ).properties(
                    height=max(220, len(comparison_chart) * 34)
                )
                st.altair_chart(comparison_spec, width="stretch")
            else:
                st.info("No benchmark results are available for active models.")

        non_ollama_history = [
            row for row in benchmark_history
            if row.get("provider", "").lower() != "ollama"
        ]
        latency_summary = summarize_benchmark_history(non_ollama_history)
        latency_chart = [
            {
                "Provider / Model": f"{item['provider']} / {item['model']}",
                "Average Latency (ms)": item["average_latency_ms"]
            }
            for item in latency_summary
            if item["average_latency_ms"] is not None
        ]
        request_rate_metrics = summarize_request_rate_metrics(
            non_ollama_history
        )
        execution_metrics = summarize_benchmark_execution_metrics(
            benchmark_history
        )
        with chart_cols[1]:
            st.caption("Average request latency by provider and model")
            if latency_chart:
                latency_spec = alt.Chart(
                    alt.Data(values=latency_chart)
                ).mark_bar().encode(
                    x=alt.X(
                        "Average Latency (ms):Q",
                        axis=alt.Axis(title="Average Latency (ms)")
                    ),
                    y=alt.Y(
                        "Provider / Model:N",
                        sort="-x",
                        axis=alt.Axis(
                            labelLimit=600,
                            labelFontSize=12,
                            title=None
                        )
                    ),
                    tooltip=[
                        alt.Tooltip("Provider / Model:N"),
                        alt.Tooltip("Average Latency (ms):Q", format=",.3f")
                    ]
                ).properties(
                    height=max(220, len(latency_chart) * 34)
                )
                st.altair_chart(latency_spec, width="stretch")
            else:
                st.info("Latency metrics will appear for newly recorded runs.")

        metric_cols = st.columns(3)
        with metric_cols[0]:
            st.metric(
                "Avg Tokens per Benchmark Run",
                (
                    f"{execution_metrics['average_tokens_per_run']:,.0f}"
                    if execution_metrics["average_tokens_per_run"] is not None
                    else "N/A"
                ),
                help=(
                    "Mean total input and output tokens across complete "
                    "Assessment Engine Benchmark runs. "
                    f"{execution_metrics['token_run_samples']} runs with "
                    "token data are included."
                )
            )
        with metric_cols[1]:
            st.metric(
                "Avg Benchmark Run Cost",
                (
                    f"${execution_metrics['average_cost_per_run_usd']:.6f}"
                    if execution_metrics["average_cost_per_run_usd"] is not None
                    else "N/A"
                ),
                help=(
                    "Mean sum of estimated scenario costs across complete "
                    "benchmark runs. Runs with any unpriced scenario are "
                    "excluded. "
                    f"{execution_metrics['priced_run_samples']} fully priced "
                    "runs are included."
                )
            )
        with metric_cols[2]:
            st.metric(
                "Avg Request Latency",
                (
                    f"{request_rate_metrics['average_request_latency_ms'] / 1000:.2f} s"
                    if request_rate_metrics["average_request_latency_ms"] is not None
                    else "N/A"
                ),
                help=(
                    "Mean observed latency for non-Ollama requests with "
                    "recorded timing data "
                    f"(n={request_rate_metrics['latency_samples']})."
                )
            )

        st.markdown("#### Governance Consistency Analysis")
        governance_observations = sum(
            item["observations"] for item in governance_summary
        )
        levels_agreement = [
            item["risk_level_agreement_percent"]
            for item in governance_summary
            if item["risk_level_agreement_percent"] is not None
        ]
        scores_agreement = [
            item["risk_score_agreement_percent"]
            for item in governance_summary
            if item["risk_score_agreement_percent"] is not None
        ]
        framework_checked = sum(
            item["framework_validated_observations"]
            for item in governance_summary
        )
        framework_passed = sum(
            str(row.get("framework_pass", "")).lower() == "true"
            for row in benchmark_history
        )
        governance_cols = st.columns(4)
        with governance_cols[0]:
            st.metric("Governance Scenarios", len(governance_summary))
        with governance_cols[1]:
            st.metric("Provider Observations", governance_observations)
        with governance_cols[2]:
            st.metric(
                "Risk-Level Agreement",
                f"{sum(levels_agreement) / len(levels_agreement):.1f}%"
                if levels_agreement
                else "N/A"
            )
        with governance_cols[3]:
            st.metric(
                "Risk-Score Agreement",
                f"{sum(scores_agreement) / len(scores_agreement):.1f}%"
                if scores_agreement
                else "N/A"
            )

        governance_chart = [
            {
                "Scenario": item["scenario"],
                "Measure": measure,
                "Agreement (%)": value
            }
            for item in governance_summary
            for measure, value in (
                ("Risk level", item["risk_level_agreement_percent"]),
                ("Risk score", item["risk_score_agreement_percent"])
            )
            if value is not None
        ]
        framework_chart = [
            {
                "Scenario": item["scenario"],
                "Framework Compliance (%)": item["framework_compliance_percent"]
            }
            for item in governance_summary
            if item["framework_compliance_percent"] is not None
        ]
        governance_chart_cols = st.columns(2)
        with governance_chart_cols[0]:
            st.caption("Risk level and score agreement across providers")
            if governance_chart:
                agreement_scale = alt.Scale(domain=[0, 110])
                agreement_x = alt.X(
                    "Agreement (%):Q",
                    scale=agreement_scale,
                    axis=alt.Axis(
                        title="Agreement (%)",
                        values=[0, 20, 40, 60, 80, 100]
                    )
                )
                agreement_y = alt.Y(
                    "Scenario:N",
                    sort=None,
                    axis=alt.Axis(labelLimit=400, title=None)
                )
                agreement_offset = alt.YOffset(
                    "Measure:N",
                    sort=["Risk level", "Risk score"]
                )
                agreement_data = alt.Data(values=governance_chart)
                agreement_bars = alt.Chart(agreement_data).mark_bar(
                    size=18
                ).encode(
                    x=agreement_x,
                    y=agreement_y,
                    yOffset=agreement_offset,
                    color=alt.Color(
                        "Measure:N",
                        title=None,
                        sort=["Risk level", "Risk score"]
                    ),
                    tooltip=[
                        alt.Tooltip("Scenario:N"),
                        alt.Tooltip("Measure:N"),
                        alt.Tooltip("Agreement (%):Q", format=".1f")
                    ]
                )
                agreement_labels = alt.Chart(agreement_data).mark_text(
                    align="left",
                    dx=4
                ).encode(
                    x=agreement_x,
                    y=agreement_y,
                    yOffset=agreement_offset,
                    text=alt.Text("Agreement (%):Q", format=".1f")
                )
                st.altair_chart(
                    (agreement_bars + agreement_labels).properties(
                        height=max(220, len(governance_summary) * 70)
                    ),
                    width="stretch"
                )
            else:
                st.info("No comparable risk results are available yet.")
        with governance_chart_cols[1]:
            st.caption("Governance framework compliance by scenario")
            if framework_chart:
                framework_spec = alt.Chart(
                    alt.Data(values=framework_chart)
                ).mark_bar().encode(
                    x=alt.X(
                        "Framework Compliance (%):Q",
                        scale=alt.Scale(domain=[0, 100]),
                        axis=alt.Axis(
                            title="Framework Compliance (%)",
                            values=[0, 20, 40, 60, 80, 100]
                        )
                    ),
                    y=alt.Y(
                        "Scenario:N",
                        sort="-x",
                        axis=alt.Axis(
                            labelLimit=600,
                            labelFontSize=12,
                            title=None
                        )
                    ),
                    tooltip=[
                        alt.Tooltip("Scenario:N"),
                        alt.Tooltip("Framework Compliance (%):Q", format=".1f")
                    ]
                ).properties(
                    height=max(220, len(framework_chart) * 34)
                )
                st.altair_chart(framework_spec, width="stretch")
            else:
                st.info(
                    "Framework compliance metrics will appear for newly "
                    "recorded benchmark runs."
                )

        framework_cols = st.columns(2)
        with framework_cols[0]:
            st.metric(
                "Framework Compliance",
                f"{framework_passed / framework_checked * 100:.1f}%"
                if framework_checked
                else "N/A"
            )
        with framework_cols[1]:
            st.metric(
                "Framework-Validated Results",
                f"{framework_checked} / {len(benchmark_history)}",
                help="Older benchmark records do not include framework validation."
            )
        with st.expander("Detailed benchmark history", expanded=False):
            st.dataframe(benchmark_summary, use_container_width=True)
            st.dataframe(governance_summary, use_container_width=True)
            st.dataframe(benchmark_history, use_container_width=True)
            with open(
                "evaluation/benchmark_results/benchmark_history.csv",
                "r",
                encoding="utf-8"
            ) as history_file:
                st.download_button(
                    "Download benchmark history CSV",
                    data=history_file.read(),
                    file_name="benchmark_history.csv",
                    mime="text/csv"
                )
