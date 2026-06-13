from database.db import execute_query, fetch_query


def list_insights(search=None):
    sql = """SELECT i.*, c.name child_name
             FROM AI_Insights i JOIN Child c ON i.child_id=c.child_id"""
    params = ()
    if search:
        sql += " WHERE c.name LIKE %s OR i.risk_level LIKE %s OR i.prediction LIKE %s"
        like = f"%{search}%"
        params = (like, like, like)
    sql += " ORDER BY i.insight_id DESC"
    return fetch_query(sql, params)


def save_insight(child_id, risk_level, prediction, insight_id=None):
    if insight_id:
        execute_query("""UPDATE AI_Insights
                         SET child_id=%s,risk_level=%s,prediction=%s WHERE insight_id=%s""",
                      (child_id, risk_level, prediction, insight_id))
        return insight_id
    return execute_query("""INSERT INTO AI_Insights(child_id,risk_level,prediction)
                            VALUES(%s,%s,%s)""", (child_id, risk_level, prediction))


def delete_insight(insight_id):
    execute_query("DELETE FROM AI_Insights WHERE insight_id=%s", (insight_id,))
