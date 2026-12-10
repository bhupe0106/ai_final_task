import sqlite3,time
from sqlalchemy import create_engine, inspect
from seed_data import DB
from validator import validate,TABLES

def schema():
    engine=create_engine(f'sqlite:///{DB.as_posix()}')
    try:
        inspector=inspect(engine); lines=[]
        for t in sorted(TABLES & set(inspector.get_table_names())):
            cols=', '.join(f"{c['name']} {c['type']}" for c in inspector.get_columns(t))
            lines.append(f'{t} ({cols}); PK: {inspector.get_pk_constraint(t)["constrained_columns"]}; FK: {inspector.get_foreign_keys(t)}')
        return '\n'.join(lines)
    finally: engine.dispose()

def execute(sql):
    sql=validate(sql)
    with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        allowed_functions={'count','sum','avg','min','max','round','date','datetime','julianday','strftime','coalesce','ifnull','nullif','lower','upper','length','trim','substr','abs','total','row_number','rank','dense_rank','lag','lead','like','glob','cast','typeof','group_concat','iif','replace','instr','unixepoch','floor','ceil'}
        def authorize(action,a,b,db,source):
            if action==sqlite3.SQLITE_READ: return sqlite3.SQLITE_OK if a in TABLES and db=='main' else sqlite3.SQLITE_DENY
            if action==sqlite3.SQLITE_FUNCTION: return sqlite3.SQLITE_OK if (b or '').lower() in allowed_functions else sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE) else sqlite3.SQLITE_DENY
        c.set_authorizer(authorize)
        deadline=time.monotonic()+3
        c.set_progress_handler(lambda: int(time.monotonic()>deadline),1000)
        cursor=c.execute(sql); rows=cursor.fetchmany(501)
        return {'sql':sql,'columns':[d[0] for d in cursor.description],'rows':[list(r) for r in rows[:500]],'truncated':len(rows)>500}
