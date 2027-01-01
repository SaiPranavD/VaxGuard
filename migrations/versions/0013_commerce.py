from alembic import op

revision = "0013"
down_revision = "0012"


def upgrade():
    op.execute("""CREATE TABLE requests(ref TEXT PRIMARY KEY,kind TEXT NOT NULL,org TEXT REFERENCES organizations,company TEXT,contact TEXT,site TEXT NOT NULL REFERENCES sites,details TEXT NOT NULL,state TEXT NOT NULL,version INTEGER NOT NULL,created INTEGER,secret TEXT UNIQUE,verified TEXT REFERENCES organizations)""")
    op.execute("""CREATE INDEX request_queue ON requests(site,state,created)""")
    op.execute("""CREATE INDEX request_org ON requests(org,created)""")
    op.execute("""CREATE TABLE offers(ref TEXT REFERENCES requests,revision INTEGER,amount INTEGER CHECK(amount>0),currency TEXT,expires INTEGER,terms TEXT,PRIMARY KEY(ref,revision))""")
    op.execute("""CREATE TABLE messages(id INTEGER PRIMARY KEY,ref TEXT REFERENCES requests,at INTEGER,author TEXT,body TEXT,private INTEGER)""")
    op.execute("""CREATE TABLE inbox(id INTEGER PRIMARY KEY,ref TEXT REFERENCES requests,recipient TEXT,body TEXT,at INTEGER,seen INTEGER DEFAULT 0)""")
    op.execute("""CREATE INDEX notices_person ON inbox(recipient,id)""")
    op.execute("""CREATE TABLE commands(actor TEXT,key TEXT,digest TEXT,result TEXT,PRIMARY KEY(actor,key))""")
    op.execute("""CREATE TABLE intake(ip TEXT,at INTEGER)""")
