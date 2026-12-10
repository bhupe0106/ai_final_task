import sqlglot
from sqlglot import exp
TABLES={'customers','orders','shipments','delivery_partners','delivery_tracking'}
def validate(sql):
    statements=sqlglot.parse(sql,read='sqlite')
    if len(statements)!=1 or not isinstance(statements[0],exp.Query):
        raise ValueError('Only one read-only SELECT query is allowed.')
    tree=statements[0]
    forbidden={'insert','update','delete','drop','create','alter','command','pragma','attach','detach','transaction','into','merge'}
    if any(n.key in forbidden for n in tree.walk()): raise ValueError('Unsafe SQL operation.')
    aliases={n.alias_or_name.lower() for n in tree.find_all(exp.CTE)}
    for t in tree.find_all(exp.Table):
        if t.db or t.catalog or t.name.lower() not in TABLES|aliases: raise ValueError('Table not allowed.')
    return tree.sql(dialect='sqlite')
