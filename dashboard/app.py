
import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.queries import get_control_runs, get_dashboard_data
from io import BytesIO
from datetime import date
from dashboard.queries import get_top_risky_services
from dashboard.queries import compare_control_runs


st.set_page_config(
    page_title="RA Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("RA INTELLIGENCE")
st.caption("Revenue Assurance • Monitoring & Control Center")

# Sidebar
st.sidebar.header("Filtres")

if st.sidebar.button("Actualiser les données"):
    st.cache_data.clear()
    st.rerun()

runs = get_control_runs()

if not runs:
    st.warning("Aucune exécution de contrôle disponible.")
    st.stop()

run_options = {
    f"Run #{run['id']} | {run['execution_date']} | {run['status']}": run["id"]
    for run in runs
}

selected_run = st.sidebar.selectbox(
    "Exécution du contrôle",
    options=list(run_options.keys())
)

run_id = run_options[selected_run]

selected_severity = st.sidebar.selectbox(
    "Sévérité des anomalies",
    options=["Toutes", "CRITICAL", "HIGH", "MEDIUM", "LOW"]
)

severity_filter = (
    None if selected_severity == "Toutes"
    else selected_severity
)

try:
    data = get_dashboard_data(
        run_id=run_id,
        severity=severity_filter
    )

    if not data:
        st.warning("Données indisponibles pour cette exécution.")
        st.stop()

    run = data["latest_run"]

    total = run["total_records"] or 0
    conform = run["conform_records"] or 0
    anomalies_count = run["anomaly_records"] or 0

    conformity_rate = conform / total * 100 if total else 0

    st.divider()

    # KPI
    st.subheader("Indicateurs clés")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Services contrôlés", total)
    col2.metric("Conformes", conform)
    col3.metric("Anomalies", anomalies_count)
    col4.metric("Taux de conformité", f"{conformity_rate:.1f}%")

    # Informations exécution
    st.divider()
    st.subheader("Informations sur l'exécution")

    info1, info2, info3 = st.columns(3)

    info1.write(f"**Run ID :** {run['id']}")
    info2.write(f"**Date :** {run['execution_date']}")
    info3.write(f"**Statut :** {run['status']}")

    # Graphiques
    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Répartition des anomalies")

        severity_df = pd.DataFrame(data["severity"])

        if not severity_df.empty:
            severity_df = severity_df[
                severity_df["severity"] != "NONE"
            ]

            if not severity_df.empty:
                fig = px.pie(
                    severity_df,
                    names="severity",
                    values="total",
                    hole=0.45
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.success("Aucune anomalie détectée.")
        else:
            st.info("Aucune donnée disponible.")

    
    with right:
        st.subheader("Évolution du taux d'anomalies")

        history_df = pd.DataFrame(data["history"])

        if not history_df.empty:
            history_df = history_df.sort_values("started_at").copy()

            history_df["anomaly_rate"] = (
                history_df["anomaly_records"]
                .div(history_df["total_records"].replace(0, pd.NA))
                .mul(100)
                .fillna(0)
            )

            fig = px.line(
                history_df,
                x="started_at",
                y="anomaly_rate",
                markers=True,
                hover_data=["id", "anomaly_records", "total_records"],
                labels={
                    "started_at": "Date d'exécution",
                    "anomaly_rate": "Taux d'anomalies (%)",
                    "id": "Run ID",
                    "anomaly_records": "Anomalies",
                    "total_records": "Services contrôlés"
                }
            )

            fig.update_layout(
                yaxis_title="Taux d'anomalies (%)",
                xaxis_title="Exécution",
                yaxis_ticksuffix="%",
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucun historique disponible.")


    # Top services à risque
    st.divider()
    st.subheader("Top 10 des services les plus à risque")

    risky_services = get_top_risky_services()

    risky_df = pd.DataFrame(risky_services)

    if not risky_df.empty:
        fig = px.bar(
            risky_df,
            x="anomaly_count",
            y="service_id",
            orientation="h",
            color="highest_severity",
            labels={
                "service_id": "Service",
                "anomaly_count": "Nombre d'anomalies",
                "highest_severity": "Sévérité maximale"
            }
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            risky_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("Aucun service en anomalie dans l'historique.")


except Exception as error:
    st.error(f"Erreur lors du chargement du dashboard : {error}")



# Comparaison entre deux exécutions
st.divider()
st.header("Comparaison des exécutions")

if len(runs) >= 2:

    run_ids = [run["id"] for run in runs]

    col1, col2 = st.columns(2)

    with col1:
        old_run_id = st.selectbox(
            "Ancienne exécution",
            options=run_ids,
            index=1
        )

    with col2:
        new_run_id = st.selectbox(
            "Nouvelle exécution",
            options=run_ids,
            index=0
        )

    if old_run_id != new_run_id:

        comparison = compare_control_runs(
            old_run_id,
            new_run_id
        )

        summary = comparison["summary"]

        st.subheader("Évolution des anomalies")

        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Anomalies résolues",
            summary.get("RESOLVED", 0)
        )

        k2.metric(
            "Nouvelles anomalies",
            summary.get("NEW_ANOMALY", 0)
        )

        k3.metric(
            "Anomalies persistantes",
            summary.get("PERSISTENT", 0)
        )

        k4.metric(
            "Services conformes",
            summary.get("CONFORM", 0)
        )

        st.subheader("Détail de la comparaison")

        comparison_df = pd.DataFrame(
            comparison["comparisons"]
        )

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "Sélectionne deux exécutions différentes."
        )

else:
    st.info(
        "Il faut au moins deux exécutions pour effectuer une comparaison."
    )
