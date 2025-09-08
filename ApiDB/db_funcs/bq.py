from google.cloud import bigquery
from cachetools import TTLCache, cached

cache = TTLCache(maxsize=100, ttl=10800)

@cached(cache)
def get_tables_from_dataset(project:str, dataset:str)->list[str]:
    client = bigquery.Client(project)
    tables = client.list_tables(dataset)
    return [ t.table_id for t in tables ]

@cached(cache)
def get_fields_from_table(project:str, dataset:str, table:str) -> list[str]:
    sql = f"SELECT column_name FROM {dataset}.INFORMATION_SCHEMA.COLUMNS WHERE table_name = '{table}'"
    client = bigquery.Client(project=project)
    query_job = client.query(sql)
    results = query_job.result()
    return [ r[0] for r in results ]
