import sqlite3

def main():
    db = sqlite3.connect('users.db')
    cur = db.cursor()
    print('USERS:')
    for r in cur.execute('SELECT "[" || id || "]", LENGTH(id), "[" || password || "]", LENGTH(password) FROM users WHERE email LIKE "%kaushik%"'):
        print(r)
    print('\nVOTES:')
    for r in cur.execute('SELECT candidate, COUNT(*) FROM votes GROUP BY candidate'):
        print(r)
    db.close()

if __name__ == '__main__':
    main()
