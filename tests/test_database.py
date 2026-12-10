import sqlite3
from seed_data import DB
from database import execute,schema
from validator import validate
import pytest

def test_schema():
    with sqlite3.connect(DB) as c:
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        assert c.execute('SELECT COUNT(*) FROM shipments').fetchone()[0]==150
    assert 'partner_id' in schema()
@pytest.mark.parametrize('sql',['DELETE FROM customers','DROP TABLE orders','SELECT * FROM customers; DELETE FROM customers','SELECT * FROM sqlite_master','PRAGMA table_info(customers)'])
def test_block(sql):
    with pytest.raises(Exception): validate(sql)
def test_join():
    r=execute('SELECT p.partner_name, COUNT(*) FROM shipments s JOIN delivery_partners p ON s.partner_id=p.partner_id GROUP BY p.partner_name')
    assert sum(x[1] for x in r['rows'])==150
def test_cte():
    assert execute('WITH x AS (SELECT * FROM orders) SELECT COUNT(*) FROM x')['rows']==[[150]]
def test_function_block():
    with pytest.raises(Exception): execute("SELECT load_extension('bad')")
