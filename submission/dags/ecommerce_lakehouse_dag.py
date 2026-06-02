from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "vibhu",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}


# adjust once if notebook path differs
NOTEBOOK_PATH = "/home/jovyan/work/notebooks"


with DAG(
    dag_id="ecommerce_lakehouse_pipeline",
    description="E-Commerce Lakehouse pipeline using PySpark + Delta Lake notebooks",
    start_date=datetime(2026, 6, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["data-engineering", "lakehouse", "pyspark"],
) as dag:

    start = EmptyOperator(
        task_id="start",
    )

    ingest = BashOperator(
        task_id="ingest_data",
        bash_command=f"""
        PYTHONPATH={NOTEBOOK_PATH}:$PYTHONPATH papermill \
        {NOTEBOOK_PATH}/01_ingest_data.ipynb \
        /tmp/01_ingest_data_output.ipynb
        """,
    )

    bronze = BashOperator(
        task_id="bronze_load",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/02_bronze_load.ipynb \
        /tmp/02_bronze_load_output.ipynb
        """,
    )

    silver = BashOperator(
        task_id="silver_load",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/03_silver_load.ipynb \
        /tmp/03_silver_load_output.ipynb
        """,
    )

    dim_customers = BashOperator(
        task_id="dim_customers",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/04_gold_dim_customers.ipynb \
        /tmp/04_gold_dim_customers_output.ipynb
        """,
    )

    dim_products = BashOperator(
        task_id="dim_products",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/04_gold_dim_products.ipynb \
        /tmp/04_gold_dim_products_output.ipynb
        """,
    )

    dim_sellers = BashOperator(
        task_id="dim_sellers",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/04_gold_dim_sellers.ipynb \
        /tmp/04_gold_dim_sellers_output.ipynb
        """,
    )

    fact_order_items = BashOperator(
        task_id="fact_order_items",
        bash_command=f"""
        papermill \
        {NOTEBOOK_PATH}/04_gold_fact_orders.ipynb \
        /tmp/04_gold_fact_orders_output.ipynb
        """,
    )

    end = EmptyOperator(
        task_id="end",
    )

    (
        start
        >> ingest
        >> bronze
        >> silver
        >> [dim_customers, dim_products, dim_sellers]
        >> fact_order_items
        >> end
    )