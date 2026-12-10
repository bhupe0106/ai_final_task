import sqlite3
import random
from datetime import date, timedelta
from pathlib import Path
DB = Path(__file__).with_name('logistics.db')
def seed(path=DB):
    rng = random.Random(42)
    with sqlite3.connect(path) as c:
        c.execute('PRAGMA foreign_keys=ON')
        c.executescript('''
        DROP TABLE IF EXISTS delivery_tracking; DROP TABLE IF EXISTS shipments;
        DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS delivery_partners; DROP TABLE IF EXISTS customers;
        CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, city TEXT NOT NULL, email TEXT);
        CREATE TABLE delivery_partners(partner_id INTEGER PRIMARY KEY, partner_name TEXT NOT NULL, service_region TEXT);
        CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id), order_date TEXT NOT NULL, order_amount REAL NOT NULL, order_status TEXT NOT NULL);
        CREATE TABLE shipments(shipment_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(order_id), partner_id INTEGER NOT NULL REFERENCES delivery_partners(partner_id), shipment_date TEXT NOT NULL, expected_delivery TEXT NOT NULL, actual_delivery TEXT, shipment_status TEXT NOT NULL);
        CREATE TABLE delivery_tracking(tracking_id INTEGER PRIMARY KEY, shipment_id INTEGER NOT NULL REFERENCES shipments(shipment_id), location TEXT NOT NULL, tracking_status TEXT NOT NULL, updated_at TEXT NOT NULL);
        ''')
        cities=['Chennai','Coimbatore','Madurai','Bengaluru','Kochi']
        c.executemany('INSERT INTO customers VALUES(?,?,?,?)',[(i,f'Customer {i:02}',cities[(i-1)%5],f'customer{i}@example.com') for i in range(1,51)])
        c.executemany('INSERT INTO delivery_partners VALUES(?,?,?)',[(i,n,'South India') for i,n in enumerate(['Express Logistics','Swift Delivery','Prime Couriers','Blue Transit','Rapid Freight','Metro Parcel','South Express','Coastal Cargo','City Connect','Direct Ship'],1)])
        today=date.today()
        for i in range(1,151):
            status=['Delivered','Delayed','In Transit','Pending','Cancelled'][(i-1)%5]
            age=rng.randint(10,90) if status in ('Delivered','Delayed') else rng.randint(0,2)
            shipped=today-timedelta(days=age); expected=shipped+timedelta(days=5)
            actual=shipped+timedelta(days=rng.randint(2,9)) if status=='Delivered' else None
            c.execute('INSERT INTO orders VALUES(?,?,?,?,?)',(i,rng.randint(1,50),str(shipped-timedelta(days=1)),rng.randint(500,20000), 'Completed' if status=='Delivered' else 'Cancelled' if status=='Cancelled' else 'Processing'))
            c.execute('INSERT INTO shipments VALUES(?,?,?,?,?,?,?)',(i,i,rng.randint(1,10),str(shipped),str(expected),str(actual) if actual else None,status))
            events=[('Order received',shipped-timedelta(days=1)),('Processing',shipped)]
            if status not in ('Pending','Cancelled'): events.append(('Dispatched',shipped))
            events.append((status,actual or min(today,shipped+timedelta(days=2))))
            for j,(event,day) in enumerate(events):
                c.execute('INSERT INTO delivery_tracking(shipment_id,location,tracking_status,updated_at) VALUES(?,?,?,?)',(i,cities[(i+j)%5],event,f'{day}T{8+j:02}:00:00'))
if __name__=='__main__':
    seed(); print('Database created:',DB)
