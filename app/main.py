import os

import asyncpg
from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get('/')
def read_root():
    return {'message': 'Hello from FastAPI in Docker!'}


@app.get('/db-check')
async def db_check():
    try:
        conn = await asyncpg.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT', 5432),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASS'),
            database=os.getenv('DB_NAME'),
        )
        version = await conn.fetchval('SELECT version();')
        await conn.close()
        return {'postgres_version': version}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail={'error': 'Database connection failed'},
        )


@app.post('/test-insert')
async def test_insert():
    conn = await asyncpg.connect(
        host=os.getenv('DB_HOST'),
        port=int(os.getenv('DB_PORT', 5432)),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        database=os.getenv('DB_NAME'),
    )
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS test_data (
            id SERIAL PRIMARY KEY,
            note TEXT
        )
    """)
    await conn.execute(
        "INSERT INTO test_data (note) VALUES ('persistent record')"
    )
    await conn.close()
    return {'status': 'inserted'}


@app.get('/test-list')
async def test_list():
    conn = await asyncpg.connect(
        host=os.getenv('DB_HOST'),
        port=int(os.getenv('DB_PORT', 5432)),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        database=os.getenv('DB_NAME'),
    )
    rows = await conn.fetch('SELECT * FROM test_data')
    await conn.close()
    return [dict(r) for r in rows]
