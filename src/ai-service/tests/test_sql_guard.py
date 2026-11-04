import unittest

from analytics.sql_guard import SqlRejected, validate


class SqlGuardTests(unittest.TestCase):
    def test_allows_select_on_views_and_adds_limit(self):
        out = validate("SELECT ProductionBatch, COUNT(*) AS n FROM vw_ServiceRecords GROUP BY ProductionBatch")
        self.assertIn("TOP 500", out.upper())

    def test_keeps_existing_top(self):
        self.assertIn("TOP 10", validate("SELECT TOP 10 * FROM dbo.vw_Machines").upper())

    def test_cte_is_allowed(self):
        validate("WITH x AS (SELECT ModelCode FROM vw_Machines) SELECT ModelCode, COUNT(*) FROM x GROUP BY ModelCode")

    def test_rejects(self):
        for sql in ("DROP TABLE Tickets", "SELECT * FROM Users", "SELECT * FROM vw_Machines; DELETE FROM Tickets",
                    "UPDATE vw_Machines SET Region='x'", "SELECT * INTO #t FROM vw_Machines",
                    "SELECT * FROM OPENROWSET('SQLNCLI','x','select 1')", "EXEC xp_cmdshell 'dir'",
                    "SELECT * FROM otherdb.dbo.vw_Machines", "SELECT * FROM sys.tables"):
            with self.assertRaises(SqlRejected, msg=sql):
                validate(sql)


if __name__ == "__main__":
    unittest.main()
