from pathlib import Path
import pandas as pd
import streamlit as st

PAYMENT_LABELS = {
    1: "Cartão de Crédito",
    2: "Dinheiro",
    3: "Sem Cobranca",
    4: "Disputa",
    5: "Desconhecido",
    6: "Cancelada"
}

DAY_LABELS = {
    "Monday": "Segunda-feira",
    "Tuesday": "Terça-feira",
    "Wednesday": "Quarta-feira",
    "Thursday": "Quinta-feira",
    "Friday": "Sexta-feira",
    "Saturday": "Sábado",
    "Sunday": "Domingo"
}

DAY_ORDER = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo"
]

PARQUET_PATH = (
    Path(__file__).parent / "data" / "output" / "cleaned_data_yellow_taxi_2016-03.parquet"
)

@st.cache_data(show_spinner="Lendo dados do Parquet...")
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    df["payment_label"] = df["payment_type"].map(PAYMENT_LABELS).fillna("Outro")
    df["day_of_week"] = df["day_of_week"].replace(DAY_LABELS)
    return df

def filter_data(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filtros")

    hour_range = st.sidebar.slider("Faixa de Horário", 0, 23, (0, 23))

    vendor_options = sorted(df["VendorID"].unique().tolist())
    selected_vendors = st.sidebar.multiselect(
        "Fornecedores", vendor_options, default=vendor_options)

    payment_options = sorted(df["payment_type"].unique().tolist())
    selected_payments = st.sidebar.multiselect(
        "Tipos de Pagamento", payment_options, default=payment_options)

    return df[
        (df["hour_of_day"].between(hour_range[0], hour_range[1])) &
        (df["VendorID"].isin(selected_vendors)) &
        (df["payment_type"].isin(selected_payments))
    ]

def format_currency(value: float) -> str:
    value_str = f"{value:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"R$ {value_str}"

def format_int(value: int) -> str:
    return f"{value:,}".replace(",", ".")

def main() -> None:
    st.set_page_config(
        page_title="NYC Yellow Taxi - ETL Dashboard",
        page_icon="🚖",
        layout="wide",
    ) 

    st.title("NYC Yellow Taxi - ETL Dashboard🚖")
    st.markdown(
        """
        Projeto de Engenharia de Dados com fluxo ETL em lote:
        Este dashboard foi desenvolvido em um tutorial para entender os conceitos basicos de ETL (Extract, Transform, Load). 
        """
    )

    df = load_data(PARQUET_PATH)
    filtered_df = filter_data(df)

    if filtered_df.empty:
        st.warning("Nenhum dado disponível para os filtros selecionados.")
        st.stop()

    st.subheader("Resumo dos Dados")
    col1, col2, col3, col4, col5 = st.columns(5)

    total_trips = len(filtered_df)
    total_revenue = float(filtered_df["total_amount"].sum())
    avg_fare = float(filtered_df["total_amount"].mean())
    avg_distance = float(filtered_df["trip_distance"].mean().round(3))
    avg_tip_pct = float(filtered_df['tip_pct'].mean())

    col1.metric("Viagens", format_int(total_trips))
    col2.metric("Receita Total", format_currency(total_revenue))
    col3.metric("Tarifa Média", format_currency(avg_fare))
    col4.metric("Distância Média", format_int(avg_distance))
    col5.metric("Percentual de Gorjeta", f"{avg_tip_pct:.2f}%")

    tab_hour, tab_vendor, tab_payment, tab_weekday = st.tabs(
        ["Por hora", "Por fornecedor", "Por tipo de pagamento", "Por dia da semana"]
    )

    with tab_hour:
        hourly = (
            filtered_df.groupby("hour_of_day", as_index=True)
            .agg(
                total_trips=("hour_of_day", "size"),
                avg_distance=("trip_distance", "mean"),
                avg_fare=("fare_amount", "mean"),
                avg_duration=("trip_duration_min", "mean"),
                avg_speed=("trip_speed_mph", "mean"),
                avg_tip_pct=("tip_pct", "mean")
            )
            .sort_index()
            .round(2)
            .rename(
                columns={
                    "total_trips": "Total de viagens",
                    "avg_distance": "Distância média (milhas)",
                    "avg_fare": "Tarifa média (USD)",
                    "avg_duration": "Duração média (minutos)",
                    "avg_speed": "Velocidade média (mph)",
                    "avg_tip_pct": "Percentual médio de gorjeta (%)"
                }
            )
        )

        chart_col1, chart_col2 = st.columns(2)
        chart_col1.line_chart(hourly["Total de viagens"], use_container_width=True)
        chart_col2.bar_chart(hourly["Tarifa média (USD)"], use_container_width=True)
        st.dataframe(hourly, use_container_width=True)

    with tab_vendor:
        vendor = (
            filtered_df.groupby("VendorID", as_index=True).agg(
                total_trips=("VendorID", "size"),
                avg_distance=("trip_distance", "mean"),
                avg_fare=("fare_amount", "mean"),
                avg_duration=("trip_duration_min", "mean"),
                avg_speed=("trip_speed_mph", "mean"),
                avg_tip_pct=("tip_pct", "mean")
            )
            .round(2)
            .rename(
                columns={
                    "total_trips": "Total de viagens",
                    "avg_distance": "Distância média (milhas)",
                    "avg_fare": "Tarifa média (USD)",
                    "avg_duration": "Duração média (minutos)",
                    "avg_speed": "Velocidade média (mph)",
                    "avg_tip_pct": "Percentual médio de gorjeta (%)"
                }
            )
        )

        st.bar_chart(vendor["Total de viagens"], use_container_width=True)
        st.dataframe(vendor, use_container_width=True)

    with tab_payment:
        payment = (
            filtered_df.groupby("payment_type", as_index=True).agg(
                total_trips=("payment_type", "size"),
                avg_fare=("fare_amount", "mean"),
                avg_tip=("tip_amount", "mean"),               
                avg_tip_pct=("tip_pct", "mean"),
                total_revenue=("total_amount", "sum")
            )
            .round(2)
            .rename(
                columns={
                    "total_trips": "Total de viagens",
                    "avg_fare": "Tarifa media (US$)",
                    "avg_tip": "Gorjeta media (US$)",
                    "avg_tip_pct": "Gorjeta media (%)",
                    "total_revenue": "Receita total (US$)",
                }
            )
        )
        payment["Percentual de viagens"] = (
            (payment["Total de viagens"] / payment["Total de viagens"].sum()) * 100
        ).round(2)

        st.bar_chart(payment["Total de viagens"], use_container_width=True)
        st.dataframe(payment, use_container_width=True)

    with tab_weekday:
        weekday = (
            filtered_df.groupby("day_of_week", as_index=True).agg(
                total_trips=("day_of_week", "size"),
                avg_distance=("trip_distance", "mean"),
                avg_fare=("fare_amount", "mean"),
                avg_duration=("trip_duration_min", "mean"),
                avg_tip_pct=("tip_pct", "mean")
            )
            .round(2)
            .rename(
                columns={
                    "total_trips": "Total de viagens",
                    "avg_distance": "Distância média (milhas)",
                    "avg_fare": "Tarifa média (USD)",
                    "avg_duration": "Duração média (minutos)",
                    "avg_tip_pct": "Percentual médio de gorjeta (%)"
                }
            )
        )
        weekday = weekday.reindex(DAY_ORDER)

        st.bar_chart(weekday["Total de viagens"], use_container_width=True)
        st.dataframe(weekday, use_container_width=True)

            
if __name__ == "__main__":
    main()
