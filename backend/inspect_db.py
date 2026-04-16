import sqlite3
conn = sqlite3.connect('data.db')
for row in conn.execute('SELECT id,long_url,short_code,created_at FROM url_maps'):
    print(row)
conn.close()
