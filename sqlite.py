import sqlite3

# Connect
connection = sqlite3.connect("TEST_COMPANY.db")
cursor = connection.cursor()

# Drop old wrong table (safe)
cursor.execute("DROP TABLE IF EXISTS COMPANY;")

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS TEST_COMPANY(
    FIRST_NAME VARCHAR(25),
    LAST_NAME VARCHAR(25),
    DEPT VARCHAR(25),
    SALARY INT,
    AGE INT
);
""")

# Optional: clear old data
cursor.execute("DELETE FROM TEST_COMPANY;")

# Insert data (fixed)
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('JayaChandran','Swarnamoorthy','AI Engineer',1000,35)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Venkatesh','Subramaniam','Data Science',900,33)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Vivek','Raj','Data Engineer',800,33)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Sivam','Sivam','DEVOPS',1000,30)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Mani','Ratam','Data Science',500,20)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Kasi','Nathan','Security',400,23)")
cursor.execute("INSERT INTO TEST_COMPANY VALUES ('Ravi','Kumar','.Net',150,25)")

# Display
print("Inserted records:")
data = cursor.execute("SELECT * FROM TEST_COMPANY")

for row in data:
    print(row)

# Save & close
connection.commit()
connection.close()