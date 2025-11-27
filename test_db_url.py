import os
from config import DATABASE_URL

print("MYSQL_PASSWORD =", os.environ.get("MYSQL_PASSWORD"))
print("DATABASE_URL =", DATABASE_URL)
