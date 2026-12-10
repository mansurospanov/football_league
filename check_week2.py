from app.db.connection import get_connection


def main():
    conn = get_connection()
    cur = conn.cursor()

    print("1) Сколько строк в таблицах:")
    for t in ["teams", "players", "matches", "goals", "cards"]:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        print(f"   {t:<8} {cur.fetchone()[0]}")

    print("\n2) Турнирная таблица (v_standings):")
    print(f"   {'Команда':<10}{'И':>3}{'В':>3}{'Н':>3}{'П':>3}{'ЗГ':>4}{'ПГ':>4}{'РМ':>4}{'О':>4}")
    cur.execute("""SELECT team, played, wins, draws, losses,
                          goals_for, goals_against, goal_diff, points
                     FROM v_standings""")
    for row in cur.fetchall():
        print(f"   {row[0]:<10}" + "".join(f"{x:>3}" for x in row[1:5])
              + "".join(f"{x:>4}" for x in row[5:]))

    print("\n3) Топ-5 бомбардиров (v_top_scorers):")
    cur.execute("SELECT player, team, goals, assists FROM v_top_scorers LIMIT 5")
    for player, team, goals, assists in cur.fetchall():
        print(f"   {player:<22}{team:<10}голов: {goals}, передач: {assists}")

    print("\n4) Совпадает ли счёт в matches с числом голов в goals:")
    cur.execute("""
        SELECT m.match_id
          FROM matches m
         WHERE m.status = 'finished'
           AND (m.home_score <> (SELECT COUNT(*) FROM goals g
                                  WHERE g.match_id = m.match_id AND g.team_id = m.home_team_id)
             OR m.away_score <> (SELECT COUNT(*) FROM goals g
                                  WHERE g.match_id = m.match_id AND g.team_id = m.away_team_id))
    """)
    bad = cur.fetchall()
    print("   OK: расхождений нет." if not bad else f"   !! расхождения в матчах: {bad}")

    conn.close()


if __name__ == "__main__":
    main()
