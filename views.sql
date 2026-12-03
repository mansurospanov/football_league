DROP VIEW IF EXISTS v_standings;
DROP VIEW IF EXISTS v_top_scorers;

CREATE VIEW v_standings AS
WITH results AS (
    SELECT home_team_id AS team_id, home_score AS gf, away_score AS ga
      FROM matches WHERE status = 'finished'
    UNION ALL
    SELECT away_team_id, away_score, home_score
      FROM matches WHERE status = 'finished'
)
SELECT t.team_id,
       t.name                                   AS team,
       COUNT(r.team_id)                         AS played,
       COUNT(*) FILTER (WHERE r.gf > r.ga)      AS wins,
       COUNT(*) FILTER (WHERE r.gf = r.ga)      AS draws,
       COUNT(*) FILTER (WHERE r.gf < r.ga)      AS losses,
       COALESCE(SUM(r.gf), 0)                   AS goals_for,
       COALESCE(SUM(r.ga), 0)                   AS goals_against,
       COALESCE(SUM(r.gf), 0) - COALESCE(SUM(r.ga), 0) AS goal_diff,
       COUNT(*) FILTER (WHERE r.gf > r.ga) * 3
         + COUNT(*) FILTER (WHERE r.gf = r.ga)  AS points
  FROM teams t
  LEFT JOIN results r ON r.team_id = t.team_id
 GROUP BY t.team_id, t.name
 ORDER BY points DESC, goal_diff DESC, goals_for DESC;

CREATE VIEW v_top_scorers AS
SELECT p.player_id,
       p.full_name                              AS player,
       t.name                                   AS team,
       COUNT(*)                                 AS goals,
       (SELECT COUNT(*) FROM goals a
         WHERE a.assist_player_id = p.player_id) AS assists
  FROM goals g
  JOIN players p ON p.player_id = g.player_id
  JOIN teams   t ON t.team_id   = p.team_id
 WHERE g.is_own_goal = FALSE
 GROUP BY p.player_id, p.full_name, t.name
 ORDER BY goals DESC, assists DESC, p.full_name;